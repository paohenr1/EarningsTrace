from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
from pathlib import Path
import os
import shutil
import sqlite3
from unittest.mock import patch
import subprocess
import sys
import tempfile
import threading
from uuid import uuid4
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'core'))
import analysis
from workspaces import Library, data_dir

chrome = os.environ.get('CHROME') or shutil.which('google-chrome') or shutil.which('chromium') or 'C:/Program Files/Google/Chrome/Application/chrome.exe'

test = r"""
<script>
window.onload=async()=>{
  const check=(ok,msg)=>{if(!ok)throw Error(msg+' '+saveStatus.textContent)}
  const reset=async()=>{document.querySelector('#reset').click();await listCopies()}
  const save=async name=>{
    saveCopy.click()
    copyName.value=name
    await document.querySelector('#commitCopy').onclick()
    check(saveStatus.textContent.includes('Saved'),name)
  }
  try{
    window.confirm=()=>true
    await listCopies()
    if(location.hash==='#save'){
      check(!copies.children.length,'fresh library')
      await setFile(uploads[0],new File(['CEO: Demand rose.\nSales increased.'],'ACE Q1 2025.txt'))
      await setFile(uploads[1],new File(['CFO: Demand fell.'],'ACE Q2 2025.md'))
      history.replaceState(null,'','#view-compare')
      showPage()
      askMode.click()
      const info=document.getElementById(ask.getAttribute('aria-describedby'))
      check(info.innerText.includes('OPENAI_API_KEY')&&info.innerText.includes('--key prompt')&&qaSend.disabled,'missing key guidance before estimate')
      findMode.click()
      query.value='demand'
      query.dispatchEvent(new Event('input'))
      for(const row of document.querySelectorAll('#reader input[type=radio]'))row.click()
      annotations.open=true
      const period=annotations.querySelector('input'),memo=annotations.querySelector('textarea')
      period.value='Q2 2025'
      memo.value='Check the horizon'
      memo.dispatchEvent(new Event('input',{bubbles:true}))
      let clipboard=''
      Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{clipboard=text}}})
      await copyNotes.onclick()
      check(clipboard.includes('Forecast period (analyst) · Q2 2025')&&clipboard.includes('Analyst note · Check the horizon'),'explicit copy')
      await copyQuotes.onclick()
      check(!clipboard.includes('Check the horizon')&&!clipboard.includes('Forecast period'),'ordinary copy private')
      check((await deviceRequest('list')).keys.length===0,'implicit save')
      await reset()
      check(!undoReset.hidden,'undo available')
      await undoReset.onclick()
      check(query.value==='demand'&&pair.size===2&&pair.get(labels[1]).line==='CFO: Demand fell.','undo restores search and pins')
      check(!(await storage('getAllKeys')).length&&!(await deviceRequest('list')).keys.length,'undo stays in memory')
      saveWhere.value='browser'
      await save('Browser copy')
      check(!openSaved.hidden,'saved work discoverable')
      await openSaved.onclick()
      check(document.activeElement===filterCopies&&!library.hidden,'saved search focused')
      await copies.querySelector('button').onclick()
      check(pair.size===2,'browser reopen')
      check(annotations.querySelector('textarea').value==='Check the horizon','browser notes')
      saveWhere.value='device'
      await save('First pair')
      await reset()
      check(copies.children.length===2,'both stores')
      check((await storage('getAllKeys')).length===1,'original retained')
      await undoReset.onclick()
      query.value='demands'
      query.dispatchEvent(new Event('input'))
      for(const button of document.querySelectorAll('#reader .broaden'))await button.onclick()
      const related=document.querySelectorAll('#reader input[type=radio]')
      check(related.length===2,'one related result per call')
      for(const row of related)row.click()
      saveWhere.value='browser'
      await save('Related pair')
      await reset()
      const savedPair=[...copies.children].find(row=>row.innerText.includes('Related pair'))
      await savedPair.querySelector('button').onclick()
      history.replaceState(null,'','#view-compare')
      showPage()
      check(query.value==='demands'&&document.querySelectorAll('#reader input:checked').length===2,'both related selections restored')
      check(!document.querySelector('#carryover').innerText&&!download.disabled,'restored related pair needs no clearing or rerun')
      await copyQuotes.onclick()
      check(clipboard.includes('CEO: Demand rose.')&&clipboard.includes('CFO: Demand fell.'),'restored quotes retain original wording')
    }else{
      check(copies.children.length===1&&copies.innerText.includes('First pair'),'restart')
      check(!document.querySelector('#reuse').hidden,'reuse available')
      const pick=document.querySelectorAll('#reuse select')
      pick[0].selectedIndex=2
      await pick[0].onchange()
      check(reports.get(labels[0]).lines[0]==='CFO: Demand fell.','reuse later as earlier')
      await setFile(uploads[1],new File(['Sales rose.'],'ACE Q3 2025.md'))
      await save('Second pair')
      await reset()
      check((await deviceRequest('list')).sources.length===3,'overlapping sources')
      filterCopies.value='ace q1'
      filterCopies.oninput()
      check(copies.firstChild.hidden&&!copies.lastChild.hidden,'label search')
      filterCopies.value=''
      filterCopies.oninput()
      await copies.lastChild.firstChild.onclick()
      check(pair.size===2&&pair.get(labels[0]).line==='CEO: Demand rose.'&&query.value==='demand','restore selections')
      check(location.hash==='#view-overview'&&main.dataset.view==='overview','saved Compare opens on Overview')
      const resume=document.querySelector('#resume')
      check(document.activeElement===pages.querySelector('h1')&&resume.innerText.includes('Earlier call · Line 1 / Later call · Line 1'),'resume link and focus after restore')
      const resumed=new Promise(resolve=>window.addEventListener('hashchange',resolve,{once:true}))
      resume.click()
      await resumed
      check(location.hash==='#view-compare'&&!saveStatus.textContent&&document.activeElement.id==='title','resume clears confirmation and focuses Compare')
      check(!document.querySelector('#evidence details[open]')&&!download.disabled,'restore collapsed with export available')
      check(annotations.querySelector('input').value==='Q2 2025'&&annotations.querySelector('textarea').value==='Check the horizon','device notes')
      check(!consent.checked&&!qaConsent.checked,'no consent restored')
      const left=document.querySelector('#reader section')
      const more=left.querySelector('.broaden')
      const find=text=>{query.value=text;query.dispatchEvent(new Event('input'))}
      find('sales increases')
      check(!more.hidden&&left.innerText.includes('No literal match'),'empty search')
      more.focus()
      for(let i=0;i<60&&!left.innerText.includes('Related results');i++)await new Promise(resolve=>setTimeout(resolve,50))
      check(left.innerText.includes('Related results'),'automatic local search')
      check(document.activeElement===more,'lost keyboard focus')
      check(left.innerText.includes('Sales increased.')&&pair.size===2&&pair.get(labels[0]).number===1,'broader result kept pins')
      left.querySelector('input[type=radio]').click()
      check(pair.get(labels[0]).number===2&&pair.get(labels[1]).number===1,'select original line')
      check(!annotations.querySelector('textarea').value,'note stays with original line')
      await reset()
      await undoReset.onclick()
      check(location.hash==='#view-compare'&&pages.hidden,'undo returns to active tab')
      check(left.querySelector('input:checked')&&left.innerText.includes('Sales increased.'),'broader pin visible after undo')
      history.replaceState(null,'','#view-analysis')
      showPage()
      document.querySelector('#pages article button').click()
      history.replaceState(null,'','#view-compare')
      showPage()
      check(query.value==='sales increases'&&left.querySelector('input:checked'),'context preserves broader match')
      const outside=document.querySelector('#evidence .outside:not([hidden])')
      check(outside?.innerText.includes('Later call')&&outside.innerText.includes('Line 1'),'carryover beside export')
      check(document.querySelector('#carryover').innerText===outside.innerText,'only stale selection visible')
      outside.click()
      check(!document.querySelector('#carryover').innerText,'no stale warning after clearing')
      check(download.disabled&&pair.size===1&&pair.has(labels[0])&&!copyQuotes.disabled,'remove only stale pin')
      await more.onclick()
      check(!left.querySelector('input[type=radio]')&&!left.querySelector('.selected-line').hidden,'hidden selection')
      find('sales guidance per GPU hour')
      await more.onclick()
      const weak=left.querySelector('details')
      check(weak&&!weak.open&&weak.innerText.includes('Weak matches')&&!left.innerText.includes('Sales increased.'),'weak results collapsed')
      weak.querySelector('summary').click()
      check(left.innerText.includes('Sales increased.')&&left.innerText.includes('Missing terms'),'weak results available on demand')
      find('sales increases hourly')
      await more.onclick()
      check(left.innerText.includes('Missing terms')&&left.innerText.includes('hourly')&&!left.innerText.includes('increases, hourly'),'missing terms')
      await more.onclick()
      const stale=more.onclick()
      find('demand')
      await stale
      check(!left.innerText.includes('Sales increased.')&&left.innerText.includes('Match 1 of 1 · Line '),'stale result')
      await more.onclick()
      check(left.innerText.includes('No additional keyword matches')&&left.querySelectorAll('input[type=radio]').length===1,'exclude literal')
      find('')
      check(more.hidden,'clear broader search')
      await reset()
      await copies.lastChild.lastChild.onclick()
      check(copies.children.length===1&&(await deviceRequest('list')).sources.length===2,'delete safely')
      await copies.firstChild.firstChild.onclick()
      check(reports.get(labels[0]).file==='ACE Q2 2025.md','shared source survived')
      check(main.dataset.view==='overview'&&!pair.size,'saved Overview reopens without a selection')
      check(model.value==='example-a'&&!reviewer.value&&document.querySelector('#retryOption').hidden,'new provider after restart')
      mode.value='ai'
      await mode.onchange()
      check(document.querySelector('#transfer').textContent.includes('Anthropic')&&progress.textContent.includes('Price unavailable')&&send.disabled,'provider disclosure')
      reviewer.value='example-b'
      await reviewer.onchange()
      check(progress.textContent.includes('request limit')&&confirmation.hidden,'two steps exceed limit')
      await usageButton.onclick()
      check(document.querySelector('#usageSummary').innerText.includes('0 of 1 requests'),'request cap')
    }
    await fetch('/done',{method:'POST',body:'ok'})
  }catch(e){await fetch('/done',{method:'POST',body:e.stack+' '+e.message})}
}
</script>
"""

