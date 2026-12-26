"""Reader provider boundaries. HTTP stays on loopback, outbound transports are simulated."""
from http.client import HTTPConnection
from contextlib import closing
import io
import json
import os
from pathlib import Path
import sys
from threading import Thread
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import analysis
import providers

class Handler(analysis.Handler):
    def log_message(self,*args):
        pass

endpoint='https://example.invalid/v1/chat/completions'
with patch.dict(os.environ, {'CALLNOTE_CHAT_KEY':'old'}, clear=True):
    assert providers.Provider('compatible',['example'],endpoint).key=='old'
    os.environ['EARNINGSTRACE_CHAT_KEY']='new'
    assert providers.Provider('compatible',['example'],endpoint).key=='new'
for bad in ['http://example.invalid/chat/completions','https://me@example.invalid/chat/completions',
            endpoint+'?key=secret',endpoint+'#test',None]:
    try:
        providers.Provider('compatible',['test'],bad)
    except ValueError:
        continue
    raise AssertionError(bad)

def response(kind, text):
    if kind=='openai':
        result=dict(status='completed',output=[dict(type='message',content=[dict(type='output_text',text=text)])],
                    usage=dict(total_tokens=15))
    elif kind=='anthropic':
        result=dict(stop_reason='end_turn',content=[dict(type='text',text=text)],
                    usage=dict(input_tokens=8,output_tokens=5,cache_read_input_tokens=2))
    else:
        result=dict(choices=[dict(finish_reason='stop',message=dict(content=text))],usage=dict(total_tokens=15))
    return io.BytesIO(json.dumps(result).encode())

def exercise(kind):
    primary,secondary=('gpt-6-luna','gpt-6.2-sol') if kind=='openai' else ('example/one','example/two')
    client=providers.Provider(kind,[] if kind=='openai' else [primary,secondary],
                              endpoint if kind=='compatible' else None,limit=4)
    client.key='private-test-value'
    calls=[['Revenue was $5 million.'],['Revenue was $6 million.']]
    body=dict(calls=calls,model=primary,reviewer=secondary)
    headers={'Content-Type':'application/json','X-EarningsTrace-Session':client.session}
    with analysis.ThreadingHTTPServer(('127.0.0.1',0),Handler,client) as server, patch('providers.build_opener') as opener:
        Thread(target=server.serve_forever,daemon=True).start()
        headers['Origin']='http://127.0.0.1:'+str(server.server_port)
        def request(path,status=200):
            with closing(HTTPConnection('127.0.0.1',server.server_port,timeout=6)) as conn:
                conn.request('POST',path,json.dumps(body),headers)
                res=conn.getresponse()
                data=res.read()
                assert res.status==status,(res.status,data)
                assert client.key.encode() not in data
                return json.loads(data)
        with closing(HTTPConnection('127.0.0.1',server.server_port)) as conn:
            conn.request('GET','/web/import.html')
            html=conn.getresponse().read().decode()
            assert client.key not in html and primary in html and f'data-provider="{client.name}"' in html
        with closing(HTTPConnection('127.0.0.1',server.server_port)) as conn:
            conn.request('GET','/web/import.html',headers={'Host':'example.invalid'})
            res=conn.getresponse()
            assert res.status==403 and client.session.encode() not in res.read()
        with patch.dict(headers,Origin='https://example.invalid'):
            request('/workspace',403)
            request('/analyze',403)
        assert (request('/estimate')['estimate'] is None)==(kind!='openai')
        request('/analyze',403)
        headers['X-EarningsTrace-Consent']=primary+'|'+secondary
        headers['X-EarningsTrace-Session']='stale'
        request('/analyze',409)
        headers['X-EarningsTrace-Session']=client.session
        assert not opener.called
        row=dict(metric='revenue',earlier=0,later=0,earlier_amount='$5 million',later_amount='$6 million',approximate=False)
        transport=opener.return_value.open
        transport.side_effect=[response(kind,json.dumps(dict(rows=[row]))),
                               response(kind,json.dumps(dict(rows=[dict(row,later_amount='$9 million')],review=''))),
                               response(kind,'{"items":[]}'),TimeoutError()]
        result=request('/analyze')
        assert result['rows'][0]['amounts'][1]['literal']=='$6 million'
        assert result['reviewed']['withheld']==1
        for i,entry in enumerate(transport.call_args_list):
            req=entry.args[0]
            wire=json.loads(req.data)
            assert req.full_url==client.url and wire['model']==[primary,secondary][i]
            assert client.key not in str(wire)
            if kind=='anthropic':
                assert req.get_header('X-api-key')==client.key and 'system' in wire
            else:
                assert req.get_header('Authorization')=='Bearer '+client.key
            data=json.loads(wire['input'] if kind=='openai' else wire['messages'][-1]['content'])
            assert data['earlier']==[[0,calls[0][0]]] and ('candidates' in data)==bool(i)
        body.update(reviewer='',question='What changed?')
        headers['X-EarningsTrace-Consent']=primary+'|research'
        assert request('/analyze')['items']==[]
        assert request('/usage')==dict(requests=3,limit=4,unknown=0,tokens=45)
        request('/analyze',502)
        request('/analyze',429)
        assert request('/usage')==dict(requests=4,limit=4,unknown=1,tokens=45)
        assert transport.call_count==4
        server.shutdown()
    print(kind,'passed')

for kind in providers.PRESETS:
    exercise(kind)
with patch.dict(os.environ,{'OPENAI_API_KEY':'unused'},clear=True):
    assert not providers.Provider('anthropic',['sample']).key
    with patch.object(sys,'argv',['reader','--key','prompt']),patch.object(providers,'getpass',return_value='temporary'):
        assert providers.configure().key=='temporary'
assert providers.NoRedirect().redirect_request(None,None,307,'',{},endpoint) is None

class FakeStore:
    __module__='keyring.backends.Windows'
    def __init__(self):
        self.records={}
    def set_password(self,service,account,key):
        self.records[service,account]=key
    def get_password(self,service,account):
        return self.records.get((service,account))
    def delete_password(self,service,account):
        del self.records[service,account]

store=FakeStore()
with patch.dict(sys.modules,keyring=SimpleNamespace(get_keyring=lambda:store)), patch.object(providers,'getpass',return_value='test-only'):
    for action in ['save','device','forget']:
        with patch.object(sys,'argv',['reader','--provider','anthropic','--model','example','--key',action]):
            try:
                assert providers.configure().key=='test-only'
            except SystemExit as exc:
                assert action=='forget' and exc.code==0
    assert not store.records
    store.records['Callnote '+providers.PRESETS['anthropic'][2],'api']='existing'
    with patch.object(sys,'argv',['reader','--provider','anthropic','--model','example','--key','device']):
        assert providers.configure().key=='existing'
