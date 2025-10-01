import React, { useEffect, useRef, useState } from 'react'
import { stream } from '../lib/sse'
function useMessages(sessionId){
  const [msgs,setMsgs]=useState([])
  async function load(){ const r=await fetch(`/api/sessions/${sessionId}/messages`); const j=await r.json(); setMsgs(j.messages) }
  useEffect(()=>{ if(sessionId){ load() } },[sessionId])
  return [msgs, load]
}
export default function Chat({sessionId}){
  const [text,setText]=useState('Show benefits for member M1000')
  const [msgs, reload] = useMessages(sessionId)
  const [streaming,setStreaming]=useState('')
  const lastRef = useRef('')
  function send(custom){
    const payload = custom ?? text
    if(!payload.trim()) return
    lastRef.current = payload
    const url=`/api/chat/sse?session_id=${encodeURIComponent(sessionId)}&message=${encodeURIComponent(payload)}`
    setText(''); setStreaming('')
    stream(url,{ onToken:(tok)=> setStreaming(s=>s+tok), onDone:()=>{ setStreaming(''); reload() }, onError:()=>{ setStreaming(''); reload() } })
  }
  return (<div style={{display:'grid',gridTemplateRows:'auto 1fr auto',height:'100%',fontFamily:'Inter, system-ui'}}>
    <div style={{padding:'12px 16px',borderBottom:'1px solid #eee',display:'flex',gap:8,alignItems:'center'}}>
      <div style={{marginLeft:'auto', display:'flex', gap:8}}>
        <button onClick={()=>send('Show benefits for member M1000')}>Benefits</button>
        <button onClick={()=>send('Summarize recent claims for member M1000')}>Claims</button>
        <button onClick={()=>send('Any recent clinical notes for member M1000?')}>Clinical Notes</button>
        <button onClick={()=> lastRef.current && send(lastRef.current)}>Retry</button>
      </div>
    </div>
    <div style={{padding:16,overflow:'auto'}}>
      {msgs.map((m,i)=>(<div key={i} style={{marginBottom:12}}>
        <div style={{fontSize:12,color:'#666'}}>{m.role}</div>
        <div style={{whiteSpace:'pre-wrap',background:m.role==='assistant'?'#f7f7ff':'#f7f7f7',padding:12,borderRadius:8}}>{m.content}</div>
      </div>))}
      {streaming && (<div style={{marginBottom:12}}>
        <div style={{fontSize:12,color:'#666'}}>assistant</div>
        <div style={{whiteSpace:'pre-wrap',background:'#eef',padding:12,borderRadius:8}}>{streaming}</div>
      </div>)}
    </div>
    <div style={{display:'flex',gap:8,padding:16,borderTop:'1px solid #eee'}}>
      <input style={{flex:1}} value={text} onChange={e=>setText(e.target.value)} placeholder="Type a message..."/>
      <button onClick={()=>send()}>Send</button>
    </div>
  </div>)
}
