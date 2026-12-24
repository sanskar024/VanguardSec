import {useState,useEffect} from "react"
import {createRoot} from "react-dom/client"
import {ShieldCheck,Activity,ArrowUpRight,ScanLine,Check,X,Undo2,ChevronRight} from "lucide-react"
import "./desk.css"
type Log={id:string,principal:string,action:string,at:number,resource:string,techniques:string[],severity:string}
type Chain={id:string,timeline:Log[],hold:boolean,services:string[]}
type Plan={incident:string,id:string,playbook:string,before:object,after:object,status:string,tier:number,history:{actor:string,status:string,at:number}[]}
type Feed={chains:Chain[],plans:Plan[],actor:string}
const scope=new URLSearchParams(location.search).get("tenant")||"demo"
const label=(s:string)=>s.replaceAll("_"," ")
function Desk(){
 const [feed,set]=useState<Feed>(),[id,pick]=useState(""),[drawer,show]=useState(""),[error,warn]=useState(""),[busy,wait]=useState(false)
 async function refresh(){
 try{const res=await fetch("/v1/console/"+encodeURIComponent(scope))
 if(!res.ok) throw Error("Feed unavailable for this tenant")
 set(await res.json())}catch(e){warn(String(e))}}
 useEffect(()=>{refresh();const timer=setInterval(refresh,5000);return ()=>clearInterval(timer)},[])
 const chain=feed?.chains.find(c=>c.id===id)||feed?.chains[0]
 const p=feed?.plans.find(p=>p.incident===chain?.id)
 const evidence=chain?.timeline.find(e=>e.id===drawer)
 async function review(action:string){
 wait(true);warn("")
 try{const r=await fetch("/v1/review/"+encodeURIComponent(scope)+"/"+p?.id+"/"+action,{method:"POST",headers:{"X-Lab":"console"}})
 if(!r.ok)throw Error("Review refused. Check expiry and resource revision.")
 const data=await r.json()
 if(["denied","approval_required"].includes(data.status))warn("Gateway: "+label(data.status))
 await refresh()}catch(e){warn(String(e))}finally{wait(false)}}
 return <><header><ShieldCheck color="#69e3c1" size={29}/><strong>VanguardSec</strong><small> / &nbsp; {scope} sandbox</small><span/><i/> {feed?"Live feed":"Connecting"} · {feed?.actor}</header>
 <main><small>SECURITY OPERATIONS</small><h1>Incident desk</h1>
 {error&&<p role="alert">{error}</p>}
 <section><aside><h3><Activity/> Incidents <b>{feed?.chains.length||0}</b></h3>
 {feed?.chains.map(c=><button key={c.id} className={c.id===chain?.id?"selected":""} onClick={()=>{pick(c.id);show("");warn("")}}>
 <small>{c.id} · {c.timeline.length} events</small><strong>{c.timeline.length>1?"Identity compromise":label(c.timeline[0].action)}</strong>
 {c.timeline[0].principal} <ChevronRight size={15}/></button>)}</aside>
 {chain?<><article><h3><ScanLine/> Evidence trail</h3>
 <div className="pad"><small>{chain.services.join(" / ")}</small>
 {chain.timeline.map(e=><button key={e.id} className="event" onClick={()=>show(e.id)}>
 <small>+{e.at}s · {e.id}</small><strong>{label(e.action)} <ArrowUpRight size={15}/></strong><b>{e.techniques}</b> {e.resource}</button>)}</div></article>
 <article><h3><ShieldCheck/> Response</h3><div className="pad">{chain.hold?<p>Safety hold · Review untrusted evidence</p>:p?<><b>{label(p.status)}</b><h2>{label(p.playbook)}</h2><small>TIER {p.tier} · SANDBOX DIFF</small>
 <pre>− {JSON.stringify(p.before)}<br/><em>+ {JSON.stringify(p.after)}</em></pre>
 <div className="controls">{p.status==="pending_approval"?<><button disabled={busy} onClick={()=>review("approve")}><Check/>Approve</button><button disabled={busy} onClick={()=>review("reject")}><X/>Reject</button></>:p.status==="verified"?<button disabled={busy} onClick={()=>review("rollback")}><Undo2/>Rollback</button>:p.status==="approved"?<button disabled={busy} onClick={()=>review("retry")}>Retry gateway</button>:null}</div>
 <h4>Decision history</h4>{p.history.map((h,i)=><p key={i}>{label(h.status)}<br/><small>{h.actor} · {new Date(h.at*1000).toLocaleTimeString()}</small></p>)}</>:<p>Review evidence manually</p>}</div></article></>:<p>Waiting for synthetic events</p>}</section></main>
 {evidence&&<aside className="drawer"><button onClick={()=>show("")}><X/>Close</button><h2>Source event {drawer}</h2><pre>{JSON.stringify(evidence,null,2)}</pre></aside>}</>}
createRoot(document.getElementById("root")!).render(<Desk/>)
