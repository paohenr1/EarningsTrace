"""Local workspace snapshots. The database owns references to immutable UTF-8 files."""
from contextlib import closing, contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
from tempfile import NamedTemporaryFile, TemporaryDirectory
import time
from uuid import UUID
from zipfile import ZipFile, ZIP_DEFLATED


def data_dir():
    configured = os.getenv('EARNINGSTRACE_HOME') or os.getenv('CALLNOTE_HOME')
    if configured:
        return Path(configured).expanduser().resolve()
    root = Path.home() / '.earningstrace'
    legacy = Path.home() / '.callnote'
    if not (root / 'earningstrace.db').exists() and (legacy / 'callnote.db').exists():
        return legacy
    return root


def label(value, limit):
    if not isinstance(value, str) or len(value) > limit or '\0' in value:
        raise ValueError
    return value.strip()


class Library:
    def __init__(self, root):
        self.root = root
        self.files = root / 'transcripts'
        self.database = root / 'earningstrace.db'
        if not self.database.exists() and (root / 'callnote.db').exists():
            self.database = root / 'callnote.db'

    @contextmanager
    def transaction(self):
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.files.mkdir(mode=0o700, parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.database, timeout=10)) as db, db:
            db.execute('PRAGMA foreign_keys=ON')
            # Serialize filesystem operations with the references, even across launchers.
            db.execute('BEGIN IMMEDIATE')
            db.execute('''CREATE TABLE IF NOT EXISTS workspaces(
                id TEXT PRIMARY KEY, saved INTEGER NOT NULL, name TEXT NOT NULL, state TEXT NOT NULL)''')
            db.execute('''CREATE TABLE IF NOT EXISTS sources(
                workspace TEXT REFERENCES workspaces(id) ON DELETE CASCADE,
                slot INTEGER NOT NULL, digest TEXT NOT NULL, filename TEXT NOT NULL,
                company TEXT NOT NULL, period TEXT NOT NULL, PRIMARY KEY(workspace,slot))''')
            db.execute('CREATE INDEX IF NOT EXISTS by_text ON sources(digest)')
            db.execute('CREATE TABLE IF NOT EXISTS cleanup(digest TEXT PRIMARY KEY)')
            yield db

    def path(self, digest):
        if len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest):
            raise ValueError
        return self.files / (digest + '.txt')

    def read(self, digest):
        data = self.path(digest).read_bytes()
        if sha256(data).hexdigest() != digest:
            raise ValueError
        return data.decode('utf8')

    def save(self, db, body):
        uid = str(UUID(body['id']))
        name = label(body['name'], 140)
        state = body['snapshot'].copy()
        if set(state) - {'version','files','selection','metric','comparison','comparisonVersion',
                         'researchLog','mode','model','reviewer','search','view','broader','notes'}:
            raise ValueError
        files = state.pop('files')
        if not name or state['version'] != 2 or len(files) != 2 or len(state['selection']) != 2:
            raise ValueError
        if not isinstance(state['researchLog'], list) or state['mode'] not in ('local','ai'):
            raise ValueError
        record = json.dumps(state, ensure_ascii=False, allow_nan=False)
        db.execute('INSERT INTO workspaces VALUES (?,?,?,?)',
                   (uid, time.time_ns() // 1_000_000, name, record))
        pending = {}
        for slot, file in enumerate(files):
            filename = label(file['name'], 512)
            company, period = (label(t, 80) for t in file['tags'])
            text = file['text']
            data = text.encode('utf8')
            if not filename.lower().endswith(('.md','.txt','.markdown')) or not text.strip() or len(data)>2_000_000:
                raise ValueError
            digest = sha256(data).hexdigest()
            db.execute('INSERT INTO sources VALUES (?,?,?,?,?,?)',
                       (uid, slot, digest, filename, company, period))
            pending[digest] = data
        for digest, data in pending.items():
            target = self.path(digest)
            if target.exists():
                self.read(digest)
                continue
            temp = NamedTemporaryFile(dir=self.files, delete=False)
            try:
                with temp:
                    temp.write(data)
                    temp.flush()
                    os.fsync(temp.fileno())
                os.replace(temp.name, target)
            finally:
                Path(temp.name).unlink(missing_ok=True)
        if os.name == 'posix':
            fd = os.open(self.files, os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        return uid

    def cleanup(self, db):
        pending = False
        for digest, in db.execute('SELECT digest FROM cleanup').fetchall():
            if not db.execute('SELECT 1 FROM sources WHERE digest=?',(digest,)).fetchone():
                try:
                    self.path(digest).unlink(missing_ok=True)
                except OSError:
                    pending = True
                    continue
            db.execute('DELETE FROM cleanup WHERE digest=?',(digest,))
        return pending

    def request(self, body):
        action = body['action']
        if action == 'list' and not self.database.exists():
            return dict(keys=[], sources=[])
        with self.transaction() as db:
            if action == 'list':
                keys, sources = {}, {}
                for uid, saved, name, slot, digest, filename, company, period in db.execute(
                    '''SELECT id,saved,name,slot,digest,filename,company,period
                       FROM workspaces JOIN sources ON workspace=id ORDER BY saved DESC,id,slot'''):
                    keys.setdefault(uid,[saved,uid,name]).append((company+' '+period).strip())
                    sources.setdefault(digest, dict(digest=digest, name=filename, tags=[company,period]))
                return dict(keys=list(keys.values()), sources=list(sources.values()), cleanupPending=self.cleanup(db))
            if action == 'save':
                return dict(id=self.save(db, body))
            if action == 'source':
                digest = body['digest']
                if not db.execute('SELECT 1 FROM sources WHERE digest=?',(digest,)).fetchone():
                    raise ValueError
                return dict(text=self.read(digest))
            uid = str(UUID(body['id']))
            rows = db.execute('SELECT digest,filename,company,period FROM sources WHERE workspace=? ORDER BY slot',
                              (uid,)).fetchall()
            if len(rows)!=2:
                raise ValueError
            if action == 'open':
                state = json.loads(db.execute('SELECT state FROM workspaces WHERE id=?',(uid,)).fetchone()[0])
                state['files'] = [dict(name=name,tags=[company,period],text=self.read(digest))
                                  for digest,name,company,period in rows]
                return state
            if action != 'delete':
                raise ValueError
            db.execute('DELETE FROM workspaces WHERE id=?',(uid,))
            db.executemany('INSERT OR IGNORE INTO cleanup VALUES (?)',[(r[0],) for r in rows])
        # Commit removal first. Recheck references under a new lock before cleanup.
        try:
            with self.transaction() as db:
                self.cleanup(db)
        except (OSError, sqlite3.Error):
            # The next library listing retries the durable cleanup queue.
            pass
        return {}

    def backup(self):
        """Keep the latest two explicit backups, excluding indexes and caches."""
        if not self.database.exists():
            raise ValueError('No local workspaces to back up.')
        folder = self.root / 'backups'
        folder.mkdir(mode=0o700, exist_ok=True)
        with self.transaction() as db:
            target = folder / 'current.zip'
            with TemporaryDirectory(dir=folder) as temp:
                snapshot = Path(temp) / 'earningstrace.db'
                staging = Path(temp) / 'pending.zip'
                # Include committed WAL pages and omit free pages from deleted rows.
                with closing(sqlite3.connect(self.database)) as reader:
                    reader.execute('VACUUM INTO ?', (str(snapshot),))
                with ZipFile(staging, 'w', compression=ZIP_DEFLATED) as out:
                    out.write(snapshot, snapshot.name)
                    for digest, in db.execute('SELECT DISTINCT digest FROM sources'):
                        out.writestr('transcripts/'+digest+'.txt', self.read(digest))
                if target.exists():
                    target.replace(folder / 'previous.zip')
                staging.replace(target)
        return target


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Back up saved EarningsTrace workspaces.')
    parser.add_argument('--backup', action='store_true', required=True)
    parser.parse_args()
    print(Library(data_dir()).backup())
