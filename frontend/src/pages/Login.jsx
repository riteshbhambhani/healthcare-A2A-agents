import React from 'react'
export default function Login({onLogin}){
  async function doLogin(e){ e.preventDefault()
    const r = await fetch('/api/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:e.target.u.value,password:e.target.p.value})})
    if(!r.ok){ alert('Login failed'); return }
    const {token} = await r.json()
    onLogin(token)
  }
  return (<div style={{display:'grid',placeItems:'center',minHeight:'100vh'}}>
    <form onSubmit={doLogin} style={{display:'grid',gap:8,padding:24,border:'1px solid #ddd',borderRadius:8,fontFamily:'system-ui'}}>
      <h2>Healthcare Assistant</h2>
      <input name="u" defaultValue="admin" placeholder="username"/>
      <input name="p" defaultValue="admin" type="password" placeholder="password"/>
      <button type="submit">Login</button>
    </form></div>)
}
