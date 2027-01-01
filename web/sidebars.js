const preferences=new Map()
function preference(key){
  if(!preferences.has(key)){
    try{preferences.set(key,localStorage.getItem('callnote.'+key))}catch{return null}
  }
  return preferences.get(key)
}
function savePreference(key,value){
  preferences.set(key,value)
  try{
    if(value===null)localStorage.removeItem('callnote.'+key)
    else localStorage.setItem('callnote.'+key,value)
  }catch{}
}

function sidebar(panel, key, label, side, min, limit){
  const container=panel.parentElement
  const prop='--'+side
  const direction=side==='left'?1:-1
  const setting='width.'+key
  const saved=Number(preference(setting))
  let width=Number.isFinite(saved)&&saved>=min?saved:null
  const grip=document.createElement('div')
  grip.className='grip '+side
  grip.tabIndex=0
  grip.title='Drag or use arrow keys to resize. Double-click to reset.'
  grip.setAttribute('role','separator')
  grip.setAttribute('aria-orientation','vertical')
  grip.setAttribute('aria-label',label+' width')
  grip.setAttribute('aria-valuemin',min)
  panel.id ||= key
  grip.setAttribute('aria-controls',panel.id)
  container.append(grip)

  function update(){
    const max=Math.max(min,Math.floor(limit(innerWidth)))
    if(width!==null)container.style.setProperty(prop,Math.min(max,width)+'px')
    else container.style.removeProperty(prop)
    grip.setAttribute('aria-valuemax',max)
    grip.setAttribute('aria-valuenow',panel.offsetWidth)
    grip.setAttribute('aria-valuetext',panel.offsetWidth+' pixels')
  }
  function resize(next){
    width=Math.max(min,Math.min(next,Math.floor(limit(innerWidth))))
    update()
  }
  grip.onpointerdown=e=>{
    if(e.button!==0||!e.isPrimary)return
    const start=panel.offsetWidth
    grip.setPointerCapture(e.pointerId)
    grip.onpointermove=move=>{
      if(move.pointerId===e.pointerId)resize(start+direction*(move.clientX-e.clientX))
    }
  }
  grip.onlostpointercapture=()=>{grip.onpointermove=null;savePreference(setting,width)}
  grip.ondblclick=()=>{width=null;savePreference(setting,null);update()}
  grip.onkeydown=e=>{
    if(!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return
    e.preventDefault()
    e.stopPropagation()
    if(e.key==='Home')return grip.ondblclick()
    else if(e.key==='End')resize(innerWidth)
    else resize(panel.offsetWidth+direction*(e.key==='ArrowLeft'?-20:20))
    savePreference(setting,width)
  }
  grip.updateWidth=update
  update()
  return grip
}
window.addEventListener('resize',()=>{
  for(const grip of document.querySelectorAll('.grip'))grip.updateWidth()
})

const paths={
  sun:'M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0',
  moon:'M21 14A9 9 0 0 1 10 3a9 9 0 1 0 11 11Z'
}
const icon=name=>'<svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="'+paths[name]+'"/></svg>'
const theme=document.querySelector('#theme')
document.body.classList.toggle('light',preference('light')==='true')
theme.innerHTML=icon(document.body.classList.contains('light')?'moon':'sun')
theme.onclick=()=>{
  const light=document.body.classList.toggle('light')
  savePreference('light',String(light))
  theme.innerHTML=icon(light?'moon':'sun')
}
