function companyScope(lines){
  const excluded=new Set(),totals=new Set(),isolated=new Map()
  const period='(?:(?:full|fiscal)[- ]year|(?:last|prior|next) (?:quarter|year))'
  const total='(?:worldwide|consolidated|total company) revenue was '
  const companyTotal=new RegExp('^'+total+'(\\$[\\d,.]+ (?:million|billion))'+
    '(?: this quarter|, (?:an? )?\\d+(?:\\.\\d+)?% (?:increase|decrease|growth|decline)'+
    '(?: year[- ]over[- ]year)?(?:, excluding [^$]+)?)?\\.?$','i')
  const otherPeriod=new RegExp('\\b'+period+',? '+total+'|\\b'+total+'\\$[\\d,.]+ (?:million|billion) (?:for (?:the )?)?'+period+'\\b','i')
  let segment=false
  lines.forEach((line,index)=>{
    let mixed=false,companyAmount
    for(const sentence of line.replaceAll('**','').trim().split(/(?<=[.!?])\s+/)){
      if(/^(?:(?:now,? )?(?:back|turning|let['’]s turn) to )?(?:worldwide|consolidated|company[- ]wide|total company|company)\s+(?:results|financials|revenues?|operating|gross|net income|free cash flow)\b/i.test(sentence))segment=false
      else if(/^This quarter, revenue was \$/i.test(sentence)&&/\bearnings per share was \$/i.test(sentence))segment=false
      if(/\b(?:segments?|divisions?|business units?)\b/i.test(sentence)){
        if(sentence.includes('$')||!/\bsegments? (?:grew|rose|declined|increased|decreased) (?:by )?\d+(?:\.\d+)?%/i.test(sentence))segment=true
        if(sentence.includes('$'))mixed=true
      }else{
        const match=companyTotal.exec(sentence)
        if(match)companyAmount=match[1]
      }
      if(/^(?:this quarter, )?(?!company |total company |consolidated |worldwide )[\w -]+ revenue was \$/i.test(sentence))mixed=true
      if(segment&&/[$%]/.test(sentence))mixed=true
    }
    if(segment||mixed)excluded.add(index)
    if(otherPeriod.test(line)){
      excluded.add(index)
      return
    }
    if(excluded.has(index)&&companyAmount&&line.indexOf(companyAmount)===line.lastIndexOf(companyAmount)){
      isolated.set(index,companyAmount)
    }
    for(const match of line.matchAll(/(?:\b(?:worldwide|consolidated|total company) revenue was |\bwe(?:'re|’re| are) reporting )\$([\d,.]+) (million|billion)\b/gi)){
      if(/reporting/i.test(match[0])&&!/^ in revenue\b/i.test(line.slice(match.index+match[0].length)))continue
      totals.add(Number(match[1].replaceAll(',',''))*(match[2].toLowerCase()==='billion'?1000:1))
    }
  })
  return {excluded,allows(index,metric,literal){
    if(metric==='revenue'&&totals.size>1)return false
    return !excluded.has(index)||metric==='revenue'&&isolated.get(index)===literal
  }}
}

const metricNumber=new Intl.NumberFormat('en-US',{maximumFractionDigits:4})
function formatMetric({value,unit}){
  return unit==='%'?metricNumber.format(value)+'%':
    (value<0?'−':'')+'$'+metricNumber.format(Math.abs(value))+unit[1]
}

function metricChange(key,[a,b]){
  const unit=a.unit===b.unit?a.unit:'$M'
  const scaled=m=>m.value*(m.unit===unit?1:1000)
  const values=[scaled(a),scaled(b)]
  const delta=Math.round((values[1]-values[0])*10000)/10000
  const amount=unit==='%'?metricNumber.format(delta)+' pp':formatMetric({value:delta,unit})
  const label=key[0].toUpperCase()+key.slice(1)
  const difference=(delta>0?'+':'')+amount
  const cells=[label,formatMetric(a),formatMetric(b),difference]
  return {indices:[a.index,b.index],values,cells,text:label+' · '+cells[1]+' → '+cells[2]+' ('+difference+')'}
}
