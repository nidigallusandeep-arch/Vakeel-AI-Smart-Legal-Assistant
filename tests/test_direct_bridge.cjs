const fs=require("fs"),vm=require("vm"),assert=require("assert"),crypto=require("crypto").webcrypto;
const code=fs.readFileSync(require("path").join(__dirname,"../cloud_ui/bridge.js"),"utf8");
const cid="a".repeat(32),mid="b".repeat(32),seen=[];
let polls=0;
const window={localStorage:{getItem(){return null;},setItem(){}},addEventListener(){},
 async fetch(path,options){
  assert.equal(path,"/rpc");assert.equal(options.headers["X-Vakeel-Local"],"1");
  const req=JSON.parse(options.body);seen.push(req.path);
  let body={};
  if(req.path==="/api/chats")body={id:cid};
  else if(req.path.includes("/generate?"))body={id:mid};
  else if(req.path.includes("/progress/"))body={content:"RAG answer",status:++polls===1?"generating":"done"};
  else if(req.path==="/api/speech")body={data:"test",mime:"audio/wav"};
  return new Response(JSON.stringify({id:req.id,status:200,body}));
 }};
window.parent=window;
const context={window,crypto,Map,JSON,TextEncoder,FormData,Response,ReadableStream,setTimeout,clearTimeout};
vm.createContext(context);vm.runInContext(code,context);
(async()=>{
 assert.equal(window.VakeelDirectMode,true);
 const res=await window.fetch("/api/chats",{method:"POST",body:"{}"});assert.equal((await res.json()).id,cid);
 const stream=await window.fetch("/api/chats/"+cid+"/generate",{method:"POST",body:JSON.stringify({question:"Test"})});
 const events=(await stream.text()).trim().split("\n").map(JSON.parse);assert(events.some(e=>e.type==="delta"&&e.text==="RAG answer"));assert.equal(events.at(-1).status,"done");
 const audio=await window.fetch("/api/speech",{method:"POST",body:JSON.stringify({provider:"mac"})});assert.equal((await audio.json()).mime,"audio/wav");
 console.log("PASS: direct top-level RPC, streamed answer and speech data; no Streamlit iframe handshake.");
})().catch(e=>{console.error(e);process.exitCode=1;});
