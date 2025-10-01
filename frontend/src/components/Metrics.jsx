import React, { useEffect, useState } from 'react'

function Stat({label, value}){
  return (<div style={{padding:12,border:'1px solid #eee',borderRadius:8,background:'#fafafa'}}>
    <div style={{fontSize:12,color:'#555'}}>{label}</div>
    <div style={{fontSize:20,fontWeight:700}}>{value}</div>
  </div>)
}
function Table({rows}){
  return (<table style={{width:'100%',borderCollapse:'collapse'}}>
    <thead><tr><th style={{textAlign:'left',borderBottom:'1px solid #eee'}}>Timer</th><th style={{textAlign:'right',borderBottom:'1px solid #eee'}}>Count</th><th style={{textAlign:'right',borderBottom:'1px solid #eee'}}>Avg (ms)</th></tr></thead>
    <tbody>
      {Object.entries(rows||{}).map(([k,v])=> (<tr key={k}>
        <td style={{padding:'6px 0'}}>{k}</td>
        <td style={{padding:'6px 0',textAlign:'right'}}>{v.count}</td>
        <td style={{padding:'6px 0',textAlign:'right'}}>{v.avg_ms.toFixed(1)}</td>
      </tr>))}
    </tbody>
  </table>)
}

export default function Metrics(){
  const [data,setData]=useState({counters:{},timers:{}})
  async function load(){ const r=await fetch('/api/metrics'); const j=await r.json(); setData(j) }
  useEffect(()=>{ load(); const id=setInterval(load, 2000); return ()=>clearInterval(id) },[])

  const c = data.counters || {}
  const tokensIn = c['tokens_input_total'] || 0
  const tokensOut = c['tokens_output_total'] || 0
  const httpTotal = c['http_requests_total'] || 0

  const toolHits = Object.keys(c).filter(k=>k.startsWith('tool_cache_hit_')).reduce((a,k)=>a+(c[k]||0),0)
  const toolCalls = Object.keys(c).filter(k=>k.startsWith('tool_call_')).reduce((a,k)=>a+(c[k]||0),0)

  return (<div style={{display:'grid',gap:16,padding:16}}>
    <div style={{display:'grid',gridTemplateColumns:'repeat(4, minmax(0,1fr))',gap:12}}>
      <Stat label="HTTP requests" value={httpTotal}/>
      <Stat label="Tool calls" value={toolCalls}/>
      <Stat label="Cache hits" value={toolHits}/>
      <Stat label="Tokens (in → out)" value={`${tokensIn} → ${tokensOut}`}/>
    </div>
    <div>
      <h3 style={{margin:'12px 0'}}>Timers</h3>
      <Table rows={data.timers}/>
    </div>
  </div>)
}
