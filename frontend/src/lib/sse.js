export function stream(url, {onToken, onDone, onError}){
  const es = new EventSource(url)
  es.onmessage = (ev)=> onToken && onToken(ev.data)
  es.onerror = (e)=>{ es.close(); onError && onError(e) }
  es.addEventListener('end', ()=>{ es.close(); onDone && onDone() })
  return es
}