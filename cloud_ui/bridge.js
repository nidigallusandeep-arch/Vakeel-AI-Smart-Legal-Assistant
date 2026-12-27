/* Streamlit v1 bidirectional transport for the retained premium frontend.
 * All /api operations are handled inside the Python app. No request to localhost.
 */
"use strict";
(()=>{
 const memory=new Map();
 const storage={
   getItem(key){try{return window.localStorage.getItem(key)??memory.get(key)??null;}catch{return memory.get(key)??null;}},
   setItem(key,value){memory.set(key,String(value));try{window.localStorage.setItem(key,String(value));}catch{}}
 };
 window.DSGPTStorage=storage;
 const uuid=()=>Array.from(crypto.getRandomValues(new Uint8Array(16)),n=>n.toString(16).padStart(2,"0")).join("");
 let owner=storage.getItem("vakeel-cloud-owner");
 if(!/^[a-f0-9]{32}$/.test(owner||"")){owner=uuid();storage.setItem("vakeel-cloud-owner",owner);}
 const queue=[];
 let processing=null,ready=false;
 function post(type,fields={}){
   window.parent.postMessage({isStreamlitMessage:true,type,...fields},"*");
 }
 function frameHeight(){
   let h=window.screen?.availHeight||800;
   try{if(window.parent.innerHeight>400)h=window.parent.innerHeight;}catch{}
   post("streamlit:setFrameHeight",{height:Math.max(490,h-6)});
 }
 function next(){
   if(!ready||processing||!queue.length)return;
   processing=queue.shift();
   const current=processing;
   current.timeout=setTimeout(()=>{
     if(processing!==current)return;
     processing=null;current.reject(Error("Streamlit did not respond. Reload the page and retry."));
     next();
   },120000);
   post("streamlit:setComponentValue",{value:current.request,dataType:"json"});
 }
 window.addEventListener("message",event=>{
   if(event.source!==window.parent||event.data?.type!=="streamlit:render")return;
   ready=true;
   const reply=event.data.args?.reply;
   if(processing&&reply?.id===processing.request.id){
     const current=processing;processing=null;clearTimeout(current.timeout);
     current.resolve(reply);
   }
   // Give Streamlit time to finish the current rerun before sending a new event.
   setTimeout(next,25);
 });
 window.addEventListener("resize",frameHeight);
 post("streamlit:componentReady",{apiVersion:1});
 frameHeight();
 function request(path,method="GET",body=null,files=null){
   return new Promise((resolve,reject)=>{
     queue.push({request:{id:uuid(),owner,path,method,body,files},resolve,reject});
     next();
   });
 }
 function asResponse(reply){
   return new Response(JSON.stringify(reply.body??{}),{
     status:reply.status||500,headers:{"Content-Type":"application/json"}
   });
 }
 async function encodeFiles(form){
   const entries=form.getAll("files");
   if(entries.reduce((n,file)=>n+file.size,0)>8*1024*1024)
      throw Error("Streamlit Cloud uploads are limited to 8 MB total.");
   return await Promise.all(entries.map(file=>new Promise((resolve,reject)=>{
     const reader=new FileReader();
     reader.onload=()=>resolve({name:file.name,type:file.type,data:String(reader.result).split(",")[1]||""});
     reader.onerror=()=>reject(Error("Unable to read uploaded file."));
     reader.readAsDataURL(file);
   })));
 }
 const encoder=new TextEncoder();
 const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
 async function streamTurn(path,body){
   const opened=await request(path+"?poll=true","POST",body);
   if(opened.status<200||opened.status>=300)return asResponse(opened);
   const mid=opened.body.id;
   const cid=path.split("/")[3];
   const mode=body?.mode||"fast";
   let previous="",hasSources=false,cancelled=false,lastPhase="";
   const stream=new ReadableStream({
     async start(controller){
       const emit=(type,fields={})=>{
         if(!cancelled)controller.enqueue(encoder.encode(JSON.stringify({type,...fields})+"\n"));
       };
       try{
         emit("start",{id:mid});
         emit("phase",{text:"Retrieving relevant knowledge…"});
         while(!cancelled){
           const status=await request("/api/chats/"+cid+"/progress/"+mid);
           if(status.status!==200)throw Error(status.body?.detail||"Unable to retrieve generation progress.");
           const m=status.body;
           if(m.status==="generating"&&m.phase&&m.phase!==lastPhase){
             lastPhase=m.phase;emit("phase",{text:m.phase});
           }
           if(m.sources?.length&&!hasSources){
             hasSources=true;
             let engine="Ready";
             try{const s=await request("/api/state?mode="+mode);engine=s.body?.knowledge?.engine||engine;}catch{}
             emit("sources",{sources:m.sources,engine});
             emit("phase",{text:"Generating answer…"});
           }
           const text=m.content||"";
           if(text!==previous){
             if(text.startsWith(previous))emit("delta",{text:text.slice(previous.length)});
             else emit("replace",{text});
             previous=text;
           }
           if(m.status!=="generating"){
             emit("done",{id:mid,status:m.status,error:m.error||""});
             break;
           }
           await wait(600);
         }
         if(!cancelled)controller.close();
       }catch(error){if(!cancelled)controller.error(error);}
     },
     cancel(){cancelled=true;}
   });
   return new Response(stream,{status:200,headers:{"Content-Type":"application/x-ndjson"}});
 }
 const original=window.fetch.bind(window);
 window.fetch=async(input,options={})=>{
   if(typeof input!=="string"||!input.startsWith("/api/"))return original(input,options);
   const method=(options.method||"GET").toUpperCase();
   const body=options.body instanceof FormData?null:options.body?JSON.parse(options.body):null;
   if(method==="POST"&&/\/generate$/.test(input))return streamTurn(input,body);
   const files=options.body instanceof FormData?await encodeFiles(options.body):null;
   return asResponse(await request(input,method,body,files));
 };
})();