class TestHandler(analysis.Handler):
    def log_message(self,*args):
        pass

    def do_POST(self):
        if self.path!='/done':
            return super().do_POST()
        self.server.result=self.rfile.read(int(self.headers['Content-Length'])).decode()
        self.reply(200,{})
        self.server.done.set()

    def reply(self,status,data,mime='application/json'):
        if mime=='text/html':
            data+=test.encode()
        super().reply(status,data,mime)


def run(root,step):
    with analysis.ThreadingHTTPServer(('127.0.0.1',0),TestHandler) as server:
        if step=='save':
            server.provider.key=None
        if step=='restore':
            server.provider=analysis.Provider('anthropic',['example-a','example-b'],limit=1)
            server.provider.key='offline'
        server.library=Library(root)
        server.done=threading.Event()
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            port=server.server_port
            client=HTTPConnection('127.0.0.1',port)
            client.request('POST','/workspace','{"action":"list"}',{'Content-Type':'application/json','Origin':'https://example.org'})
            with client.getresponse() as response:
                assert response.status==403
                response.read()
            client.close()
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                with subprocess.Popen([chrome,'--headless','--disable-gpu','--no-first-run','--disable-background-networking',
                         '--user-data-dir='+profile,f'http://127.0.0.1:{port}/web/import.html#{step}'],
                         stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) as browser:
                    try:
                        assert server.done.wait(35),'browser timed out'
                        assert server.result=='ok',server.result
                    finally:
                        browser.terminate()
        finally:
            server.shutdown()


