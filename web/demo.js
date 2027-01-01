const demoSources=[1,2,3,4].map(quarter=>({
  quarter,
  title:'Microsoft FY2025 Q'+quarter,
  period:'Q'+quarter+' FY2025',
  publisher:'Microsoft Investor Relations',
  url:'https://www.microsoft.com/en-us/investor/events/fy-2025/earnings-fy-2025-q'+quarter
}))

function demoSourceFor(lines){
  return demoSources.find(item=>lines[0]===item.title&&lines[1]==='Source: '+item.url)
}

function setupDemo(){
  const demoFirst=document.querySelector('#demoFirst'),demoLast=document.querySelector('#demoLast')
  for(const {quarter,url} of demoSources){
    const link=document.createElement('a')
    link.textContent='Q'+quarter
    link.href=url
    link.target='_blank'
    link.rel='noreferrer'
    document.querySelector('#demoSources').append(link,' ')
  }
  if(connected){
    document.querySelector('#demoRequirement').hidden=true
    document.querySelector('#demoPicker').hidden=false
    document.querySelector('#demoHelp').textContent=document.documentElement.dataset.archive?'Loads two calls from your local archive. No AI request.':'Loads two calls from Microsoft Investor Relations. No AI request.'
  }
  demoFirst.onchange=()=>{
    if(demoLast.selectedIndex<demoFirst.selectedIndex)demoLast.selectedIndex=demoFirst.selectedIndex
  }
  demoLast.onchange=()=>{
    if(demoFirst.selectedIndex>demoLast.selectedIndex)demoFirst.selectedIndex=demoLast.selectedIndex
  }
  document.querySelector('#loadDemo').onclick=async()=>{
    if(busy||uploads.some(input=>input.files.length))return
    const quarters=[demoFirst.selectedIndex+1,demoLast.selectedIndex+2]
    setBusy(true)
    restoring=true
    saveStatus.textContent='Loading Microsoft calls…'
    try{
      const response=await fetch('/demo',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({quarters})})
      if(!response.ok)throw Error()
      const {texts}=await response.json()
      mode.value='local'
      settingsChanged()
      const origin=document.documentElement.dataset.archive?'Archive':'Microsoft IR'
      await Promise.all(uploads.map((input,i)=>setFile(input,new File([texts[i]],'Microsoft Q'+quarters[i]+' FY2025 ['+origin+'].md'))))
      if(reports.size!==2)throw Error()
      saveStatus.textContent=''
      focusView()
    }catch{
      uploads.forEach(input=>setFile(input,null))
      saveStatus.textContent='Unable to load the Microsoft calls. Try again or import your own files.'
    }finally{
      restoring=false
      setBusy(false)
    }
  }
}
