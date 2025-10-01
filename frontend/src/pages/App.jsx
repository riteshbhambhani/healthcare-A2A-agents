import React, { useState } from 'react'
import Login from './Login.jsx'
import Chat from '../components/Chat.jsx'
import Metrics from '../components/Metrics.jsx'

export default function App(){
  const [token,setToken]=useState(null)
  const [sid,setSid]=useState(null)
  const [tab,setTab]=useState('chat')

  async function afterLogin(tok){
    setToken(tok)
    const s = await fetch('/api/sessions',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title:'New Chat'})})
    const {session_id} = await s.json()
    setSid(session_id)
  }

  if(!token) return <Login onLogin={afterLogin} />

  return (<div style={{display:'grid',gridTemplateRows:'auto 1fr',height:'100vh',fontFamily:'Inter, system-ui'}}>
    <div style={{display:'flex',alignItems:'center',gap:12,padding:'10px 16px',borderBottom:'1px solid #eee'}}>
      <b>Healthcare Assistant</b>
      <div style={{marginLeft:'auto',display:'flex',gap:8}}>
        <button onClick={()=>setTab('chat')} style={{background:tab==='chat'?'#eef':'#f7f7f7'}}>Chat</button>
        <button onClick={()=>setTab('metrics')} style={{background:tab==='metrics'?'#eef':'#f7f7f7'}}>Metrics</button>
      </div>
    </div>
    <div style={{minHeight:0}}>
      {tab==='chat' && <Chat sessionId={sid}/>}
      {tab==='metrics' && <Metrics />}
    </div>
  </div>)
}
