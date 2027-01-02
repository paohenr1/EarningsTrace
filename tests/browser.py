import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading

root = Path(__file__).resolve().parents[1]
chrome = (os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium")
          or "C:/Program Files/Google/Chrome/Application/chrome.exe")

script = r"""
addEventListener('load',async()=>{
  const verify=(ok,msg)=>{if(!ok)throw Error(msg)}
  try{
    const find=s=>document.querySelector(s)
    {
      const change=metricChange('cash flow',[{value:-500,unit:'$M',index:0},{value:1.5,unit:'$B',index:1}])
      verify(change.text==='Cash flow · −$500M → $1.5B (+$2,000M)','saved comparison label preserves mixed units')
      const cells=[document.createElement('span'),document.createElement('span')]
      drawBars(cells,change.values)
      const [early,late]=cells.map(cell=>cell.firstChild.style)
      verify(early.getPropertyValue('--from')==='0%'&&early.getPropertyValue('--size')==='25%'&&
        late.getPropertyValue('--from')==='25%'&&late.getPropertyValue('--size')==='75%','signed bars share a zero and units')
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
      const speech=[...prepared.slice(0,6),'To share just one example: demand rose.', '', 'Gaming hours rose.', 'New Analyst: Why?']
      verify(detectSpeakers(speech).slice(-4).join('|')==='AMY HOOD||AMY HOOD|','colon within remarks and new speaker')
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
      const exchange=['Operator','Next question.','Ada Chen – North Research – Analyst','What changed?',
        'Ravi Das – Harbor Rail – Group Head, Retail','Sales grew.','Sam Lee – Harbor Rail – Guest','More detail.']
      verify(detectSpeakers(exchange).join('|')==='|Operator||Ada Chen||Ravi Das||','affiliated speakers and unknown handoff')
      const mixed=companyScope(['Worldwide revenue was $44 billion. Retail segment revenue was $9 billion.',
        'Revenue was $8 billion.'])
      verify(mixed.allows(0,'revenue','$44 billion')&&!mixed.allows(0,'revenue','$9 billion')&&
        !mixed.allows(1,'revenue','$8 billion')&&!mixed.allows(0,'free cash flow','$44 billion'),'company amount only')
      const repeated=detectSpeakers(['Operator: Hello','Susan Li: Hi','Net Income: Strong','Susan Li: Thanks','Net Income: Stable'])
      verify(repeated.join('|')==='Operator|Susan Li||Susan Li|','recurring name labels')
      const comparing=()=>find('#workspace').getClientRects().length>0
      verify(!comparing(),'empty start')
      verify(find('#demoCalls summary').innerText.includes('Requires Python 3.10+'),'standalone demo requirement visible before opening')
      verify(find('#demoCalls summary').getBoundingClientRect().top<find('#files').getBoundingClientRect().top,'demo before upload areas')
      const light=document.body.classList.contains('light')
      find('#theme').click()
      verify(document.body.classList.contains('light')!==light,'comparison theme')
      find('#theme').click()
      verify(document.title.includes('EarningsTrace')&&find('.brand').textContent.trim()==='EarningsTrace','reader brand')
      const orchardSample=['Revenue was $24 million.\nOperating margin was 15%.\nFree cash flow was negative $5 million.',
    'Revenue was $27 million.\nOperating margin was 17%.\nFree cash flow was negative $2 million.']
      history.replaceState(null,'','#view-compare')
      await Promise.all(uploads.map((input,i)=>setFile(input,new File([orchardSample[i]],'Orchard Ferry · Q'+(i+1)+' 2025.txt'))))
      verify(main.dataset.view==='overview'&&!pair.size&&!query.value,'new pair starts on an independent overview')
      verify(find('#callSummary').innerText.includes('Orchard Ferry')&&find('#callSummary .later').innerText.includes('Q2'),'call identity')
      verify(find('nav [aria-current=page]').textContent==='Overview','active view')
      verify(document.documentElement.scrollWidth<=document.documentElement.clientWidth,'overview width')
      function checkScales(){
        const tracks=[...document.querySelectorAll('#topics .trackBar')]
        verify(tracks.length>=6&&tracks.every(t=>t.clientWidth>0&&Math.abs(t.clientWidth-tracks[0].clientWidth)<=1),'one scale across all topic rows')
      }
      checkScales()
      const initialTopics=find('#topics').innerText
      verify(find('#topics button').getAttribute('aria-label').includes('Revenue · Earlier 1 · Later 1'),'initial topic counts')
      verify(find('#topics b').innerText==='Same number of lines'&&find('#topics button').getAttribute('aria-label').includes('Same number of lines')&&find('#topics h2').innerText.includes('Lines'),'counts have units and a plain-language comparison')
      await visit(find('nav a[href="#view-compare"]'))
      verify(comparing()&&!find('#metrics')&&find('#preview').hidden&&find('#download').disabled,'manual comparison starts empty')
      verify(!find('#files').getClientRects().length,'loaded calls start compact')
      find('#toggleFiles').click()
      verify(find('#files').getClientRects().length&&find('#toggleFiles').getAttribute('aria-expanded')==='true','call replacement available')
      find('#toggleFiles').click()
      async function visit(link){
        const changed=new Promise(resolve=>window.addEventListener('hashchange',resolve,{once:true}))
        link.click()
        await changed
        verify(document.documentElement.scrollWidth<=document.documentElement.clientWidth,'workspace width '+location.hash)
      }
      searchFiles('cash flow')
      verify(find('[type=search]').value==='cash flow'&&find('#phraseHint').textContent.includes('How did cash flow compare?'),'literal search question')
      let copied=''
      Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{copied=text}}})
      const picks=document.querySelectorAll('#reader input[type=radio]')
      if(innerWidth<500){
        find('#jumpResults').click()
        verify(document.activeElement===picks[0],'phone results focus')
      }
      const positionOf=element=>element.getBoundingClientRect().top
      const beforeFirst=positionOf(picks[1])
      picks[0].click()
      verify(Math.abs(positionOf(picks[1])-beforeFirst)<1,'later result stays still after earlier pick')
      verify(find('#viewQuote').getClientRects().length&&!find('#preview').open,'single quote is compact')
      find('#viewQuote').click()
      verify(find('#preview').open&&find('#preview').innerText.includes('negative $5 million'),'single quote opens on request')
      find('#viewQuote').click()
      verify(Math.abs(positionOf(picks[1])-beforeFirst)<1,'closing single quote restores results')
      verify(find('#download').disabled,'one selection')
      picks[1].click()
      verify(!find('#download').disabled,'manual pair')
      verify(!find('#preview').open&&!find('#nearby').getClientRects().length,'pair starts collapsed')
      const returnToResults=find('#preview .jumpResults')
      verify(!returnToResults.getClientRects().length,'no shortcut on closed evidence')
      find('#preview summary').click()
      if(innerWidth<=950){
        verify(returnToResults.getBoundingClientRect().height>=44&&positionOf(returnToResults)>=find('#preview>div').getBoundingClientRect().bottom-1,'shortcut below evidence')
        returnToResults.click()
        verify(document.activeElement===picks[0]&&picks[0].checked&&picks[1].checked,'return to results keeps both selections')
      }else verify(!returnToResults.getClientRects().length,'desktop results already beside evidence')
      const selectedStarts=[...document.querySelectorAll('#preview .passage')].map(el=>el.getBoundingClientRect().top)
      verify([...document.querySelectorAll('#preview .context')].every(el=>el.getBoundingClientRect().top>el.parentElement.querySelector('.passage').getBoundingClientRect().top),'selected text precedes surrounding lines')
      if(innerWidth>=1200)verify(Math.abs(selectedStarts[0]-selectedStarts[1])<2,'paired selections aligned')
      verify(find('#download').getBoundingClientRect().top<find('#preview').getBoundingClientRect().top,'export before long evidence')
      if(innerWidth>950){
        const region=find('#preview>div')
        region.focus()
        verify(document.activeElement===region,'keyboard can reach evidence')
        if(innerWidth>=1200){
          const [a,b]=region.children
          verify(b.getBoundingClientRect().left>=a.getBoundingClientRect().right,'desktop excerpts side by side')
        }else verify(region.scrollHeight>region.clientHeight,'stacked evidence scrolls by keyboard')
        for(const i of [0,1]){
          picks[i].click()
          const quote=region.children[i].querySelector('.passage').getBoundingClientRect()
          const box=region.getBoundingClientRect()
          verify(quote.top>=box.top-1&&quote.bottom<=box.bottom+1,'selected passage in view')
        }
      }
      find('#preview .later .source-line button').click()
      verify(main.dataset.view==='transcript'&&document.activeElement.name==='Later call'&&find('#reader mark').textContent.includes('negative $2 million'),'compare opens the cited later passage')
      await visit(find('#reviewPair'))
      verify(comparing()&&pair.size===2,'return to Compare keeps the pair')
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
      verify(find('#topics').innerText===initialTopics&&!find('#pages').innerText.includes('negative $5 million'),'selection does not change overview')
      verify(find('#topics button').querySelectorAll('.trackBar').length===2,'topic frequency bars')
      await visit(find('#topics button'))
      verify(find('nav .current').textContent==='Transcript' &&
        document.querySelectorAll('#reader section p').length===2,'research search')
      verify(document.activeElement===find('#pages h1')&&document.activeElement.getAttribute('aria-label').includes('revenue. Earlier call 1 match. Later call 1 match.'),'topic jump announces phrase and both counts')
      verify(find('#reader select').hidden,'unlabelled calls')
      verify(find('#pairHint').innerText.includes('Both lines selected'),'completed pair on return')
      verify(find('#pairHint').innerText.includes('2 outside these results'),'topic change warns about both pins')
      verify(!find('#research details').open,'research starts collapsed')
      find('#research summary').click()
      find('#questions button:last-child').click()
      verify(find('#pages h1').getAttribute('aria-label').includes('cash flow.'),'heading follows changed query')
      verify(find('#findPanel input').value==='cash flow' && document.querySelectorAll('#reader mark').length===2,'suggested question')
      await visit(find('nav a:nth-child(2)'))
      verify(find('#pages').innerText.includes('Free cash flow was negative $5 million.'),'analysis source')
      verify(find('#pages .citation').innerText.includes('Speaker unknown'),'source attribution')
      find('#pages .citation + p + button').click()
      verify(location.hash==='#view-transcript'&&document.activeElement.name==='Earlier call'&&
        find('#reader mark').textContent==='Free cash flow was negative $5 million.','open exact line in context')
      await visit(find('nav a:nth-child(2)'))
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
      {
        const original=deviceRequest
        const source={name:'Transit Q2 FY2025.txt',tags:['Transit','Q3 FY2025'],digest:'example'}
        const padded='Revenue'+' '.repeat(16000)+'rose.'
        showSources([source])
        const picker=find('#reuse select:last-child')
        picker.selectedIndex=1
        let release
        deviceRequest=()=>new Promise(resolve=>release=resolve)
        const pending=picker.onchange()
        verify(second.disabled,'saved source locks uploads during fetch')
        release({text:'Avery Smith — CFO\n'+padded})
        await Promise.resolve()
        verify(second.disabled,'saved source locks uploads through file read')
        await pending
        deviceRequest=original
        verify(!second.disabled&&find('#callSummary .later').textContent.includes('Q3 FY2025'),'saved period on first render')
        verify(reports.get(labels[1]).speakers[1]==='Avery Smith'&&reports.get(labels[1]).lines[1]===padded,'padded source and speaker')
        await setFile(second,new File([new Uint8Array([255])],'invalid.txt'))
        verify(second.files[0].name===source.name&&find('.drop:last-child small').textContent.includes('UTF-8')&&
          find('#callSummary .later').textContent.includes('Q3 FY2025'),'reject invalid UTF-8 before replacing evidence')
      }
      for(const input of document.querySelectorAll('#files input[type=file]')){
        const files=new DataTransfer()
        files.items.add(new File(['Margin\rRevenue <b>rose</b>\r\nRevenue B\nRevenue C'],'test.txt'))
        input.files=files.files
        await input.onchange()
      }
      await visit(find('nav a[href="#view-compare"]'))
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
        const file=new File([body],name)
        file.arrayBuffer=async()=>new TextEncoder().encode(body).buffer
        await setFile(field,file)
      }
      function searchFiles(value){
        find('[type=search]').value=value
        find('[type=search]').dispatchEvent(new Event('input'))
      }
      await loadCall(panels[0],'timing.txt',[
        'Sales grew 11%. Growth was slower than expected.',
        'We expect Q3 sales growth of 10%.',
        'Sales reached $3 million. We expect growth to slow.',
        'Did sales grow as we expect?',
        'We had low single-digit comp sales growth.'
      ].join('\n'))
      verify([...panels[0].querySelectorAll('p')].map(p=>p.querySelector('.timing')?.textContent).join('|')===
        'Reported|Forecast · Q3|Reported + forecast||Reported','wording cues distinguish forecasts, results and questions')
      await loadCall(panels[0],'unicode.txt','İstanbul [change].')
      searchFiles('[change]')
      verify(find('#reader mark').textContent==='[change]','literal Unicode highlight')
      await loadCall(panels[0],'earlier.txt','Demand grew. Demand grew again.\nRevenue was flat.')
      await loadCall(panels[1],'later.txt','Revenue grew.\nDemand fell.\nWe expect Q2 demand to recover.\nDemand remained uneven.')
      await visit(find('nav a'))
      verify(find('#topics button').getAttribute('aria-label').includes('Demand · Earlier 1 · Later 3')&&find('#topics b').textContent==='2 more lines','largest shift and one count per line')
      find('#outlook button').click()
      verify(main.dataset.view==='transcript'&&document.activeElement.name==='Later call'&&find('#reader mark').textContent==='We expect Q2 demand to recover.','outlook opens exact source')
      await visit(find('nav a[href="#view-compare"]'))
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
        verify(panel.querySelectorAll('p').length===10 && panel.textContent.includes('Rows 1–10 of 20000 · Lines 1–10'),'bounded results')
        panel.querySelector('footer button:last-child').click()
        verify(panel.querySelector('p small').textContent==='Line 11','paging')
      }
      {
        const results=panels[0].querySelector('div')
        const updates=new MutationObserver(()=>{})
        updates.observe(results,{childList:true})
        query.focus()
        for(const word of ['season','seasonal','seasonal demand']){
          query.value=word
          query.dispatchEvent(new InputEvent('input'))
        }
        query.blur()
        verify(updates.takeRecords().length===1&&panels.every(panel=>panel.querySelector('mark')?.textContent==='seasonal demand'),
          'rapid typing renders the final search once in both calls before leaving Find')
        updates.disconnect()
      }
      for(let i=0;i<10;i++)panels[0].querySelector('footer button:last-child').click()
      verify(panels[0].querySelector('[aria-current] small').textContent==='Line 11'&&
        panels[1].querySelector('[aria-current] small').textContent==='Line 1','independent passage cursors cross pages')
      panels[0].querySelector('footer button').click()
      verify(panels[0].querySelector('[aria-current] small').textContent==='Line 10','previous match across pages')
      panels[0].querySelector('[aria-current] input').click()
      panels[0].querySelector('footer button:last-child').click()
      const cursor=panels[0].querySelector('small[role=status]').textContent
      verify(cursor.includes('Match 11 of 19998 · Line 11')&&cursor.includes('Selected · Line 10'),'current match and selection are independent')
      searchFiles('operating margin')
      find('#carryover button:not([hidden])').click()
      verify(document.documentElement.scrollWidth<=document.documentElement.clientWidth,'file comparison overflow')
      const beforeLater=positionOf(panels[0])
      for(const panel of [...panels].reverse()){
        verify(!panel.querySelector('details'),'lean transcript')
        panel.querySelector('[type=radio]').click()
        if(panel===panels[1])verify(Math.abs(positionOf(panels[0])-beforeLater)<1,'earlier result stays still after later pick')
      }
      find('#preview summary').click()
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
      verify(find('#findPanel input').value==='' && jumps[0].hidden && !jumps[1].hidden &&
        document.activeElement===panels[0].querySelector('input:checked'),'jump clears excluding filter and focuses selection')
      jumps[1].click()
      verify(jumps.every(button=>button.hidden) && panels.every(panel=>
        panel.querySelector('input:checked')?.parentElement.textContent.startsWith('Line 20000 · CFO')&&
        panel.querySelector('input:checked').parentElement.querySelector('.timing')?.textContent==='Reported'),'both selections retained with reported labels')
      await visit(find('nav a[href="#view-compare"]'))
      const NativeBlob=Blob
      window.Blob=class extends NativeBlob{
        constructor(parts,options){super(parts,options);exported=parts.join('').replace(/^\uFEFF/,'')}
      }
      let filename
      HTMLAnchorElement.prototype.click=function(){filename=this.download}
      find('#download').click()
      verify(find('#exportOptions').matches(':popover-open')&&!filename,'choose format before downloading')
      find('#exportCsv').click()
      verify(filename==='earningstrace-comparison.csv'&&exported.split('\r\n').join('|')===
        '"Call","File","Line","Excerpt"|"Earlier call","Q1.txt","20000","Operating margin was 17%."|"Later call","Q2.txt","20000","Operating margin was 18%."','spreadsheet export')
      verify(!find('#exportOptions').matches(':popover-open'),'export closes after selection')
      find('#download').click()
      find('#exportMd').click()
      verify(find('#copyStatus').innerText.includes('Markdown export requested'),'accessible download feedback')
      verify(filename==='earningstrace-comparison.md'&&exported.startsWith('# Earnings call comparison\n')&&
        exported.includes('## Earlier call\n\n> Operating margin was 17%.')&&exported.includes('Q1.txt · Line 20000')&&
        exported.includes('## Later call\n\n> Operating margin was 18%.')&&exported.includes('Q2.txt · Line 20000')&&
        !exported.includes('full year'),'Markdown quotes and citations only')
      find('#ai summary').click()
      find('#downloadTsv').click()
      verify(filename==='earningstrace-comparison.tsv','terminal download filename')
      verify(exported.split('\r\n').slice(1).join('|')===
        'Earlier call\tQ1.txt\t20000\tOperating margin was 17%.|Later call\tQ2.txt\t20000\tOperating margin was 18%.','export evidence')
      find('#preview .adjustQuote').click()
      const range=find('#rangeText')
      verify(range.readOnly&&range.value==='Operating margin was 17%.','select original text only')
      find('#extendUp').click()
      find('#applyRange').click()
      verify(find('#preview .passage').textContent==='CFO: full year\nOperating margin was 17%.','extend to prior line')
      panels[0].querySelector('input:checked').click()
      verify(find('#preview .passage').textContent==='CFO: full year\nOperating margin was 17%.','reselect keeps the full passage')
      find('#download').click()
      const shortcuts=find('#exportRanges').querySelectorAll('button')
      verify(shortcuts.length===2&&shortcuts[0].innerText.includes('Lines 19999–20000')&&shortcuts[1].innerText.includes('Line 20000'),'both export ranges visible')
      shortcuts[1].click()
      verify(document.activeElement===find('#exportQuotes>div:last-child small'),'jump to later citation')
      shortcuts[0].click()
      verify(document.activeElement===find('#exportQuotes small'),'jump back to earlier citation')
      verify(find('#exportQuotes p').textContent==='CFO: full year\nOperating margin was 17%.','export preview includes extension')
      find('#exportMd').click()
      verify(exported.includes('> CFO: full year\n> Operating margin was 17%.')&&exported.includes('Lines 19999–20000'),'range in Markdown')
      find('#preview .adjustQuote').click()
      range.setSelectionRange(range.value.indexOf('margin'),range.value.length)
      find('#applyRange').click()
      panels[0].querySelector('input:checked').click()
      find('#download').click()
      verify(find('#exportQuotes p').textContent==='margin was 17%.','trim within one line')
      find('#exportCsv').click()
      verify(exported.includes('"20000","margin was 17%."')&&exported.includes('Operating margin was 18%.'),'trim keeps other excerpt intact')
      panels[0].querySelector('input:not(:checked)').click()
      verify(find('#preview .passage').textContent.includes('Coastal Rail'),'different line replaces the excerpt')
      await loadCall(panels[0],'empty.txt','')
      verify(!find('#download').disabled && panels[0].querySelector('p') &&
        find('#files [role=status]').textContent.includes('Previous file kept'),'keep evidence on failed replacement')
      const demoSource='https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q1'
      await loadCall(panels[1],'demo.md','Microsoft FY2025 Q1\nSource: '+demoSource+'\nCFO: Sales grew.')
      searchFiles('Sales grew')
      panels[1].querySelector('input[type=radio]').click()
      await find('#copyQuotes').onclick()
      const single=find('#quoteText').value
      verify(single.includes('Later call · Call period Q1 FY2025 · demo.md · Line 3')&&
        single.includes('Speaker (inferred) · CFO')&&single.endsWith(demoSource)&&!single.includes('Earlier call'),'single source citation')
      await loadCall(panels[1],'unknown.txt','Microsoft FY2025 Q2\nSource: '+demoSource+'\nCFO: Sales grew.')
      searchFiles('Sales grew')
      panels[1].querySelector('input[type=radio]').click()
      await find('#copyQuotes').onclick()
      const unknown=find('#quoteText').value
      verify(unknown.includes('unknown.txt · Line 3')&&!unknown.includes('Call period')&&!unknown.includes('microsoft.com'),'mismatched demo header has no source or inferred period')
      const ticker='ZX'+innerWidth.toString(36).toUpperCase()
      const year=2026+innerWidth%11
      for(const [issuer,markdown] of [['Westmere Transit','Westmere Transit'],['Kestrel & Pine','Kestrel \\& Pine'],[ticker,ticker]]){
        for(const [i,amount] of [17,18].entries()){
          const period='Q'+(i+1)+' FY'+year
          const filename=issuer+' '+period+'.txt'
          verify(suggestLabels(filename).join('|')===issuer+'|'+period,'issuer and fiscal period from filename')
          await loadCall(panels[i],filename,issuer+'\nOperating margin was '+amount+'%.')
        }
        searchFiles('Operating margin')
        for(const panel of panels.slice(0,2))panel.querySelector('input[type=radio]').click()
        find('#download').click()
        find('#exportMd').click()
        verify(exported.includes('> Operating margin was 17%.')&&exported.includes('> Operating margin was 18%.')&&
          exported.includes(markdown+' Q1 FY'+year+'.txt')&&exported.includes(markdown+' Q2 FY'+year+'.txt')&&
          exported.match(/Line 2\b/g)?.length===2&&!exported.includes('microsoft.com'),'independent transcript citations for '+issuer)
      }
      await loadCall(panels[0],'Harbor Rail Q1 FY2025.txt','Operator\nNext question.\nAda Chen – North Research – Analyst\nWhat changed?')
      await loadCall(panels[1],'Harbor Rail Q2 FY2025.txt','Operator\nBo Singh — Equity Partners — Analyst\nWhat changed?')
      searchFiles('What changed?')
      for(const panel of panels.slice(0,2))panel.querySelector('input[type=radio]').click()
      find('#download').click()
      find('#exportMd').click()
      verify(exported.includes('Ada Chen')&&exported.includes('Bo Singh')&&!exported.includes('Operator')&&
        exported.includes('Q1 FY2025')&&exported.includes('Q2 FY2025')&&exported.includes('Line 4')&&
        exported.includes('Line 3')&&exported.includes('What changed?'),'analyst questions retain attribution and source')
    }
    console.log('Reader test PASS'+(parent===window?'':' '+innerWidth))
  }catch(e){
    console.log('Reader test FAIL '+e+' '+e.stack)
  }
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
    reader=temp/'web'/'import.html'
    reader.write_text(reader.read_text(encoding='utf8')+'<script>'+script+'</script>',encoding='utf8')
    for width in (1280,1024,768,390,320):
        path=reader
        if width<500:
            path=temp/'web'/'viewport.html'
            path.write_text(f'<iframe width="{width}" height="780" src="import.html#overview"></iframe>')
        with subprocess.Popen([chrome,'--headless','--disable-gpu','--no-first-run','--disable-background-networking',
                '--user-data-dir='+str(temp/str(width)),f'--window-size={width},900','--enable-logging=stderr',
                path.as_uri()+'#overview'],stderr=subprocess.PIPE) as browser:
            timeout=threading.Timer(60,browser.kill)
            timeout.start()
            try:
                result=next((line for line in browser.stderr if b'Reader test ' in line),b'No browser result')
                expected=f'PASS {width}' if width<500 else 'PASS'
                assert f'Reader test {expected}"'.encode() in result,result
            finally:
                timeout.cancel()
                browser.terminate()
        print('import',width,'passed')