weak_lines=['Next to segment guidance.','150 million hours of gaming.','Revenue per user rose.','Azure annual guidance.']
weak_hits=analysis.broader_lines(dict(lines=weak_lines,phrase='Azure guidance per GPU hour',exclude=[]))
assert {r['index'] for r in weak_hits}=={0,1,3} and all(r['weak'] for r in weak_hits)
mixed=analysis.broader_lines(dict(lines=weak_lines*5+['GPU pricing for Azure by the hour.'],phrase='Azure guidance per GPU hour',exclude=[]))
assert len(mixed)==5 and mixed[0]['index']==20 and not mixed[0].get('weak')
forecasts=['Cloud growth guidance for the segment included storage.']*6+[
    'In storage, we expect Q3 revenue growth of 8% in constant currency.']
assert analysis.broader_lines(dict(lines=forecasts,phrase='storage growth guidance',exclude=[]))[0]==dict(index=6,missing=['guidance'])
currency=['Storage bookings grew in constant currency.']*6+[
    'In storage, we expect Q3 revenue growth to be between 10% and 11% in constant currency.']
assert analysis.broader_lines(dict(lines=currency,phrase='storage growth in constant currency',exclude=[]))[0]['index']==6
short=['Storage contracts grew. We expect strong demand.']*6+[
    'In storage, we expect Q3 revenue growth to be between 10% and 11% in constant currency.']
