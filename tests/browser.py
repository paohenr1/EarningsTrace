"""Browser smoke tests against a standalone checkout, using synthetic files."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
chrome = (os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium")
          or "C:/Program Files/Google/Chrome/Application/chrome.exe")

script = r"""
addEventListener('load',async()=>{
  const verify=(ok,msg)=>{if(!ok)throw Error(msg)}
  try{
    const find=s=>document.querySelector(s)
    {
      const speakerLines=[
        'CFO: Revenue grew.', 'We also reduced costs.',
        'Operating margin: 17%', 'This is unattributed.',
        'Élodie Martin: Not verified yet.',
        '### **Élodie Martin — Chief Financial Officer**', '', 'Cash flow improved.',
        '', 'No speaker here.', '**Operator:** Next question.',
        'Unknown: Thank you.', 'Still unattributed.',
        '**Élodie Martin**: We will follow up.',
        'Other Person', 'Not Élodie’s speech.', '## Financial Results', 'No speaker here either.'
      ]
      const expectedSpeakers=[
        'CFO','CFO',null,null,null,null,null,'Élodie Martin',null,null,
        'Operator',null,null,'Élodie Martin',null,null,null,null
      ]
      verify(JSON.stringify(detectSpeakers(speakerLines))===JSON.stringify(expectedSpeakers),'speaker boundaries')
      verify(searchPattern('free cash flow').exec('Our free cashflow rose.')[0]==='free cashflow','preserve cashflow spelling')
      verify(!searchPattern('free cash flow').test('Operating cash flow rose.'),'distinct cash flow metrics')
      verify(!searchPattern('cash flow').test('cashflowchart'),'cashflow is a whole word')
      verify(!companyScope(['Segment results.', '** **Consolidated revenue reached $40 billion.', 'Free cash flow was $5 billion.']).excluded.has(2),'formatted scope')
      verify(companyScope(['Cloud segment.', "Now let's turn to consolidated results.", 'Revenue was $40 billion.']).excluded.size===1,'return to consolidated scope')
      verify(detectSpeakers(['Alex Smith','','EVP and CFO at Example','','00:10:21','','Sales rose.']).at(-1)==='Alex Smith','name with timestamp')
      verify(detectSpeakers(['** Pat Green, SVP and CFO, Example: **Hello.', '', 'Sales rose.']).at(-1)==='Pat Green','bold roles')
      verify(detectSpeakers(['Operator','Sam T. Green','','One.','','Two.','Operator','Sam T. Green'])[5]==='Sam T. Green','repeated names')
      verify(!detectSpeakers(['Product Highlights','','Product Highlights','','Sales rose.']).at(-1),'repeated headings without operator')
      const prepared=['Amy Hood, chief financial officer', 'AMY HOOD:', '', 'First paragraph.', '', 'Cash flow rose.', 'OTHER PERSON:', 'Question?']
      verify(detectSpeakers(prepared).slice(1).join('|')==='||AMY HOOD||AMY HOOD||','standalone cue and handoff')
      verify(!detectSpeakers(['NET INCOME:', 'Profit rose.', 'NET INCOME: Higher.'])[1],'heading is not a speaker')
      verify(!companyScope(['Cloud segment.', 'Now, back to total company results.', 'Free cash flow was $5 billion.']).excluded.has(2),'company transition')
      verify(companyScope(['Consolidated results were strong. Azure revenue was $8 billion.']).excluded.has(0),'mixed scope')
      verify(!detectSpeakers([...prepared.slice(0,6),'Questions and Answers','','How did demand change?']).at(-1),'Q&A ends prepared remarks')
      verify(!detectSpeakers([...prepared.slice(0,6),'Question-and-answer session','','How did demand change?']).at(-1),'hyphenated Q&A')
      verify(companyScope(['This quarter, Azure revenue was $8 billion.']).excluded.has(0),'named revenue after period')
      verify(suggestLabels('Microsoft Q1 FY2025 [Microsoft IR].md').join('|')==='Microsoft|Q1 FY2025','source labels')
      verify(detectSpeakers(['Élodie Martin: New file.'])[0]===null,'speaker names stay within one call')
      verify(detectSpeakers(['**CFO: Hello.**'])[0]==='CFO','full bold cue')
      const repeated=detectSpeakers(['Operator: Hello','Susan Li: Hi','Net Income: Strong','Susan Li: Thanks','Net Income: Stable'])
      verify(repeated.join('|')==='Operator|Susan Li||Susan Li|','recurring name labels')
      const comparing=()=>find('#workspace').getClientRects().length>0
      verify(!comparing(),'empty start')
      const light=document.body.classList.contains('light')
      find('#theme').click()
      verify(document.body.classList.contains('light')!==light,'comparison theme')
      find('#theme').click()
      verify(document.title.includes('EarningsTrace')&&find('.brand').textContent.trim()==='EarningsTrace','reader brand')
      const orchardSample=['Revenue was $24 million.\nOperating margin was 15%.\nFree cash flow was negative $5 million.',
    'Revenue was $27 million.\nOperating margin was 17%.\nFree cash flow was negative $2 million.']
  await Promise.all(uploads.map((input,i)=>setFile(input,new File([orchardSample[i]],'Orchard Ferry · Q'+(i+1)+' 2025.txt'))))
      verify(comparing()&&!find('#metrics')&&find('#preview').hidden&&find('#download').disabled,'manual comparison starts empty')
      async function visit(link){
        const changed=new Promise(resolve=>window.addEventListener('hashchange',resolve,{once:true}))
        link.click()
        await changed
        verify(document.documentElement.scrollWidth<=innerWidth,'workspace width')
      }
      searchFiles('cash flow')
      verify(find('[type=search]').value==='cash flow'&&find('#phraseHint').textContent.includes('How did cash flow compare?'),'literal search question')
      let copied=''
      Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{copied=text}}})
      const picks=document.querySelectorAll('#reader input[type=radio]')
      picks[0].click()
      verify(find('#download').disabled,'one selection')
      picks[1].click()
      verify(!find('#download').disabled,'manual pair')
      verify(find('#download').getBoundingClientRect().top<find('#preview').getBoundingClientRect().top,'export before long evidence')
      if(innerWidth>950){
        const region=find('#preview>div')
        region.focus()
        verify(document.activeElement===region&&region.scrollHeight>region.clientHeight,'long evidence scrolls by keyboard')
        for(const i of [0,1]){
          picks[i].click()
          const quote=region.children[i].querySelector('.passage').getBoundingClientRect()
          const box=region.getBoundingClientRect()
          verify(quote.top>=box.top-1&&quote.bottom<=box.bottom+1,'selected passage in view')
        }
      }
      await find('#copyQuotes').onclick()
      verify(copied.includes('“Free cash flow was negative $5 million.”')&&copied.includes('Q1 2025.txt · Line 3')&&
        copied.includes('Q2 2025.txt · Line 3')&&copied.includes('Speaker unknown'),'copy exact quotes and sources')
      searchFiles('was')
      find('#reader footer button:last-child').click()
      verify(find('#reader [aria-current]').innerText.includes('Operating margin')&&find('#preview').innerText.includes('negative $5 million'),'step without changing selection')
      navigator.clipboard.writeText=async()=>{throw Error('blocked')}
      await find('#copyQuotes').onclick()
      verify(!find('#quoteText').hidden&&find('#quoteText').value===copied,'manual copy fallback')
      await visit(find('nav a'))
      verify(find('#pages').innerText.includes('Q1 2025.txt'),'upload overview')
      verify(find('#changes').innerText.includes('negative $5 million') && find('#topics').innerText.includes('Earlier 1'),'overview facts')
      await visit(find('#topics button'))
      verify(find('nav .current').textContent==='Transcript' &&
        document.querySelectorAll('#reader section p').length===2,'research search')
      verify(find('#reader select').hidden,'unlabelled calls')
      verify(find('#pairHint').innerText.includes('Both lines selected'),'completed pair on return')
      find('#research details').open=true
      find('#questions button:last-child').click()
      verify(find('#pages input').value==='cash flow' && document.querySelectorAll('#reader mark').length===2,'suggested question')
      await visit(find('nav a:nth-child(2)'))
      verify(find('#pages').innerText.includes('Free cash flow was negative $5 million.'),'analysis source')
      await visit(find('#pages button'))
      verify(comparing()&&find('#preview').innerText.includes('negative $5 million'),'analysis to evidence')
      find('#reset').click()
      verify(!comparing() && find('#download').disabled,'reset')
      const drop=new DataTransfer()
      drop.items.add(new File(['Revenue was $10 million.'],'first.md'))
      await find('.drop').ondrop({preventDefault(){},dataTransfer:drop})
      verify(!comparing() && find('.drop span').textContent==='first.md','single drop')
      const second=find('.drop:last-child input')
      const blank=new DataTransfer()
      blank.items.add(new File(['   '],'blank.txt'))
      second.files=blank.files
      await second.onchange()
      verify(!comparing() && find('.drop.loaded span').textContent==='first.md' &&
        find('.drop:last-child small').textContent.includes('empty'),'invalid second')
      for(const input of document.querySelectorAll('#files input[type=file]')){
        const files=new DataTransfer()
        files.items.add(new File(['Margin\rRevenue <b>rose</b>\r\nRevenue B\nRevenue C'],'test.txt'))
        input.files=files.files
        await input.onchange()
      }
      verify(comparing(),'two valid calls')
      find('[type=search]').value='revenue'
      find('[type=search]').dispatchEvent(new Event('input'))
      verify([...document.querySelectorAll('section p small')].map(n=>n.textContent).join()===
        'Line 2,Line 3,Line 4,Line 2,Line 3,Line 4' && !find('section b'),'literal search')
      const file=find('input[type=file]')
      const bad=new DataTransfer()
      bad.items.add(new File(['bad'],'invalid.pdf'))
      file.files=bad.files
      await file.onchange()
      find('[type=search]').dispatchEvent(new Event('input'))
      verify(find('#files [role=status]').textContent.includes('2 MB'),'persistent error')
      const panels=[...document.querySelectorAll('section')]
      async function loadCall(panel,name,body){
        const field=document.querySelectorAll('#files input')[panels.indexOf(panel)]
        const dt=new DataTransfer()
        dt.items.add(new File([body],name))
        field.files=dt.files
        // Keep large fixture reads on the virtual clock. The initial pair uses native File.text().
        field.files[0].text=async()=>body
        await field.onchange()
      }
      function searchFiles(value){
        find('[type=search]').value=value
        find('[type=search]').dispatchEvent(new Event('input'))
      }
      await loadCall(panels[0],'unicode.txt','İstanbul [change].')
      searchFiles('[change]')
      verify(find('#reader mark').textContent==='[change]','literal Unicode highlight')
      await loadCall(panels[0],'one.md',speakerLines.join('\n'))
      await visit(find('nav a[href="#view-transcript"]'))
      const filter=find('#reader select')
      verify(!filter.hidden && filter.getClientRects().length,'speaker filter visible')
      filter.value='Élodie Martin'
      filter.onchange()
      verify([...panels[0].querySelectorAll('p small')].map(n=>n.textContent).join()==='Line 8 · Élodie Martin,Line 14 · Élodie Martin','speaker lines')
      await visit(find('nav a[href="#view-compare"]'))
      verify(!filter.value && panels[0].querySelectorAll('p').length===10,'release transcript filter')
      searchFiles('')
      for(const [i,panel] of panels.entries()){
        const filler='Coastal Rail freight shipments grew with seasonal demand. '.padEnd(99)+'\n'
        await loadCall(panel,'Q'+(i+1)+'.txt',filler.repeat(19998)+'CFO: full year\nOperating margin was '+(17+i)+'%.')
        searchFiles('')
        verify(panel.querySelectorAll('p').length===10 && panel.textContent.includes('of 20000 lines'),'bounded results')
        panel.querySelector('footer button:last-child').click()
        verify(panel.querySelector('p small').textContent==='Line 11','paging')
      }
      searchFiles('seasonal demand')
      for(let i=0;i<10;i++)panels[0].querySelector('footer button:last-child').click()
      verify(panels[0].querySelector('[aria-current] small').textContent==='Line 11'&&
        panels[1].querySelector('[aria-current] small').textContent==='Line 1','independent passage cursors cross pages')
      panels[0].querySelector('footer button').click()
      verify(panels[0].querySelector('[aria-current] small').textContent==='Line 10','previous match across pages')
      searchFiles('operating margin')
      verify(document.documentElement.scrollWidth<=innerWidth,'file comparison overflow')
      for(const panel of [...panels].reverse()){
        verify(!panel.querySelector('details'),'lean transcript')
        panel.querySelector('[type=radio]').click()
      }
      verify(find('#nearby').textContent==='Hide context' &&
        find('#preview').innerText.includes('CFO: full year'),'context visible by default')
      find('#nearby').click()
      verify(!find('#preview').innerText.includes('CFO: full year'),'collapse context')
      find('#nearby').click()
      let exported
      searchFiles('17%')
      verify(panels[1].innerText.includes('No literal match')&&!find('#download').disabled,'one-sided search retains pair')
      searchFiles('absent phrase')
      verify(find('#preview').innerText.includes('Q1.txt · Line 20000') &&
        find('#preview .passage').innerText==='Operating margin was 17%.' &&
        !find('section p'),'review selected evidence after search')
      await visit(find('nav a[href="#view-transcript"]'))
      const jumps=panels.map(panel=>panel.querySelector('.selected-line'))
      verify(jumps.every(button=>!button.hidden && button.textContent.includes('20000')),'hidden selections disclosed')
      jumps[0].click()
      verify(find('#pages input').value==='' && jumps[0].hidden && !jumps[1].hidden &&
        document.activeElement===panels[0].querySelector('input:checked'),'jump clears excluding filter and focuses selection')
      jumps[1].click()
      verify(jumps.every(button=>button.hidden) && panels.every(panel=>
        panel.querySelector('input:checked')?.parentElement.textContent==='Line 20000 · CFO'),'both selections retained')
      await visit(find('nav a[href="#view-compare"]'))
      const NativeBlob=Blob
      window.Blob=class extends NativeBlob{
        constructor(parts,options){super(parts,options);exported=parts.join('').replace(/^\uFEFF/,'')}
      }
      HTMLAnchorElement.prototype.click=function(){verify(this.download==='earningstrace-comparison.tsv','download filename')}
      find('#download').click()
      verify(exported.split('\r\n').slice(1).join('|')===
        'Earlier call\tQ1.txt\t20000\tOperating margin was 17%.|Later call\tQ2.txt\t20000\tOperating margin was 18%.','export evidence')
      await loadCall(panels[0],'empty.txt','')
      verify(!find('#download').disabled && panels[0].querySelector('p') &&
        find('#files [role=status]').textContent.includes('Previous file kept'),'keep evidence on failed replacement')
    }
    document.body.textContent='PASS'
  }catch(e){document.body.textContent='FAIL '+e}
})
"""

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
    temp=Path(folder)
    for sub in ('core','web'):
        shutil.copytree(root/sub,temp/sub)
    entry=subprocess.run([chrome,'--headless','--disable-gpu','--no-first-run','--disable-background-networking',
        '--user-data-dir='+str(temp/'profile'),'--virtual-time-budget=3000','--dump-dom',
        (temp/'web/index.html').as_uri()],capture_output=True,timeout=60,check=True)
    assert b'id="files"' in entry.stdout and b'Orchard Ferry' not in entry.stdout, 'entry opens empty reader'
    for name,width in [('import',1280),('import',390)]:
        path=temp/'web'/(name+'.html')
        path.write_text((root/'web'/path.name).read_text(encoding='utf8')+'<script>'+script+'</script>',encoding='utf8')
        result=subprocess.run([chrome,'--headless','--disable-gpu','--no-first-run','--disable-background-networking',
            '--user-data-dir='+str(temp/'profile'),f'--window-size={width},900','--virtual-time-budget=30000','--dump-dom',
            path.as_uri()+'#overview'],capture_output=True,timeout=90,check=True)
        assert b'>PASS</body>' in result.stdout,result.stdout[-240:]
        print(name,width,'passed')
