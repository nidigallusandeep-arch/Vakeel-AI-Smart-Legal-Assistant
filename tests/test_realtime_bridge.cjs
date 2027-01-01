// Test the actual cloud bridge against a simulated Streamlit parent protocol.
// No browser layout claim; this verifies request sequencing and progressive NDJSON.
const fs=require("fs"),vm=require("vm"),assert=require("assert");
const crypto=require("crypto").webcrypto;
const path=require("path");
const code=fs.readFileSync(path.join(__dirname,"../cloud_ui/bridge.js"),"utf8");
const listeners={},storage=new Map(),seen=[];
const cid="a".repeat(32),mid="b".repeat(32);
let polls=0,stop=false;
const parent={innerHeight:900,postMessage(message){
 seen.push(message.type);
 if(message.type==="streamlit:componentReady"){
  setTimeout(()=>listeners.message({source:parent,data:{type:"streamlit:render",args:{reply:null}}}),1);
 }
 if(message.type!=="streamlit:setComponentValue")return;
 const q=message.value;let body={},status=200;
 if(q.path==="/api/state?mode=fast")body={knowledge:{engine:"BM25"}};
 else if(q.path.endsWith("/generate?poll=true"))body={id:mid,status:"generating"};
 else if(q.path.includes("/progress/")){
  polls++;
  body={preview:polls===1?"Python ":polls===2?"Python is ":"",content:polls>=3?"Python is useful.":"",sources:[],
        metrics:{elapsed_ms:polls*450,provider_requests:1,retrieved_passages:0},wait_until:polls===1?123:null,
        status:stop?"stopped":polls>=3?"complete":"generating"};
 }else if(q.path.endsWith("/stop")){stop=true;body={ok:true};}
 else if(q.path==="/api/chats"&&q.method==="POST")body={id:cid,messages:[]};
 else body={chats:[]};
 setTimeout(()=>listeners.message({source:parent,data:{type:"streamlit:render",args:{reply:{id:q.id,status,body}}}}),2);
}};
const window={parent,screen:{availHeight:900},
 localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},
 addEventListener:(event,callback)=>listeners[event]=callback,
 fetch:async()=>new Response("asset")};
vm.createContext({});const context={window,crypto,setTimeout,clearTimeout,TextEncoder,ReadableStream,Response,FormData,JSON,Promise,Error,Math,Map,Array,String};
vm.createContext(context);vm.runInContext(code,context);
(async()=>{
 const a=await window.fetch("/api/chats",{method:"POST",body:"{}"});
 assert.equal((await a.json()).id,cid);
 const response=await window.fetch("/api/chats/"+cid+"/generate",{method:"POST",body:JSON.stringify({question:"Python",mode:"fast"})});
 const lines=(await response.text()).trim().split("\n").map(JSON.parse);
 assert(lines.some(x=>x.type==="start"));
 assert.equal(lines.filter(x=>x.type==="metrics").length,3);
 assert.equal(lines.find(x=>x.type==="metrics").wait_until,123);
 assert.equal(lines.filter(x=>x.type==="metrics").at(-1).metrics.elapsed_ms,1350);
 assert.equal(lines.filter(x=>x.type==="preview"&&x.text).length,2);
 assert(lines.some(x=>x.type==="preview"&&x.text===""));
 assert.equal(lines.filter(x=>x.type==="delta").length,1);
 assert.equal(lines.find(x=>x.type==="delta").text,"Python is useful.");
 assert(lines.at(-1).type==="done"&&lines.at(-1).status==="complete");
 assert(seen.includes("streamlit:componentReady")&&seen.includes("streamlit:setComponentValue"));
 console.log("PASS: streamlit-ready handshake, serialized RPC queue, real frontend adapter live preview is separate from final answer content, metrics and cooldown event propagation.");
})().catch(e=>{console.error(e);process.exitCode=1;});
