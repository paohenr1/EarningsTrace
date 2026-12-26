"""Run the local AI reader with synthetic calls and no external requests."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
from unittest.mock import patch

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'core'))
import analysis

def comparable(metric, left, right, first, second):
    row = dict(metric=metric, earlier=0, later=0, earlier_amount=first,
               later_amount=second, approximate=False)
    return bool(analysis.validate([[left], [right]], dict(rows=[row]))['rows'])


margin = 'GAAP gross margin was 74%, and non-GAAP gross margin was 75%.'
for rate, valid in [('70%', True), ('72%', False)]:
    assert comparable('gross margin', margin, 'GAAP gross margins were 70%, and non-GAAP gross margins were 72%.',
                      '74%', rate) == valid
flow = 'Free cash flow was $2 billion this quarter and $9 billion for the trailing 12 months.'
assert comparable('free cash flow', flow, 'We generated $3 billion of free cashflow in the fourth quarter.',
                  '$2 billion', '$3 billion')
assert not comparable('free cash flow', flow, flow, '$2 billion', '$9 billion')
assert comparable('free cash flow', 'Trailing twelve-month free cash flow was $4 billion.',
                  'Trailing 12 month free cash flow was $3 billion.', '$4 billion', '$3 billion')
for other in ['Trailing 12 month free cash flow was $3 billion.',
              'Free cash flow was $3 billion, for the first nine months.',
              'Free cash flow was $3 billion to $5 billion.',
              'Free cash flow increased by $3 billion.',
              'Free cash flow was not $3 billion.',
              'We expect free cash flow of $3 billion.',
              'Operating cash flow was $3 billion. Free cash flow was $1 billion.',
              'Free cash flow was $3 billion for the full year.',
              'Free cash flow was $3 billion. Sales were $3 billion.']:
    assert not comparable('free cash flow', flow, other, '$2 billion', '$3 billion'), other
assert comparable('gross margin', 'Gross margin improved to 60%.', 'Gross margin was 70%.', '60%', '70%')
assert not comparable('gross margin', 'Gross margin increased by 5%.', 'Gross margin was 70%.', '5%', '70%')
assert analysis.company_scope(['Cloud segment.', "Now let's turn to consolidated results.", 'Revenue was $40 billion.'])[0] == {0}
assert analysis.company_scope(['Segment results.', '**\u00a0**Consolidated revenue reached $40 billion.', 'Free cash flow was $5 billion.'])[0] == {0}

with patch.object(analysis, 'urlopen') as fetch:
    fetch.return_value.__enter__.return_value.read.return_value = (
        b'<p>intro<br>BRETT IVERSEN:<br>SATYA NADELLA:<br>' + b'Growth. '*4000 +
        b'<br>AMY HOOD:<br>Revenue rose.<br>END<br>footer</p>')
    demo = analysis.microsoft_call(1)
    body = fetch.return_value.__enter__.return_value.read
    body.return_value = body.return_value.replace(
        b'BRETT IVERSEN:', b'BRETT IVERSEN: Welcome to our Q2 FY2025 earnings conference call.')
    try:
        analysis.microsoft_call(1)
    except ValueError:
        pass
    else:
        raise AssertionError('wrong quarter accepted')
    assert 'earnings-fy-2025-q1' in demo and 'intro' not in demo
    assert demo.endswith('AMY HOOD:\n\nRevenue rose.\n\nEND')

assert analysis.company_scope(['Consolidated revenue was $40 billion. The cloud segment grew 20%.',
                               'Free cash flow was $2 billion.'])[0] == set()
assert analysis.company_scope(['Cloud segment.', 'Consolidated results were strong. Azure revenue was $8 billion.'])[0] == {0, 1}
quarter = 'Consolidated revenue was $40 billion this quarter.'
assert analysis.company_scope([quarter, 'Consolidated revenue was $150 billion for the fiscal year.']) == ({1}, False)
assert analysis.company_scope(['This quarter, Azure revenue was $8 billion.'])[0] == {0}
assert analysis.company_scope(['Cloud segment.', 'Turning to consolidated results, revenue was $40 billion this quarter.'])[0] == {0}
assert analysis.company_scope([quarter, 'Consolidated revenue was $150 billion for the full year.']) == ({1}, False)
assert analysis.company_scope([quarter, 'Consolidated revenue was $41 billion this quarter.'])[1]

assert analysis.checked_amount(['Revenue was $26.8 billion.'], 0, '$26.8 million', False) is None
assert analysis.checked_amount(['Free cash flow was negative $4 million.'], 0, '$4 million', False) is None
assert analysis.checked_amount(['Gross margin was 14%.'], -1, '14%', True) is None
assert analysis.checked_amount(['Free cash flow was minus $5 million.'],0,'minus $5 million',False)['value']==-5
assert analysis.checked_amount(['Free cash flow was minus $5 million.'],0,'$5 million',False) is None
assert not analysis.validate([['Revenue was $10 million in Canadian dollars.'],['Revenue was $12 million in USD.']],
    dict(rows=[dict(metric='revenue', earlier=0, later=0, earlier_amount='$10 million',
                    later_amount='$12 million', approximate=False)]))['rows']
assert analysis.checked_amount(['Net income was $2,035,000,000.'], 0, '$2,035,000,000', False)['value']==2035
for text in ['$2,035,000,000', '$2,035,000 million', '-$2,035,000', '$2,035,000.45']:
    assert analysis.checked_amount([text], 0, '$2,035,000', False) is None
assert not analysis.validate([['Net sales were $1 billion.'], ['Net sales were $2,035,000,000.']],
    dict(rows=[dict(metric='revenue', earlier=0, later=0, earlier_amount='$1 billion',
                    later_amount='$2,035,000,000', approximate=False)]))['rows']
for literal in ('approximately $4 billion', '$4 billion'):
    assert analysis.checked_amount(['Free cash flow was approximately $4 billion.'], 0, literal, False)['approximate']
assert analysis.checked_amount(['Free cash flow was $4 billion.'], 0, 'approximately $4 billion', False) is None

for transition in ('Now back to total company results.', 'Now, back to total company results.'):
    assert analysis.company_scope(['Cloud segment.', 'Revenue was $8 billion.', transition,
                                   'Free cash flow was $2 billion.'])[0] == {0, 1}
assert analysis.company_scope(['Segment details are online.',
    'Thank you, Alex. This quarter, revenue was $40 billion, and earnings per share was $3.'])[0] == {0}
for segment in [['Cloud segment. Revenue was $8 billion.'], ['Cloud division:', '', 'Revenue was $8 billion.'],
                ['Cloud segment.', 'This quarter, revenue was $8 billion.']]:
    result = analysis.validate([['Revenue was $40 billion.'], segment],
        dict(rows=[dict(metric='revenue', earlier=0, later=len(segment)-1,
                        earlier_amount='$40 billion', later_amount='$8 billion', approximate=False)]))
    assert result['withheld']==1 and not result['rows']

chrome = os.environ.get('CHROME') or shutil.which('google-chrome') or shutil.which('chromium') or 'C:/Program Files/Google/Chrome/Application/chrome.exe'
qa_calls = [['', 'Demand fell.'], ['Demand rose.']]
def cite(index, quote, claim=None):
    return dict(index=index,quote=quote,claim=claim or quote)


qa_item = dict(question='What changed?', earlier=[cite(1,'Demand fell')], later=[cite(0,'Demand rose')])
def accepts(item, calls=qa_calls):
    return bool(analysis.validate_research(calls,dict(items=[item]))['items'])


assert accepts(qa_item)
spaced = 'Free cash flow was $24.5 billion'
source = spaced.replace('5 ', '5\u00a0')
def space_result(line, quote=spaced):
    item = dict(qa_item, earlier=[cite(0,quote)])
    return analysis.validate_research([[line],qa_calls[1]],dict(items=[item]))['items']

assert space_result('Reported: '+source+'.')[0]['earlier'][0]['quote']==source
assert not space_result(source+' and '+spaced)
assert not space_result(source,spaced.replace('24.5','24.6'))
assert not space_result(source,spaced.replace('$','-$'))
assert not space_result(source,spaced.replace('5 ','5\n'))
assert not accepts(dict(qa_item,earlier=[cite(0,spaced)]),[spaced.split('5 '),qa_calls[1]])
for index,quote in [(True,'Demand fell'),(-1,'Demand fell'),(2,'Demand fell'),(1,'Demand rose'),
                    (1,'demand fell'),(1,' '),(1,42)]:
    assert not accepts(dict(qa_item,earlier=[cite(index,quote)]))
assert not accepts(dict(qa_item,later=[]))
assert not accepts(dict(qa_item,question='See line 2'))
assert accepts(dict(qa_item,earlier=[cite(0,'Up 5%.')]),[['Up 5%.'],qa_calls[1]])
assert not accepts(dict(qa_item,earlier=[cite(0,'Did demand collapse')]),[['Analyst: Did demand collapse?'],qa_calls[1]])
for line,quote,claim in [
    ('Loss was ($12 billion).','Loss was ($12 billion).','Income was $12 billion.'),
    ('Loss was ($12 billion).','$12 billion','Income was $12 billion.'),
    ('First $12 billion then $12 billion.','$12 billion','Sales were $12 billion.'),
    ('Loss was negative $12 billion.','$12 billion','Income was $12 billion.'),
]:
    assert not accepts(dict(qa_item,earlier=[cite(0,quote,claim)]),[[line],qa_calls[1]])
source='Sales were $12 billion.'
for claim in ['Sales were $12 million','Sales were $2 billion','Sales rose 8%','See earlier line 0']:
    assert not accepts(dict(qa_item,earlier=[cite(0,source,claim)]),[[source],qa_calls[1]])
assert not accepts(dict(qa_item,later=qa_item['later']+[cite(0,'Demand rose','Growth 25%')]))

intro='Welcome to Example’s conference call for the third quarter of fiscal 2027.'
actual='Gross margins were 74.8% and 74.9%.'
def period_result(claim, quote=actual, opening=intro):
    item=dict(qa_item, later=[cite(1,quote,claim)])
    return analysis.validate_research([qa_calls[0],[opening,quote]],dict(items=[item]))['items']


fallback=period_result('Q3 '+actual)[0]['later'][0]
assert fallback['claim']=='' and fallback['quote']==actual
assert fallback['context']['index']==0 and fallback['context']['quote'] in intro
assert fallback['context']['label']=='Q3 FY2027'
assert not period_result('Q2 '+actual)
assert not period_result('Q3 '+actual,opening='We expect stronger Q3 FY2027 results.')
assert not period_result('Q3 '+actual,opening=intro+' Welcome to our Q4 2027 financial results conference call.')
assert not period_result('Q3 '+actual,opening='Welcome to this event. Our conference call for Q3 2027 is scheduled.')
assert not accepts(dict(qa_item,later=[cite(1,actual,'Q3 '+actual)]),
                   [qa_calls[0],[intro,'Turning to the previous year. '+actual]])
assert not period_result('Q3 margins were 80%.')
for line in ['Last year gross margins were 74.8%.','Next quarter margins are expected to be 74.8%.',
             'Margins were 74.8% in Q2.', 'Margins were 74.8% in 2025.']:
    assert not period_result('Q3 margins were 74.8%.',line)
assert not period_result('Q3 revenue was $3 billion.','Revenue was $3 billion.',opening='Unknown')
assert period_result(actual)[0]['later'][0]['claim']==actual

heading='# Example FY25 Third Quarter Earnings Conference Call'
relative='And this quarter, free cash flow was $20.3 billion.'
dated='Q3 FY25 free cash flow was $20.3 billion.'
def relative_result(claim, quote=relative, line=None):
    item=dict(qa_item, later=[cite(1,quote,claim)])
    return analysis.validate_research([qa_calls[0],[heading,line or 'Collections increased. '+quote]],dict(items=[item]))['items']

recovered=relative_result(dated)
assert recovered and recovered[0]['later']==[dict(index=1,quote=relative,claim='')]
for altered in ['Q3 FY25 revenue was $20.3 billion.', 'Q3 FY25 free cash flow was $20.3 million.',
                'Q3 FY25 free cash flow was $25.6 billion.']:
    assert not relative_result(altered)
assert not relative_result(dated,relative.replace('this quarter','last quarter'))
assert not relative_result(dated,line='We did not say '+relative)
assert not relative_result(dated,line=relative+' '+relative)

payload,_=analysis.prepare(qa_calls,question='')
invalid=dict(qa_item,question='Follow-up?',later=[])
first=json.dumps(dict(items=[qa_item,qa_item,invalid]))
for retry, replies, expected in [
    (False,[first],1),
    (True,[json.dumps(dict(items=[qa_item]))],1),
    (True,[first,TimeoutError()],1),
    (True,[first,json.dumps(dict(items=[invalid,qa_item]))],1),
    (True,[first,json.dumps(dict(items=[dict(qa_item,question='Follow-up?')]))],2),
]:
    with patch.object(analysis.Provider,'send',side_effect=replies) as mock:
        outcome=analysis.research(qa_calls,payload,'',retry,mock)
        assert len(outcome['items'])==expected and mock.call_count==len(replies)
        if len(replies)==2:
            assert json.loads(mock.call_args.args[0]['input'])['questions']==['Follow-up?']
            assert outcome['withheld']==2-expected

requests = []

for primary in analysis.MODELS:
    calls = [['Revenue was $5 million.'], ['Revenue was $6 million.']]
    payload, cost = analysis.prepare(calls, primary)
    assert payload['model'] == primary and cost > 0
    for second in ['', *analysis.MODELS]:
        sequence = []
        def agree(p):
            sequence.append(p['model'])
            return '{"rows":[],"review":""}'
        outcome = analysis.analyze(calls, payload, second, agree)
        assert sequence == ([primary, second] if second else [primary])
        assert ('reviewed' in outcome) == bool(second)


def simulate(self, payload):
    requests.append(payload)
    if payload['text']['format']['name']=='research':
        data=json.loads(payload['input'])
        if 'questions' in data:
            assert data['questions']==['What was later income?']
            return json.dumps(dict(items=[dict(question=data['questions'][0],
                earlier=[cite(1,'$26.8 billion')],later=[cite(1,'$15.8 billion')])]))
        question=data['question']
        item=dict(question=question or 'How did income change?',
                  earlier=[cite(1,'$26.8 billion','Net income was $26.8 billion.')],
                  later=[cite(1,'$15.8 billion','Net income was $15.8 billion.')])
        if question:
            item['later']=[cite(1,'Net income was $15.8 billion.','Q3 net income was $15.8 billion.')]
        return json.dumps(dict(items=[item] if question else [item,dict(item,question='What was later income?',later=[cite(0,'Wrong line')])]))
    if 'review' in payload['text']['format']['schema']['properties']:
        if payload['model']=='gpt-6.1-terra':
            raise TimeoutError
        return json.dumps(dict(rows=[],review='Check periods.'))
    return json.dumps(dict(rows=[
        dict(metric='net income', approximate=False, earlier=1, later=1,
             earlier_amount='$26.8 billion', later_amount='$15.8 billion'),
        dict(metric='revenue', approximate=False, earlier=1, later=1,
             earlier_amount='$26.8 million', later_amount='$15.8 million'),
    ]))


seed = b"""<script>
if(!sessionStorage.getItem('saved')){
  const old=indexedDB.open('callnote.workspaces',1)
  old.onupgradeneeded=()=>old.result.createObjectStore('copies').add({
    version:1,files:[{name:'A.txt',text:'Earlier'},{name:'B.txt',text:'Later'}],
    researchLog:[],mode:'local',selection:[1,1],metric:['metrics','Revenue','1,1'],view:'compare',search:''
  },[1,'old','Existing workspace'])
  old.onsuccess=()=>old.result.close()
}
</script>"""

script = r"""<script>
window.onload=async()=>{
  const check=(v,msg)=>{if(!v)throw Error(msg)}
  try{
    const inputs=document.querySelectorAll('input[type=file]')
    async function load(i){
      const files=new DataTransfer()
      files.items.add(new File([(i?'Welcome to our Q3 2026 financial results conference call.':'CFO')+'\nNet income was $'+(i?'15.8':'26.8')+' billion.'],'private-'+i+'.txt'))
      inputs[i].files=files.files
      await inputs[i].onchange()
    }
    if(!sessionStorage.getItem('saved')){
    await listCopies()
    check(copies.textContent.includes('Existing workspace'),'upgrade retains old key')
    await copies.querySelector('button').onclick()
    check(pair.size===2&&!document.querySelector('[data-change]')&&
      document.querySelector('#preview .passage').textContent==='Earlier','restore legacy excerpts without automatic metrics')
    check(reports.get(labels[1]).lines[0]==='Later','upgrade retains old text')
    document.querySelector('#reset').click()
    await storage('delete',[1,'old','Existing workspace'])
    for(let i=0;i<3;i++)for(let j=i+1;j<4;j++){
      demoFirst.selectedIndex=i
      demoLast.selectedIndex=j-1
      await document.querySelector('#loadDemo').onclick()
      check(reports.size===2&&query.value==='cash flow'&&mode.value==='local','demo load')
      check(labels.every((label,k)=>reports.get(label).lines[0]==='Cash flow Q'+([i,j][k]+1)),'selected quarters')
      document.querySelector('#reset').click()
    }
    await load(0)
    await load(1)
    check(mode.value==='local'&&analysis.hidden,'default local')
    mode.value='ai'
    await mode.onchange()
    check(!analysis.hidden&&!estimate.disabled&&model.value==='gpt-6-luna'&&!reviewer.value,'estimate ready')
    check(progress.textContent.includes('Estimated $')&&send.disabled,'estimate and consent')
    await usageButton.onclick()
    check(document.querySelector('#usageSummary').innerText.includes('0 requests'),'local estimate uses no credits')
    quiet.click()
    document.querySelector('#usageDialog button').click()
    await estimate.onclick()
    check(!progress.textContent.includes('$')&&consent.parentElement.hidden&&!send.disabled,'optional notices')
    await usageButton.onclick()
    quiet.click()
    document.querySelector('#usageDialog button').click()
    await estimate.onclick()
    check(!consent.parentElement.hidden&&send.disabled&&!consent.checked,'restore explicit approval')
    await send.onclick()
    consent.click()
    await load(1)
    check(send.disabled&&confirmation.hidden&&!consent.checked,'new pair needs permission')
    await estimate.onclick()
    consent.click()
    await send.onclick()
    check(findings.querySelectorAll('button').length===1&&progress.textContent.includes('1 withheld'),progress.textContent)
    check(findings.textContent.includes('−$11B'),'delta')
    check(!estimate.getClientRects().length && document.querySelectorAll('#preview mark').length===2,'results first')
    document.querySelector('#settingsTitle').click()
    check(estimate.getClientRects().length && document.querySelector('#transfer').getClientRects().length,'reopen setup')
    findings.querySelector('button').click()
    check(document.activeElement===document.querySelector('#preview summary'),'source focus')
    check([...document.querySelectorAll('#preview mark')].map(m=>m.textContent).join('|')===
      '$26.8 billion|$15.8 billion','source highlights')
    check(document.querySelector('#preview').innerText.includes('Line 2')&&!download.disabled,'evidence')
    window.confirm=()=>false
    mode.value='local'
    await mode.onchange()
    check(mode.value==='ai'&&findings.textContent.includes('−$11B'),'keep AI results')
    await load(0)
    check(findings.textContent.includes('−$11B')&&!download.disabled,'cancel replacement')
    window.confirm=()=>true
    model.value='gpt-6.2-sol'
    await model.onchange()
    check(download.disabled&&!document.querySelector('#reader input:checked'),'clear stale AI evidence')
    consent.click()
    reviewer.value='gpt-6.2-astra'
    await reviewer.onchange()
    check(send.disabled&&!consent.checked&&progress.textContent.includes('analysis + $'),'reset and breakdown')
    consent.click()
    const pending=send.onclick()
    document.querySelector('#reader input[type=radio]').click()
    await pending
    check(download.disabled && document.querySelector('#preview .passage').textContent==='CFO','preserve manual evidence')
    check(findings.textContent.includes('Check periods.')&&findings.textContent.includes('Initial · '),'disagreement')
    reviewer.value='gpt-6.1-terra'
    await reviewer.onchange()
    consent.click()
    await send.onclick()
    check(findings.textContent.includes('Review failed')&&findings.textContent.includes('−$11B'),'fallback')
    history.pushState(null,'','#view-transcript')
    showPage()
    research.querySelector('details').open=true
    document.querySelector('#qa').open=true
    await qaEstimate.onclick()
    check(!qaConfirm.hidden&&qaSend.disabled&&qaStatus.textContent.includes('with Terra'),'research estimate')
    qaConsent.click()
    qaRetry.click()
    check(qaConfirm.hidden&&qaSend.disabled&&!qaConsent.checked,'changed retry resets consent')
    qaRetry.click()
    await qaEstimate.onclick()
    qaConsent.click()
    ask.value='Why?'
    ask.oninput()
    await qaSend.onclick()
    check(qaConfirm.hidden&&!qaConsent.checked&&!answers.children.length,'changed question')
    ask.value=''
    await qaEstimate.onclick()
    qaConsent.click()
    await qaSend.onclick()
    check(answers.children.length===2&&qaStatus.textContent.includes('Terra recovered 1')&&answers.textContent.includes('Terra retry'),qaStatus.textContent)
    check(answers.querySelectorAll('button').length===4 &&
      answers.querySelector('button').textContent.includes('Line 2'),'source labels use one-based lines')
    answers.querySelector('button').click()
    check(document.activeElement.closest('p').textContent.includes('$26.8 billion'),'source jump')
    answers.querySelectorAll('button')[1].click()
    check(document.activeElement.closest('p').querySelector('mark').textContent==='$15.8 billion','later quote jump')
    ask.value='What happened to earnings?'
    qaModel.value='gpt-6.1-terra'
    qaModel.onchange()
    await qaEstimate.onclick()
    qaConsent.click()
    await qaSend.onclick()
    check(answers.children.length===3&&answers.firstChild.textContent.includes(ask.value),'custom question')
    const latest=answers.firstChild
    check(latest.textContent.includes('Call period only')&&!latest.textContent.includes('Q3 net income'),'no unsupported inference')
    const links=latest.querySelectorAll('button')
    links[1].click()
    check(document.activeElement.closest('p').textContent.includes('Welcome to our Q3'),'source of period')
    links[2].click()
    check(document.activeElement.closest('p').textContent.includes('$15.8 billion'),'separate result source')
    findings.querySelector('button').click()
    saveCopy.click()
    copyName.value='Offline check'
    await document.querySelector('#commitCopy').onclick()
    check(saveStatus.textContent.includes('Saved'),saveStatus.textContent)
    sessionStorage.setItem('saved','yes')
    location.reload()
    return
    }
    window.confirm=()=>true
    await listCopies()
    check(!library.hidden&&copies.children.length===1,'stored workspace')
    const prior=window.fetch
    const key=(await storage('getAllKeys'))[0]
    const db=await requestValue(indexedDB.open('callnote.workspaces'))
    const raw=()=>db.transaction('copies','readwrite').objectStore('copies')
    const countTexts=()=>requestValue(db.transaction('texts').objectStore('texts').count())
    const copy=await requestValue(raw().get(key))
    check(!copy.files[0].text&&await countTexts()===2,'transcripts stored separately')
    const legacy=structuredClone(copy)
    delete legacy.comparisonVersion
    await requestValue(raw().put(legacy,key))
    await copies.querySelector('button').onclick()
    check(!findings.children.length&&pair.size===2&&answers.children.length===3,'old results retain excerpts and research only')
    document.querySelector('#reset').click()
    await listCopies()
    const blocked=structuredClone(copy)
    blocked.comparison.rows[0].amounts[0].index=99999
    await requestValue(raw().put(blocked,key))
    await copies.querySelector('button').onclick()
    check(!findings.querySelector('button')&&pair.size===2,'withheld rows retain original selections')
    document.querySelector('#reset').click()
    await listCopies()
    copy.model='retired'
    await requestValue(raw().put(copy,key))
    let requestsOnOpen=0
    window.fetch=()=>{requestsOnOpen++;throw Error('unexpected network')}
    try{await copies.querySelector('button').onclick()}finally{window.fetch=prior}
    check(model.selectedIndex>=0,'available model fallback')
    check(requestsOnOpen===0&&saveStatus.textContent.includes('Opened'),saveStatus.textContent)
    check(main.dataset.view==='transcript'&&answers.children.length===3,'restored answers')
    check(findings.textContent.includes('−$11B')&&document.querySelectorAll('#preview mark').length===2,'restored comparison')
    check(send.disabled&&qaSend.disabled&&!consent.checked&&!qaConsent.checked,'fresh permissions')
    answers.querySelector('button').click()
    check(document.activeElement.closest('p').textContent.includes('$26.8 billion'),'restored research link')
    await setFile(uploads[0],new File([''],'empty.txt'))
    check(answers.children.length===3&&findings.children.length,'invalid replacement retained results')
    await load(0)
    check(!findings.children.length&&send.disabled,'stale data')
    check(!answers.children.length&&!ask.value&&qaSend.disabled,'research reset')
    document.querySelector('#reset').click()
    await listCopies()
    await copies.querySelector('button:last-child').onclick()
    check(library.hidden&&!(await storage('getAllKeys')).length,'removed from storage')
    mode.value='local'
    await mode.onchange()
    const orchardSample=['Revenue was $24 million.\nOperating margin was 15%.\nFree cash flow was negative $5 million.',
    'Revenue was $27 million.\nOperating margin was 17%.\nFree cash flow was negative $2 million.']
  await Promise.all(uploads.map((input,i)=>setFile(input,new File([orchardSample[i]],'Orchard Ferry · Q'+(i+1)+' 2025.txt'))))
    document.querySelectorAll('#reader input[type=radio]')[1].click()
    check(await countTexts()===0,'remove unreferenced transcripts')
    saveCopy.click()
    check(fields[0][0].value==='Orchard Ferry'&&fields[1][1].value==='Q2 2025','suggest labels')
    fields[0][0].value='ORCH'
    await document.querySelector('#commitCopy').onclick()
    await setFile(uploads[1],new File(['Revenue was $30 million.'],'Orchard Ferry Q3 2025.txt'))
    saveCopy.click()
    await document.querySelector('#commitCopy').onclick()
    check(await countTexts()===3,'three bodies for overlapping pairs')
    document.querySelector('#reset').click()
    await listCopies()
    filterCopies.value='orch q2'
    filterCopies.oninput()
    check(copies.firstChild.hidden&&!copies.lastChild.hidden,'search company and quarter')
    filterCopies.value=''
    filterCopies.oninput()
    await copies.firstChild.lastChild.onclick()
    check(await countTexts()===2,'retain shared call')
    await listCopies()
    await copies.querySelector('button').onclick()
    check(pair.size===1&&pair.get(labels[0]).number===2&&download.disabled,'manual line restored alone')
    check(document.querySelectorAll('#reader input:checked').length===1,'no stale automatic selection')
    document.querySelector('#reset').click()
    db.close()
    await fetch('/test-result',{method:'POST',body:'PASS'})
  }catch(e){await fetch('/test-result',{method:'POST',body:String(e)+' '+e.stack})}
}
</script>"""


finished = threading.Event()
results = []


class TestHandler(analysis.Handler):
    def do_POST(self):
        if self.path != '/test-result':
            return super().do_POST()
        results.append(self.rfile.read(int(self.headers['Content-Length'])).decode())
        self.reply(200,{})
        finished.set()

    def reply(self, status, data, mime='application/json'):
        if mime == 'text/html':
            data = data.replace(b'</title>', b'</title>' + seed, 1) + script.encode()
        super().reply(status, data, mime)


with patch.object(analysis.Provider, 'send', simulate), patch.dict(os.environ, OPENAI_API_KEY='offline'):
    with analysis.ThreadingHTTPServer(('127.0.0.1', 0), TestHandler) as server:
        server.demo_call=lambda q: f'Cash flow Q{q}'
        threading.Thread(target=server.serve_forever, daemon=True).start()
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            with subprocess.Popen([chrome, '--headless', '--disable-gpu', '--no-first-run',
                    '--disable-background-networking', '--user-data-dir='+folder,
                    f'http://127.0.0.1:{server.server_port}/web/import.html'],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as browser:
                try:
                    assert finished.wait(35), 'Browser did not finish'
                finally:
                    browser.terminate()
        server.shutdown()
        assert results == ['PASS'], results
        assert [p['model'] for p in requests]==['gpt-6-luna','gpt-6.2-sol','gpt-6.2-astra','gpt-6.2-sol','gpt-6.1-terra','gpt-6-luna','gpt-6.1-terra','gpt-6.1-terra']
        assert all(p['store'] is False for p in requests)
        assert [r['metric'] for r in json.loads(requests[2]['input'])['candidates']]==['net income']
        assert json.loads(requests[0]['input'])=={
            'earlier':[[0,'CFO'],[1,'Net income was $26.8 billion.']],
            'later':[[0,'Welcome to our Q3 2026 financial results conference call.'],[1,'Net income was $15.8 billion.']]}
        print('Consent, payload, source amounts and selection passed')