for term in ('guidance','outlook','forecast'):
    assert analysis.broader_lines(dict(lines=short,phrase='storage '+term,exclude=[]))[0]==dict(index=6,missing=[term])
short_currency=['Cloud sales rose in constant currency. We invested in new products across the portfolio with a focus on data management and storage.']*6+[currency[-1]]
assert analysis.broader_lines(dict(lines=short_currency,phrase='storage constant currency',exclude=[]))[0]['index']==6
assert analysis.broader_lines(dict(lines=['Cats']*8,phrase='cat',exclude=[0]))==[
    dict(index=i,missing=[]) for i in range(1,6)]
with tempfile.TemporaryDirectory() as folder:
    root=Path(folder)/'local'
    run(root,'save')
    db=Library(root)
    assert len(list(db.files.glob('*.txt')))==2
    db.backup()
    run(root,'restore')
    assert len(list(db.files.glob('*.txt')))==2
    db.backup()
    uid=db.request(dict(action='list'))['keys'][0][1]
    def duplicate(i):
        copy=db.request(dict(action='open',id=uid))
        return db.request(dict(action='save',name='Copy '+str(i),id=str(uuid4()),snapshot=copy))
    keeper=sqlite3.connect(db.database)
    try:
        assert keeper.execute('PRAGMA journal_mode=WAL').fetchone()==('wal',)
        keeper.execute('BEGIN')
        assert keeper.execute('SELECT count(*) FROM workspaces').fetchone()==(1,)
        with ThreadPoolExecutor(max_workers=4) as pool:
            assert len(list(pool.map(duplicate,range(4))))==4
        assert len(list(db.files.glob('*.txt')))==2
        assert Path(str(db.database)+'-wal').stat().st_size>0
        db.backup()
    finally:
        keeper.close()
    assert len(list((root/'backups').glob('*.zip')))==2
    for name,count in [('previous',1),('current',5)]:
        restored=Library(Path(folder)/name)
        with ZipFile(root/'backups'/(name+'.zip')) as z:
            assert 'earningstrace.db' in z.namelist()
            z.extractall(restored.root)
        assert len(restored.request(dict(action='list'))['keys'])==count
        assert restored.request(dict(action='open',id=uid))['files'][1]['text']=='Sales rose.'
        if count==1:
            with patch.object(Path,'unlink',side_effect=PermissionError):
                restored.request(dict(action='delete',id=uid))
                listing=restored.request(dict(action='list'))
                assert not listing['keys'] and listing['cleanupPending']
            assert not restored.request(dict(action='list'))['cleanupPending']
            assert not list(restored.files.glob('*.txt'))
    with patch.object(Path,'home',return_value=Path(folder)), patch.dict(os.environ,clear=True):
        assert data_dir()==Path(folder)/'.earningstrace'
        legacy=Path(folder)/'.callnote'
        with ZipFile(root/'backups'/'current.zip') as z:
            z.extractall(legacy)
        (legacy/'earningstrace.db').rename(legacy/'callnote.db')
        assert Library(data_dir()).request(dict(action='open',id=uid))['files'][1]['text']=='Sales rose.'
        os.environ['CALLNOTE_HOME']=str(root)
        assert data_dir()==root
        os.environ['EARNINGSTRACE_HOME']=str(legacy)
        assert data_dir()==legacy
    next(db.files.glob('*.txt')).write_text('damaged')
    try:
        db.request(dict(action='open',id=uid))
    except ValueError:
        pass
    else:
        raise AssertionError('corrupt transcript was accepted')
    print('Cross-profile restart, reuse, shared deletion, concurrent saves, backups and integrity passed')
