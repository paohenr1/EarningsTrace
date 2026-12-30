// A section heading can govern several sentences or paragraphs. Mixed lines are unsafe.
function companyScope(lines){
  const excluded=new Set(),totals=new Set()
  const period='(?:(?:full|fiscal)[- ]year|(?:last|prior|next) (?:quarter|year))'
  const total='(?:worldwide|consolidated|total company) revenue was '
  const otherPeriod=new RegExp('\\b'+period+',? '+total+'|\\b'+total+'\\$[\\d,.]+ (?:million|billion) (?:for (?:the )?)?'+period+'\\b','i')
  let segment=false
  lines.forEach((line,index)=>{
    let mixed=false
    for(const sentence of line.replaceAll('**','').trim().split(/(?<=[.!?])\s+/)){
      if(/^(?:(?:now,? )?(?:back|turning|let['’]s turn) to )?(?:worldwide|consolidated|company[- ]wide|total company|company)\s+(?:results|financials|revenues?|operating|gross|net income|free cash flow)\b/i.test(sentence))segment=false
      else if(/^This quarter, revenue was \$/i.test(sentence)&&/\bearnings per share was \$/i.test(sentence))segment=false
      if(/\b(?:segments?|divisions?|business units?)\b/i.test(sentence)){
        if(sentence.includes('$')||!/\bsegments? (?:grew|rose|declined|increased|decreased) (?:by )?\d+(?:\.\d+)?%/i.test(sentence))segment=true
        if(sentence.includes('$'))mixed=true
      }
      if(/^(?:this quarter, )?(?!company |total company |consolidated |worldwide )[\w -]+ revenue was \$/i.test(sentence))mixed=true
      if(segment&&/[$%]/.test(sentence))mixed=true
    }
    if(segment||mixed)excluded.add(index)
    if(otherPeriod.test(line)){
      excluded.add(index)
      return
    }
    for(const match of line.matchAll(/(?:\b(?:worldwide|consolidated|total company) revenue was |\bwe(?:'re|’re| are) reporting )\$([\d,.]+) (million|billion)\b/gi)){
      if(/reporting/i.test(match[0])&&!/^ in revenue\b/i.test(line.slice(match.index+match[0].length)))continue
      totals.add(Number(match[1].replaceAll(',',''))*(match[2].toLowerCase()==='billion'?1000:1))
    }
  })
  return {excluded,conflictingRevenue:totals.size>1}
}

// Match reported amounts before trailing comparisons, never the prior-year figure.
function reportedClause(sentence){
  const quarter=/^(?:q[1-4]|(?:first|second|third|fourth) quarter) (?:gaap )?/i
  const actual=sentence.replace(quarter,'').replace(/ in (?:USD|US dollars)[.]?$/i,'')
  const company=actual.match(/^(?:worldwide|consolidated|total company) revenue was (\$[\d,.]+ (?:million|billion))(?:[.]?|, (?:an? [\d.]+% (?:increase|decrease)|(?:up|down) [\d.]+%) year-over-year(?:, excluding .*)?[.]?)$/i)
  if(company)return 'Revenue was '+company[1]
  const revenue=actual.match(/^(?:total revenue was |our revenue of |we delivered (?:a )?record revenue of )(\$[\d,.]+ (?:million|billion))(?=, (?:up|down|exceeding) | was (?:up|down) |[.]?$)/i)
  if(revenue)return 'Revenue was '+revenue[1]
  const margin=actual.match(/^(?:company )?gross margin was (?:at )?(\d+(?:\.\d+)?%)(?=, (?:above|below|up|down) |[.]?$)/i)
  if(margin)return 'Gross margin was '+margin[1]
  const income=actual.match(/^operating income was (\$[\d,.]+ (?:million|billion)), representing (?:an? )?\d+(?:\.\d+)?% (?:operating margin|decline|increase)\b/i)
  if(income)return 'Operating income was '+income[1]
  return actual
}

// Keep original line indices even when a speaker turn contains multiple sentences.
function reportedMetrics(lines,scope=companyScope(lines)){
  const found=new Map()
  const statement=/^(?:our )?(revenue|net income|operating income|free cash flow|gross margin|operating margin)(?:\s+(?:was|were|totaled|reached|came in at)|:)?\s+((negative |[-−])?(\$?)(\d+(?:,\d{3})*(?:\.\d{1,4})?)\s*(%|million|billion|m|b))[.!]?$/i
  function record(clause,i){
    const match=statement.exec(clause)
    if(!match)return
    const [,name,literal,negative,currency,digits,suffix]=match
    const key=name.toLowerCase(),percent=suffix==='%'
    if(percent!==key.endsWith('margin')||percent===Boolean(currency))return
    const value=Number(digits.replaceAll(',',''))*(negative?-1:1)
    if(!Number.isSafeInteger(Math.trunc(value))||percent&&value>100)return
    const unit=percent?'%':/^b/i.test(suffix)?'$B':'$M'
    found.set(key,found.has(key)?null:{value,unit,index:i,literal})
  }
  lines.forEach((line,i)=>{
    for(const sentence of line.trim().split(/(?<=[.!?])\s+/)){
      if(scope.excluded.has(i)&&!/^(?:worldwide|consolidated|total company) revenue was /i.test(sentence))continue
      const actual=reportedClause(sentence)
        .replace(/\bminus (?=\$|\d)/i,'negative ')
        .replace(/, (?:up|down) [\d.]+% year[- ]over[- ]year[.]?$/i,'')
        .replace(/^(operating income|revenue|net income) (?:grew|increased|decreased) \d+(?:\.\d+)?% to /i,'$1 was ')
        .replace(/^we had negative free cash flow of (\$[\d.]+ billion) in the (?:first|second|third|fourth) quarter(?:, .*)?[.]?$/i,'Free cash flow was negative $1')
      const clauses=/^operating income was \$/i.test(actual)?
        actual.split(/, and (?=operating margin was )/i):[actual]
      for(const clause of clauses)record(clause,i)
    }
  })
  if(scope.conflictingRevenue)found.delete('revenue')
  return found
}

const metricNumber=new Intl.NumberFormat('en-US',{maximumFractionDigits:4})
function formatMetric({value,unit}){
  return unit==='%'?metricNumber.format(value)+'%':
    (value<0?'−':'')+'$'+metricNumber.format(Math.abs(value))+unit[1]
}

function metricChanges(earlier,later){
  const changes=[]
  for(const [key,a] of earlier){
    const b=later.get(key)
    if(!a||!b)continue
    const unit=a.unit===b.unit?a.unit:'$M'
    const scaled=m=>m.value*(m.unit===unit?1:1000)
    const delta=Math.round((scaled(b)-scaled(a))*10000)/10000
    const amount=unit==='%'?metricNumber.format(delta)+' pp':formatMetric({value:delta,unit})
    const label=key[0].toUpperCase()+key.slice(1)
    const difference=(delta>0?'+':'')+amount
    const cells=[label,formatMetric(a),formatMetric(b),difference]
    changes.push({indices:[a.index,b.index],values:[scaled(a),scaled(b)],cells,text:label+' · '+cells[1]+' → '+cells[2]+' ('+difference+')'})
  }
  return changes
}
