"""One destination and one credential per local reader process."""
import argparse
from getpass import getpass, GetPassWarning
from http.client import HTTPException
import json
import os
import re
import secrets
import warnings
from urllib.parse import urlsplit
from urllib.request import Request, HTTPRedirectHandler, build_opener

PRESETS = {
    'openai': ('OpenAI', 'OPENAI_API_KEY', 'https://api.openai.com/v1/responses'),
    'anthropic': ('Anthropic', 'ANTHROPIC_API_KEY', 'https://api.anthropic.com/v1/messages'),
    'gemini': ('Gemini', 'GEMINI_API_KEY', 'https://generativelanguage.googleapis.com/v1beta/openai/chat/completions'),
    'compatible': ('Compatible', 'EARNINGSTRACE_CHAT_KEY', ''),
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def encode(kind, payload, key):
    headers = {'Content-Type': 'application/json'}
    if kind != 'anthropic':
        headers['Authorization'] = 'Bearer '+key
    if kind == 'openai':
        return headers, payload
    schema = payload['text']['format']['schema']
    system = payload['instructions']+'\nReturn only JSON matching this schema:\n'+json.dumps(schema)
    messages = [dict(role='user', content=payload['input'])]
    data = dict(model=payload['model'], max_tokens=payload['max_output_tokens'], messages=messages)
    if kind == 'anthropic':
        headers.update({'x-api-key': key, 'anthropic-version': '2023-06-01'})
        data['system'] = system
    else:
        messages.insert(0, dict(role='system', content=system))
        data['response_format'] = dict(type='json_object')
    return headers, data


def decode(kind, result):
    if kind == 'openai' and result.get('status') == 'completed':
        return '\n'.join(p['text'] for item in result['output'] if item['type']=='message'
                         for p in item['content'] if p['type']=='output_text')
    if kind == 'anthropic' and result.get('stop_reason') == 'end_turn':
        return '\n'.join(p['text'] for p in result['content'] if p['type']=='text')
    if kind in ('compatible','gemini'):
        choice = result['choices'][0]
        if choice['finish_reason']=='stop':
            return choice['message']['content']
    raise ValueError('Incomplete response')


class Provider:
    def __init__(self, kind='openai', models=(), endpoint=None, limit=None):
        self.kind = kind
        self.name, self.variable, self.url = PRESETS[kind]
        if kind == 'compatible':
            parsed = urlsplit(endpoint or '')
            if (parsed.scheme!='https' or not parsed.hostname or parsed.username is not None
                    or parsed.query or parsed.fragment or not parsed.path.endswith('/chat/completions')
                    or not re.fullmatch(r'https://[A-Za-z0-9.-]+(:[0-9]+)?/[\w./-]+', endpoint)):
                raise ValueError('Supply a trusted HTTPS URL ending in /chat/completions without credentials.')
            self.url = endpoint
            self.name = parsed.netloc
        elif endpoint is not None:
            raise ValueError('Only compatible providers accept --endpoint.')
        if kind=='openai' and models:
            raise ValueError('Use the built-in OpenAI model list.')
        if kind!='openai' and (not models or not all(re.fullmatch(r'[\w./:-]{1,140}',m,re.ASCII) for m in models)):
            raise ValueError('Supply --model with a provider model ID. Repeat for more choices.')
        if limit is not None and limit < 0:
            raise ValueError('Use a nonnegative request limit.')
        self.models = list(dict.fromkeys(models))
        self.key = os.getenv(self.variable)
        if kind == 'compatible' and self.key is None:
            self.key = os.getenv('CALLNOTE_CHAT_KEY')
        self.session = secrets.token_hex(16)
        self.limit = limit
        self.attempts = 0
        self.measured = 0
        self.tokens = 0

    def usage(self):
        return dict(requests=self.attempts, limit=self.limit, tokens=self.tokens,
                    unknown=self.attempts-self.measured)

    def send(self, payload):
        # The reader serializes the full analysis, including second passes.
        if not self.key or (self.limit is not None and self.attempts >= self.limit):
            raise ValueError('Missing key or limit reached')
        headers, data = encode(self.kind, payload, self.key)
        request = Request(self.url, json.dumps(data).encode(), headers)
        self.attempts += 1
        try:
            with build_opener(NoRedirect()).open(request, timeout=60) as response:
                result = json.load(response)
            usage = result.get('usage') or {}
            tokens = usage.get('total_tokens')
            if self.kind == 'anthropic':
                tokens = sum(usage.get(k,0) for k in ('input_tokens','output_tokens',
                             'cache_creation_input_tokens','cache_read_input_tokens')) if (
                             'input_tokens' in usage and 'output_tokens' in usage) else None
            if type(tokens) is int and tokens >= 0:
                self.tokens += tokens
                self.measured += 1
            return decode(self.kind, result)
        except (AttributeError, IndexError, TypeError, KeyError, RecursionError, HTTPException) as exc:
            raise ValueError('Invalid provider response') from exc


def configure():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--provider', choices=PRESETS, default='openai')
    parser.add_argument('--model', action='append', default=[], help='Model ID for non-OpenAI providers. Repeat for more options.')
    parser.add_argument('--endpoint', help='Trusted HTTPS chat completions URL for compatible mode.')
    parser.add_argument('--max-requests', type=int, help='Attempt limit across tabs until restart. Zero disables paid calls.')
    parser.add_argument('--key', choices=('env','prompt','save','device','forget'), default='env',
                        help='Read environment (default), prompt once, or save, use or delete a device key.')
    args = parser.parse_args()
    try:
        client = Provider(args.provider,args.model,args.endpoint,args.max_requests)
    except ValueError as exc:
        parser.error(str(exc))
    if args.key == 'env':
        return client
    print('Destination',client.url)
    if args.key in ('prompt','save'):
        with warnings.catch_warnings():
            warnings.simplefilter('error', GetPassWarning)
            try:
                client.key = getpass('API key (hidden): ').strip()
            except (EOFError, GetPassWarning):
                parser.error('Use an interactive terminal with hidden input.')
        if not client.key:
            parser.error('Empty key.')
    if args.key in ('save','device','forget'):
        try:
            import keyring
            backend = keyring.get_keyring()
            if type(backend).__module__ not in ('keyring.backends.Windows','keyring.backends.macOS','keyring.backends.SecretService'):
                parser.error('Use a native system keyring or --key prompt.')
            service = 'EarningsTrace '+client.url
            # Keep existing credentials in place so save and forget use the same entry.
            legacy = 'Callnote '+client.url
            if backend.get_password(legacy,'api') is not None:
                service = legacy
            if args.key=='forget':
                backend.delete_password(service,'api')
                parser.exit(message='Device key removed.\n')
            if args.key=='save':
                backend.set_password(service,'api',client.key)
            else:
                client.key = backend.get_password(service,'api')
                if not client.key:
                    parser.error('No saved key for this destination.')
        except Exception:
            parser.error('Device key unavailable. Check the optional keyring package or use --key prompt.')
    return client
