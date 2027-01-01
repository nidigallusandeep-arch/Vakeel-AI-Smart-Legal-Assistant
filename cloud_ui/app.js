"use strict";
const $=id=>document.getElementById(id);
const state={active:null,chats:[],messages:[],busy:false,remoteBusy:false,editing:false,key:"",providerKeys:{gemini:"",groq:""},serverKeys:{},defaultModels:{gemini:"gemini-3.8-flash",groq:"openai/gpt-oss-120b"},serverKey:false,azureVoice:false,localVoice:false,settings:{voice_engine:"auto",provider:"gemini",workspace_mode:"chat",voice_speed:.9,voice_gender:"female",device_voice:"",language:"English",style:"Simple explanation",mode:"fast",generation_mode:"fast",top_k:3,wait_for_quota:true,allow_general:true,private_consent:false,source_mode:"official",model:"gemini-3.8-flash"},phase:"Retrieving relevant knowledge…",frame:0,inspectorTab:"activity",detailsMid:null,detailsSource:null,catalogue:null,connected:false};
try{const saved=JSON.parse(window.DSGPTStorage.getItem("vakeel-settings")||"{}");Object.assign(state.settings,saved);if(!saved.provider){state.settings.provider="gemini";state.settings.model="gemini-3.8-flash";state.settings.voice_engine="auto";}}catch{}
if(!["gemini","groq"].includes(state.settings.provider))state.settings.provider="gemini";
state.settings.workspace_mode=state.settings.generation_mode==="advanced"?"research":"chat";
state.settings.private_consent=false;state.settings.source_mode="official";
if(state.settings.generation_mode!=="advanced")state.settings.generation_mode="fast";
const topics=[
 ["CO","Indian Constitution","Articles, rights and duties","Explain the Indian Constitution and its purpose."],
 ["FR","Fundamental Rights","Rights, freedoms and protections","What are fundamental rights in India?"],
 ["BNS","Bharatiya Nyaya Sanhita","Criminal law","What is the Bharatiya Nyaya Sanhita?"],
 ["BNSS","Criminal Procedure","Procedural legal framework","Compare BNS and BNSS."],
 ["BSA","Evidence Law","Legal evidence and proof","What is the Bharatiya Sakshya Adhiniyam?"],
 ["CP","Consumer Protection","Complaints and consumer rights","What are my consumer rights in India?"],
 ["CY","Cyber & Data Protection","Privacy and digital law","What is the Digital Personal Data Protection Act?"],
 ["FM","Family & Marriage","Marriage and family rights","Explain the Hindu Marriage Act."],
 ["WC","Women & Children","Protection and welfare","What legal protections are available against domestic violence?"],
 ["PR","Property & Rental","Property and tenancy information","Explain the Transfer of Property Act."],
 ["LB","Employment & Labour","Wages and workplace law","What is the Code on Wages?"],
 ["CT","Contracts & Commerce","Agreements and obligations","Explain the Indian Contract Act."],
 ["RTI","Right to Information","Public information access","What is the Right to Information Act?"],
 ["LA","Legal Aid & Procedure","Legal services and courts","What is the Legal Services Authorities Act?"],
 ["LT","Legal Terminology","Understand legal documents","Explain common legal terminology in simple words."]
];
function el(tag,cls,text){const node=document.createElement(tag);if(cls)node.className=cls;if(text!==undefined)node.textContent=text;return node;}
function button(text,cls,fn,title){const b=el("button",cls,text);b.type="button";if(title){b.title=title;b.setAttribute("aria-label",title);}b.addEventListener("click",fn);return b;}
let toastTimer;
function toast(text){const node=$("toast");node.textContent=text;node.hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>node.hidden=true,2400);}
function showError(text){$("error").textContent=text||"";$("error").hidden=!text;}
async function api(path,options={}){const init={...options,headers:{...(options.body instanceof FormData?{}:{"Content-Type":"application/json"}),...(options.headers||{})}};const res=await fetch(path,init);if(!res.ok){let message="Request failed. Try again.";try{const body=await res.json();if(typeof body.detail==="string")message=body.detail;}catch{}throw Error(message);}return res.json();}
function setTheme(theme){document.documentElement.dataset.theme=theme;$("theme-label").textContent=theme==="dark"?"Light mode":"Dark mode";$("theme-icon").textContent=theme==="dark"?"☀":"☾";window.DSGPTStorage.setItem("vakeel-theme",theme);}
setTheme(window.DSGPTStorage.getItem("vakeel-theme")==="dark"?"dark":"light");
$("theme").onclick=()=>setTheme(document.documentElement.dataset.theme==="dark"?"light":"dark");
function closeSidebar(){if(matchMedia("(max-width:700px)").matches){$("shell").classList.remove("mobile-open");$("overlay").hidden=true;}}
$("collapse").onclick=()=>{if(matchMedia("(max-width:700px)").matches)closeSidebar();else $("shell").classList.add("collapsed");};
$("expand").onclick=()=>{if(matchMedia("(max-width:700px)").matches){$("shell").classList.add("mobile-open");$("overlay").hidden=false;}else $("shell").classList.remove("collapsed");};
$("overlay").onclick=closeSidebar;
window.addEventListener("resize",()=>{if(innerWidth>700)closeSidebar();});
function activeBusy(){return state.busy||state.remoteBusy;}
function renderComposer(){
  const busy=activeBusy(),blocked=busy||state.voiceMode||state.voiceRecording||state.voiceWorking||state.readingAloud;$("send").hidden=busy;$("stop").hidden=!busy;$("question").disabled=blocked;
  $("send").disabled=blocked||!$("question").value.trim();$("new").disabled=blocked;
  $("composer-context").textContent=state.settings.language+" · "+state.settings.style;
  const home=!state.messages.length&&!busy;
  $("workspace").classList.toggle("home",home);
  $("home-actions").hidden=!home;
  $("welcome").hidden=!home;
  $("topics-nav").disabled=blocked;$("browse-topics").disabled=blocked;
  $("quick-mode").title="Response mode: "+state.settings.generation_mode+" · click to switch";
  $("quick-mode-label").textContent=state.settings.generation_mode==="advanced"?"Advanced":"Fast";
  $("quick-mode").dataset.mode=state.settings.generation_mode;
  $("quick-mode").disabled=blocked;$("quick-upload").disabled=blocked;
  const research=state.settings.generation_mode==="advanced";
  $("chat-mode").setAttribute("aria-pressed",String(!research));$("research-mode").setAttribute("aria-pressed",String(research));
  $("chat-mode").disabled=blocked;$("research-mode").disabled=blocked;
  $("provider-chip").textContent=state.settings.provider==="gemini"?"Gemini":"Groq";$("provider-chip").disabled=blocked;
  $("export-chat").disabled=busy||!state.messages.length;
  document.querySelectorAll(".suggestion-chip").forEach(b=>b.disabled=blocked);
  $("sidebar-language").value=state.settings.language;
  if(!busy){$("stop").disabled=false;$("stop").replaceChildren(el("span","stop-square"),document.createTextNode(" Stop"));}
  document.querySelectorAll(".topic").forEach(b=>b.disabled=blocked);
  document.querySelectorAll(".history-row button").forEach(b=>b.disabled=blocked);
}
function resizeInput(){const node=$("question");node.style.height="auto";node.style.height=Math.min(node.scrollHeight,160)+"px";}
function nearBottom(){const s=$("scroll");return s.scrollHeight-s.scrollTop-s.clientHeight<130;}
function updateJump(){$("jump-latest").hidden=!state.messages.length||nearBottom();}
function scrollBottom(force=false){if(force||nearBottom())requestAnimationFrame(()=>{$("scroll").scrollTop=$("scroll").scrollHeight;updateJump();});}
$("scroll").addEventListener("scroll",updateJump,{passive:true});
$("jump-latest").onclick=()=>scrollBottom(true);
$("question").addEventListener("input",()=>{resizeInput();renderComposer();});
$("question").addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey&&!e.isComposing&&e.keyCode!==229){e.preventDefault();if(!activeBusy()&&$("question").value.trim())$("composer").requestSubmit();}});
function renderTopics(){
 const grid=$("topics");grid.replaceChildren();
 for(const [code,title,description,prompt] of topics){
  const card=button("","topic",()=>{$("topics-dialog").close();start({question:prompt});},"Explore "+title);
  const text=el("div","topic-text");text.append(el("strong","",title),el("small","",description));
  card.append(el("span","topic-code",code),text,el("span","topic-arrow","↗"));grid.append(card);
 }
}
renderTopics();
for(const [label,mark,question] of [
 ["Know my rights","§","What are fundamental rights in India?"],
 ["Consumer rights","✓","What are my consumer rights in India?"],
 ["Understand a law","¶","Explain Article 21A"]
]){
 const card=button("","suggestion-chip",()=>start({question}),question);
 card.append(el("span","suggestion-mark",mark),el("span","",label));
 $("welcome-questions").append(card);
}
function openTopics(){if(!activeBusy()&&!$("topics-dialog").open)$("topics-dialog").showModal();}
$("topics-nav").onclick=$("browse-topics").onclick=openTopics;
$("close-topics").onclick=()=>$("topics-dialog").close();
function setKnowledge(k){
 if(!k)return;state.knowledge=k;const summary=$("kb-summary");summary.replaceChildren(el("span","signal"));const content=el("div");
 content.append(el("strong","",k.ready?"Knowledge base ready":"Knowledge base"),
  el("small","",k.ready?k.documents+" documents · "+k.engine:"Indexes automatically on first question"));summary.append(content);
 $("dataset-name").textContent=k.dataset;$("engine-label").textContent=k.ready?k.engine:state.settings.mode==="hybrid"?"Hybrid retrieval":"Fast retrieval";
}
function renderHistory(){
 const q=$("search").value.toLowerCase().trim(),box=$("history");box.replaceChildren();
 const filtered=state.chats.filter(c=>c.title.toLowerCase().includes(q));
 if(!filtered.length){box.append(el("p","history-empty",q?"No matching conversations.":"Your conversations will appear here."));}
 let priorGroup=null;
 for(const c of filtered){
  const group=c.pinned?"Pinned":"Recent";if(group!==priorGroup){box.append(el("div","history-group-label",group));priorGroup=group;}
  const row=el("div","history-row"+(c.id===state.active?" selected":""));
  const link=button(c.title,"chat-link",()=>openChat(c.id).catch(e=>showError(e.message)),"Open "+c.title);
  link.title=c.title;
  const pin=button(c.pinned?"★":"☆","icon-btn pin-action"+(c.pinned?" pinned":""),()=>pinChat(c),(c.pinned?"Unpin ":"Pin ")+c.title);
  const rename=button("✎","icon-btn",()=>renameChat(c),"Rename "+c.title);
  const del=button("×","icon-btn",()=>deleteChat(c),"Delete "+c.title);
  row.append(link,pin,rename,del);box.append(row);
 }
 const active=state.chats.find(c=>c.id===state.active);$("active-title").textContent=active?active.title:"";renderComposer();
}
$("search").addEventListener("input",renderHistory);
function statePath(){return "/api/state?mode="+encodeURIComponent(state.settings.mode)+"&source_mode="+encodeURIComponent(state.settings.source_mode||"official");}
function setConnection(connected){state.connected=connected;$("connection-status").dataset.connected=String(connected);$("connection-label").textContent=connected?"Connected":"Reconnecting";}
async function refreshState(){const info=await api(statePath());setConnection(true);state.chats=info.chats;state.serverKeys=info.server_keys||{groq:!!info.server_key};state.serverKey=!!state.serverKeys[state.settings.provider];Object.assign(state.defaultModels,info.default_models||{});state.azureVoice=!!info.azure_voice;state.localVoice=!!info.local_voice;setKnowledge(info.knowledge);renderHistory();return info;}
async function openChat(id){if(state.busy&&id!==state.active)return;state.active=id;window.DSGPTStorage.setItem("vakeel-active",id||"");state.messages=id?(await api("/api/chats/"+id)).messages:[];state.remoteBusy=state.messages.some(m=>m.status==="generating");state.editing=false;renderHistory();renderMessages(true);closeSidebar();showError("");}
async function newChat(){if(activeBusy()||state.voiceMode||state.voiceRecording||state.voiceWorking)return;await openChat(null);$("question").value="";resizeInput();renderComposer();$("question").focus();}
$("new").onclick=()=>newChat().catch(e=>showError(e.message));
let renameId=null;
function renameChat(chat){renameId=chat.id;$("rename-title").value=chat.title;$("rename-dialog").showModal();$("rename-title").select();}
$("close-rename").onclick=$("cancel-rename").onclick=()=>$("rename-dialog").close();
$("rename-form").onsubmit=async e=>{e.preventDefault();try{await api("/api/chats/"+renameId,{method:"PATCH",body:JSON.stringify({title:$("rename-title").value})});$("rename-dialog").close();await refreshState();toast("Conversation renamed");}catch(e){toast(e.message);}};
async function pinChat(chat){if(activeBusy())return;try{await api("/api/chats/"+chat.id,{method:"PATCH",body:JSON.stringify({pinned:!chat.pinned})});await refreshState();toast(chat.pinned?"Conversation unpinned":"Conversation pinned");}catch(e){showError(e.message);}}
async function deleteChat(chat){if(!confirm('Delete "'+chat.title+'"? This cannot be undone.'))return;try{await api("/api/chats/"+chat.id,{method:"DELETE"});if(state.active===chat.id)await openChat(null);await refreshState();toast("Conversation deleted");}catch(e){showError(e.message);}}
function providerNote(provider){
 const name=provider==="gemini"?"Gemini":"Groq";
 $("key-note").textContent=state.serverKeys[provider]?"A server-side "+name+" key is configured. Leave blank to use it.":"Enter a "+name+" key here or configure "+provider.toUpperCase()+"_API_KEY in .env. Session keys stay in memory.";
}
function openSettings(){
 $("provider").value=state.settings.provider;
 $("language").value=state.settings.language;$("style").value=state.settings.style;$("mode").value=state.settings.mode;$("generation-mode").value=state.settings.generation_mode;$("top-k").value=String(state.settings.top_k);$("model").value=state.settings.model;$("api-key").value=state.key;$("source-mode").value=state.settings.source_mode||"official";$("allow-general").checked=state.settings.allow_general!==false;$("private-consent").checked=state.settings.private_consent===true;
 $("wait-for-quota").checked=state.settings.wait_for_quota!==false;
 providerNote(state.settings.provider);
 if(typeof loadVoiceSettings==="function")loadVoiceSettings();
 $("settings-dialog").showModal();
}
$("settings").onclick=$("engine-chip").onclick=$("provider-chip").onclick=openSettings;
$("provider").onchange=()=>{const selected=$("provider").value;$("model").value=selected===state.settings.provider?state.settings.model:state.defaultModels[selected];$("api-key").value=state.providerKeys[selected]||"";$("private-consent").checked=false;providerNote(selected);};
$("sidebar-language").onchange=()=>{state.settings.language=$("sidebar-language").value;window.DSGPTStorage.setItem("vakeel-settings",JSON.stringify(state.settings));renderComposer();};
$("close-settings").onclick=$("cancel-settings").onclick=()=>$("settings-dialog").close();
$("generation-mode").onchange=()=>{$("top-k").value=$("generation-mode").value==="advanced"?"6":"3";};
$("settings-form").onsubmit=async e=>{e.preventDefault();state.settings={...readVoiceSettings(),provider:$("provider").value,workspace_mode:$("generation-mode").value==="advanced"?"research":"chat",language:$("language").value,style:$("style").value,mode:$("mode").value,generation_mode:$("generation-mode").value,top_k:Number($("top-k").value),wait_for_quota:$("wait-for-quota").checked,model:$("model").value.trim(),source_mode:$("source-mode").value,allow_general:$("allow-general").checked,private_consent:$("private-consent").checked};state.key=$("api-key").value.trim();state.providerKeys[state.settings.provider]=state.key;state.serverKey=!!state.serverKeys[state.settings.provider];window.DSGPTStorage.setItem("vakeel-settings",JSON.stringify(state.settings));$("settings-dialog").close();renderComposer();refreshState().catch(()=>{});toast("Settings saved");};
$("upload-trigger").onclick=()=>$("upload").click();
$("upload").onchange=async e=>{
 const files=[...e.target.files];if(!files.length)return;
 if(activeBusy()){toast("Stop generation before replacing documents.");e.target.value="";return;}
 const form=new FormData();for(const f of files)form.append("files",f);
 $("upload-status").textContent="Reading and indexing documents…";$("upload").disabled=true;$("upload-trigger").disabled=true;
 try{const info=await api("/api/library",{method:"POST",body:form});state.catalogue=null;setKnowledge(info);$("source-mode").value="private";$("upload-status").textContent="Indexed "+info.documents+" documents/pages and "+info.chunks+" passages.";toast("Knowledge base updated");}
 catch(e){$("upload-status").textContent=e.message;}finally{$("upload").disabled=false;$("upload-trigger").disabled=false;e.target.value="";}
};
$("reset-library").onclick=async()=>{if(activeBusy()){toast("Stop generation before changing documents.");return;}try{state.catalogue=null;setKnowledge(await api("/api/library/reset",{method:"POST"}));$("upload-status").textContent="Built-in dataset restored.";$("source-mode").value="official";state.settings.source_mode="official";state.settings.private_consent=false;toast("Uploaded documents removed");}catch(e){toast(e.message);}};
document.addEventListener("keydown",e=>{if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==="k"){e.preventDefault();newChat();}if((e.metaKey||e.ctrlKey)&&e.key===","){e.preventDefault();openSettings();}});
async function copyText(text){try{if(navigator.clipboard){await navigator.clipboard.writeText(text);toast("Copied to clipboard");return;}}catch{}const input=el("textarea");input.value=text;document.body.append(input);input.select();const ok=document.execCommand("copy");input.remove();toast(ok?"Copied to clipboard":"Clipboard unavailable");}
const keywords=new Set(("def class return if elif else for while break continue pass import from as with try except finally raise yield lambda True False None and or not in is async await print len range list dict set tuple str int float bool SELECT FROM WHERE JOIN INNER LEFT RIGHT FULL ON GROUP BY HAVING ORDER ASC DESC LIMIT OFFSET INSERT INTO VALUES UPDATE SET DELETE CREATE TABLE VIEW INDEX DROP ALTER DISTINCT UNION ALL CASE WHEN THEN END BEGIN COMMIT NULL COUNT SUM AVG MAX MIN OVER PARTITION ROW_NUMBER RANK DENSE_RANK WITH AND OR NOT AS IN IS BETWEEN LIKE EXISTS COALESCE").split(" ").map(x=>x.toLowerCase()));
function highlight(code,node){
 const pattern=/(#[^\n]*|--[^\n]*|\/\*[\s\S]*?\*\/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\b\d+(?:\.\d+)?\b|\b[A-Za-z_][A-Za-z0-9_]*\b|[=+*\/<>!:%-])/g;
 let last=0;for(const m of code.matchAll(pattern)){node.append(document.createTextNode(code.slice(last,m.index)));const value=m[0];let cls="";if(value.startsWith("#")||value.startsWith("--")||value.startsWith("/*"))cls="tok-comment";else if(value.startsWith('"')||value.startsWith("'"))cls="tok-string";else if(/^\d/.test(value))cls="tok-number";else if(keywords.has(value.toLowerCase()))cls="tok-key";else if(/^[=+*\/<>!:%-]$/.test(value))cls="tok-op";node.append(cls?el("span",cls,value):document.createTextNode(value));last=m.index+value.length;}node.append(document.createTextNode(code.slice(last)));
}
function codeBlock(language,code){const box=el("div","code-block"),bar=el("div","code-bar"),pre=el("pre"),content=el("code");bar.append(el("span","",language||"code"),button("Copy code","",()=>copyText(code),"Copy code"));highlight(code,content);pre.append(content);box.append(bar,pre);return box;}
function decodeEntities(text){
 return String(text??"").replace(/&(#x[0-9a-f]+|#\d+|amp|lt|gt|quot|apos|nbsp);/gi,(whole,entity)=>{
  const known={amp:"&",lt:"<",gt:">",quot:'"',apos:"'",nbsp:" "};
  if(entity[0]==="#"){const x=entity[1].toLowerCase()==="x",n=parseInt(entity.slice(x?2:1),x?16:10);return Number.isFinite(n)&&n>=0&&n<=0x10ffff?String.fromCodePoint(n):whole;}
  return known[entity.toLowerCase()]??whole;
 });
}
function rawHTMLText(text){
 return text.replace(/<(script|style)\b[^>]*>[\s\S]*?<\/\1>/gi,"")
 .replace(/<h([1-6])[^>]*>(.*?)<\/h\1>/gi,(_,n,value)=>"#".repeat(Number(n))+" "+value+"\n")
 .replace(/<br\s*\/?>/gi,"\n").replace(/<\/(?:p|div|li)>/gi,"\n")
 .replace(/<\/?[a-zA-Z][^>]*>/g,"");
}
function addText(parent,value){
 const text=decodeEntities(value),regex=/\[[SR]\d+\]/g;let last=0;
 for(const m of text.matchAll(regex)){parent.append(document.createTextNode(text.slice(last,m.index)),el("span","citation",m[0]));last=m.index+m[0].length;}
 parent.append(document.createTextNode(text.slice(last)));
}
function renderInline(tokens,parent){
 for(const t of tokens||[]){
  if(["text","escape"].includes(t.type)){if(t.tokens)renderInline(t.tokens,parent);else addText(parent,t.text);}
  else if(t.type==="strong"||t.type==="em"||t.type==="del"){const n=el(t.type);renderInline(t.tokens,n);parent.append(n);}
  else if(t.type==="codespan")parent.append(el("code","inline-code",decodeEntities(t.text)));
  else if(t.type==="br")parent.append(el("br"));
  else if(t.type==="link"){
   const safe=/^https?:\/\//i.test(t.href);const n=el(safe?"a":"span");
   renderInline(t.tokens||[{type:"text",text:t.text}],n);
   if(safe){n.href=t.href;n.target="_blank";n.rel="noopener noreferrer";}parent.append(n);
  }
  else if(t.type==="image")addText(parent,t.text||"Image");
  else if(t.type==="html")addText(parent,rawHTMLText(t.raw||t.text||""));
  else if(t.tokens)renderInline(t.tokens,parent);
  else addText(parent,t.text||t.raw||"");
 }
}
function renderBlocks(tokens,parent,depth=0){
 for(const t of tokens||[]){
  if(t.type==="space"||t.type==="def")continue;
  if(t.type==="code"){parent.append(codeBlock(t.lang||"code",t.text));continue;}
  if(t.type==="hr"){parent.append(el("hr"));continue;}
  if(t.type==="heading"||t.type==="paragraph"||t.type==="text"){
   const n=el(t.type==="heading"?"h"+Math.min(6,t.depth):"p");renderInline(t.tokens||[{type:"text",text:t.text}],n);parent.append(n);continue;
  }
  if(t.type==="blockquote"){const n=el("blockquote");renderBlocks(t.tokens,n,depth+1);parent.append(n);continue;}
  if(t.type==="list"){
   const n=el(t.ordered?"ol":"ul");if(t.ordered&&Number(t.start)>1)n.start=Number(t.start);
   for(const item of t.items){const li=el("li");if(item.task)li.append(document.createTextNode(item.checked?"☑ ":"☐ "));
    renderBlocks(item.tokens,li,depth+1);n.append(li);}
   parent.append(n);continue;
  }
  if(t.type==="table"){
   const wrap=el("div","table-wrap"),table=el("table"),head=el("thead"),body=el("tbody");
   const addRow=(rows,cells,tag)=>{const tr=el("tr");for(const cell of cells){const td=el(tag);renderInline(cell.tokens||[{type:"text",text:cell.text}],td);tr.append(td);}rows.append(tr);};
   addRow(head,t.header,"th");for(const row of t.rows)addRow(body,row,"td");
   table.append(head,body);wrap.append(table);parent.append(wrap);continue;
  }
  if(t.type==="html"){const text=rawHTMLText(t.raw||t.text||"");
   if(text.trim()&&depth<4)renderBlocks(marked.lexer(text,{gfm:true,breaks:true}),parent,depth+1);
   continue;
  }
  if(t.tokens)renderBlocks(t.tokens,parent,depth+1);else{const p=el("p");addText(p,t.text||t.raw||"");parent.append(p);}
 }
}
function markdown(text){
 const fragment=document.createDocumentFragment();
 try{renderBlocks(marked.lexer(String(text??""),{gfm:true,breaks:true}),fragment);}
 catch{const p=el("p","",String(text??"").replace(/<\/?[a-zA-Z][^>]*>/g,""));fragment.append(p);}
 return fragment;
}
function sourcePanel(m){
 if(!m.sources?.length)return null;
 const label=m.answer_mode==="reference_only"?"Open retrieved references ("+m.sources.length+")":"View cited sources ("+m.sources.length+")";
 return button(label,"source-open",()=>openInspector("sources",m.id),label);
}
function decorateCitations(content,m){
 if(!m.sources?.length||m.status==="generating")return;
 for(const cite of content.querySelectorAll(".citation")){
  const id=cite.textContent.slice(1,-1);
  if(m.sources.some(s=>s.id===id)){
   const b=button(id,"citation-button",()=>openInspector("sources",m.id,id),"Open source "+id);cite.replaceWith(b);
  }
 }
}
function typing(m){
 const wrap=el("div","typing"),dots=el("span","dots");dots.append(el("i"),el("i"),el("i"));wrap.append(dots,el("span","",m?.phase||state.phase));return wrap;
}
function formatDuration(ms){
 if(!Number.isFinite(ms))return "—";
 return ms<1000?Math.round(ms)+" ms":(ms/1000).toFixed(ms<10000?1:0)+" s";
}
function liveCard(m){
 const card=el("div","live-card"),top=el("div","live-top"),metrics=m.metrics||{};
 const elapsed=Number.isFinite(metrics.elapsed_ms)?metrics.elapsed_ms:Math.max(0,Date.now()-(m.started_at||Date.now()/1000)*1000);
 top.append(typing(m),el("span","live-time",formatDuration(elapsed)));card.append(top);
 const steps=el("div","live-steps"),seen=new Map();
 for(const step of metrics.steps||[])seen.set(step.stage,step);
 for(const [stage,step] of seen){
  const active=metrics.stage===stage;
  steps.append(el("span","live-step "+(active?"active":"done"),(active?"● ":"✓ ")+step.label));
 }
 if(!seen.size)steps.append(el("span","live-step active","● Preparing response"));
 card.append(steps);
 const values=[];
 if(Number.isFinite(metrics.provider_requests))values.push(metrics.provider_requests+" API request"+(metrics.provider_requests===1?"":"s"));
 if(metrics.retrieved_passages)values.push(metrics.retrieved_passages+" evidence passages");
 if(metrics.draft_characters)values.push(metrics.draft_characters.toLocaleString()+" draft characters");
 if(m.wait_until){const seconds=Math.max(0,Math.ceil(m.wait_until-Date.now()/1000));values.push("Retry in "+seconds+"s");}
 if(values.length){const meta=el("div","live-meta");for(const value of values)meta.append(el("span","",value));card.append(meta);}
 return card;
}
function renderAnswerBody(content,m){
 if(m.status==="generating"){
  content.append(liveCard(m));
  if(m.preview){const preview=el("div","live-preview");preview.append(el("div","notice","Live general draft · not yet checked"),markdown(m.preview),el("span","cursor"));content.append(preview);content.dataset.preview=m.preview;}
  else if(m.content)content.append(markdown(m.content));
 }else{content.append(markdown(m.content||""));decorateCitations(content,m);}
}
function refreshRetryButtons(){
 for(const b of document.querySelectorAll("[data-retry-at]")){
  const seconds=Math.max(0,Math.ceil(Number(b.dataset.retryAt)-Date.now()/1000));
  b.textContent=seconds?"↻ Retry in "+seconds+"s":"↻ Retry";
  b.disabled=seconds>0||activeBusy();
 }
}
function renderMessage(m){
 const node=el("article","message "+m.role);node.dataset.mid=m.id;const avatar=el("div","avatar",m.role==="assistant"?"⚖":"YOU");const main=el("div","message-main"),name=el("div","message-name",m.role==="assistant"?"Vakeel AI":"You");main.append(name);
 if(m.error){main.append(el("div","notice"+(m.status==="error"?" error":""),m.error));}
 const content=el("div","message-content");
 if(m.role==="user"){content.textContent=m.content;}
 else renderAnswerBody(content,m);
 main.append(content);
 if(m.role==="assistant"){const panel=sourcePanel(m);if(panel)main.append(panel);if(m.answer_mode==="general"&&m.status!=="generating"&&m.review_status!=="local")main.append(el("div","notice","General information · No supporting knowledge-base citation. Verify important details."));if(m.answer_mode==="limited"&&m.status!=="generating")main.append(el("div","notice","Limited information · No supporting citation for a legal conclusion."));if(m.notice)main.append(el("div","notice",m.notice));}
 if(m.role==="assistant"&&m.status!=="generating"&&m.metrics){const meta=el("div","answer-meta");meta.append(el("span","",formatDuration(m.metrics.elapsed_ms)),el("span","","·"),el("span","",String(m.metrics.provider_requests)+" API request"+(m.metrics.provider_requests===1?"":"s")),button("View activity","",()=>openInspector("activity",m.id)));main.append(meta);}
 if(m.status==="stopped")main.append(el("div","notice","Generation stopped. You can regenerate this response."));
 if(m.status!=="generating"){
  const actions=el("div","message-actions");
  if(m.role==="assistant"){
    if(m.content&&!m.error)actions.append(button("⧉ Copy","",()=>copyText(m.content),"Copy response"));
    if(m.error_code!=="error_echo"){const retry=button(m.status==="error"?"↻ Retry":"↻ Regenerate","",()=>regenerate(m),m.status==="error"?"Retry response":"Regenerate response");if(m.retry_at)retry.dataset.retryAt=String(m.retry_at);actions.append(retry);}
    if(m.content&&!m.error)actions.append(button("▶ Listen","",()=>readAloud(m.content),"Read aloud"));
  }
  else actions.append(button("✎ Edit","",()=>editMessage(m,node),"Edit message"));
  for(const b of actions.querySelectorAll("button"))b.disabled=activeBusy();
  main.append(actions);
 }
 node.append(avatar,main);return node;
}
function renderMessages(force=false){const scroll=$("scroll"),old=scroll.scrollTop,atBottom=nearBottom();$("welcome").hidden=state.messages.length>0;$("messages").hidden=!state.messages.length;$("messages").replaceChildren(...state.messages.map(renderMessage));renderComposer();refreshRetryButtons();if(force||atBottom)scrollBottom(true);else scroll.scrollTop=old;updateJump();}
function repaint(mid){
 const m=state.messages.find(x=>x.id===mid),node=[...$("messages").children].find(n=>n.dataset.mid===mid);
 if(!m||!node)return;
 const pinned=nearBottom();const content=node.querySelector(".message-content");
 if(m.status==="generating"&&content.firstElementChild?.classList.contains("live-card")&&
    (content.dataset.preview||"")===(m.preview||"")){
  content.firstElementChild.replaceWith(liveCard(m));
 }else{content.replaceChildren();delete content.dataset.preview;renderAnswerBody(content,m);}
 if(pinned)scrollBottom(true);else updateJump();
}
function schedulePaint(mid){if(state.frame)return;state.frame=requestAnimationFrame(()=>{state.frame=0;repaint(mid);});}
function editMessage(m,node){if(activeBusy()||state.voiceMode||state.voiceRecording||state.voiceWorking)return;state.editing=true;const main=node.querySelector(".message-main");main.replaceChildren();const field=el("textarea","edit-box");field.value=m.content;field.setAttribute("aria-label","Edit previous message");const controls=el("div","edit-controls");
 controls.append(button("Cancel","secondary",()=>{state.editing=false;renderMessages();}),button("Save & send","primary",()=>{if(field.value.trim()){const position=state.messages.findIndex(x=>x.id===m.id);if(position<state.messages.length-2&&!confirm("Editing this question will replace the later conversation. Continue?"))return;state.editing=false;start({question:field.value.trim(),edit_id:m.id});}}));main.append(field,controls);field.focus();}
function regenerate(m){if(activeBusy()||state.voiceMode||state.voiceRecording||state.voiceWorking)return;const index=state.messages.findIndex(x=>x.id===m.id);if(index<state.messages.length-1&&!confirm("Regenerating this answer will replace the later messages. Continue?"))return;start({regenerate_id:m.id});}
async function start(payload){
 if(activeBusy())return null;
 let mid=null,failed=false;state.busy=true;state.stopRequested=false;state.editing=false;showError("");renderComposer();closeSidebar();
 try{
  if(!state.active){const chat=await api("/api/chats",{method:"POST",body:"{}"});state.active=chat.id;window.DSGPTStorage.setItem("vakeel-active",chat.id);}
  const id=state.active;const response=await fetch("/api/chats/"+id+"/generate",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({...state.settings,api_key:state.key,...payload})});
  if(!response.ok){let error=await response.json().catch(()=>({}));throw Error(error.detail||"Failed to start response.");}
  const reader=response.body.getReader(),decoder=new TextDecoder();let pending="";
  async function handle(event){
   if(event.type==="start"){
    mid=event.id;const chat=await api("/api/chats/"+id);state.messages=chat.messages;
    const message=state.messages.find(x=>x.id===mid);
    if(message){message.content="";message.preview="";message.status="generating";message.sources=[];message.error="";}
    state.phase="Preparing response…";renderMessages(true);refreshState().catch(()=>{});if(state.stopRequested)api("/api/chats/"+id+"/stop",{method:"POST",body:"{}"}).catch(()=>{});
   }else if(event.type==="phase"){state.phase=event.text;const m=state.messages.find(x=>x.id===mid);if(m)m.phase=event.text;if(mid)schedulePaint(mid);}
   else if(event.type==="metrics"){const m=state.messages.find(x=>x.id===mid);if(m){m.metrics=event.metrics;m.wait_until=event.wait_until;schedulePaint(mid);}refreshActivityIfOpen();}
   else if(event.type==="sources"){const m=state.messages.find(x=>x.id===mid);if(m){m.sources=event.sources;$("engine-label").textContent=event.engine;}}
   else if(event.type==="preview"){const m=state.messages.find(x=>x.id===mid);if(m){m.preview=event.text;schedulePaint(mid);}}
   else if(event.type==="delta"){const m=state.messages.find(x=>x.id===mid);if(m){m.content+=event.text;schedulePaint(mid);}}
   else if(event.type==="replace"){const m=state.messages.find(x=>x.id===mid);if(m){m.content=event.text;schedulePaint(mid);}}
  }
  while(true){
   const {value,done}=await reader.read();pending+=decoder.decode(value||new Uint8Array(),{stream:!done});
   let pos;while((pos=pending.indexOf("\n"))>=0){const line=pending.slice(0,pos);pending=pending.slice(pos+1);if(line.trim())await handle(JSON.parse(line));}
   if(done){if(pending.trim())await handle(JSON.parse(pending));break;}
  }
 }catch(error){failed=true;showError(error.message||"Connection interrupted. Retry the answer.");}
 finally{
  state.busy=false;try{if(state.active){const chat=await api("/api/chats/"+state.active);state.messages=chat.messages;state.remoteBusy=state.messages.some(m=>m.status==="generating");}await refreshState();}catch{}renderMessages(true);refreshActivityIfOpen();if(!state.voiceMode&&!$("inspector").open)$("question").focus();
 }
 const completed=state.messages.find(m=>m.id===mid&&m.role==="assistant"&&m.status==="done"&&m.content);
 return !failed&&completed?completed.id:null;
}
$("composer").onsubmit=async e=>{e.preventDefault();const question=$("question").value.trim();if(!question||activeBusy()||state.voiceMode||state.voiceRecording||state.voiceWorking)return;$("question").value="";resizeInput();const result=await start({question});
 if(!result&&!state.messages.some(m=>m.role==="user"&&m.content===question)&&!$("question").value){$("question").value=question;resizeInput();renderComposer();}
};
$("stop").onclick=async()=>{state.stopRequested=true;if(!state.active)return;$("stop").disabled=true;$("stop").textContent="Stopping…";try{await api("/api/chats/"+state.active+"/stop",{method:"POST",body:"{}"});if(!state.busy){const chat=await api("/api/chats/"+state.active);state.messages=chat.messages;state.remoteBusy=false;renderMessages();}}catch(e){showError(e.message);$("stop").disabled=false;}};
async function bootstrap(){try{const info=await refreshState();if(!window.DSGPTStorage.getItem("vakeel-settings"))state.settings.model=state.defaultModels[state.settings.provider];const active=window.DSGPTStorage.getItem("vakeel-active");if(active&&state.chats.some(c=>c.id===active))await openChat(active);else renderMessages();renderComposer();}catch(e){setConnection(false);showError("Unable to connect to the Streamlit workspace. "+e.message);}}
bootstrap();
setInterval(refreshRetryButtons,1000);
setInterval(async()=>{if(state.busy||state.editing||state.voiceMode||state.voiceWorking||state.readingAloud||document.hidden)return;try{const old=JSON.stringify(state.chats);const info=await api(statePath());setConnection(true);state.chats=info.chats;if(old!==JSON.stringify(state.chats))renderHistory();setKnowledge(info.knowledge);if(state.active){if(!state.chats.some(c=>c.id===state.active)){await openChat(null);return;}const chat=await api("/api/chats/"+state.active);if(JSON.stringify(chat.messages)!==JSON.stringify(state.messages)){state.messages=chat.messages;state.remoteBusy=state.messages.some(m=>m.status==="generating");renderMessages();}}}catch{setConnection(false);}},6500);

// Workspace inspector: actual retrieved sources and recorded activity only.
function currentDetailMessage(){
 return state.messages.find(m=>m.id===state.detailsMid&&m.role==="assistant")||
        [...state.messages].reverse().find(m=>m.role==="assistant");
}
function metricCard(label,value){
 const box=el("div","metric-card");box.append(el("strong","",String(value)),el("small","",label));return box;
}
function inspectorHeading(text){return el("h3","inspector-title",text);}
function renderActivity(m){
 const body=$("inspector-body");body.replaceChildren();
 if(!m){body.append(el("p","inspector-empty","Send a question to see retrieval, generation and review activity."));return;}
 const metrics=m.metrics;
 if(!metrics){body.append(el("p","inspector-empty","Activity measurements are not available for this response."));return;}
 const grid=el("div","metric-grid");
 grid.append(metricCard("Response time",formatDuration(metrics.elapsed_ms)),metricCard("API requests",metrics.provider_requests??0),
             metricCard("Retrieved passages",metrics.retrieved_passages??0),metricCard("Cited passages",metrics.cited_passages??0));
 body.append(grid);
 const details=el("div","inspector-summary");
 const route=metrics.route||"Preparing";
 details.append(el("div","","Provider: "+(metrics.provider||"Not recorded")),el("div","","Route: "+route),el("div","","Engine: "+(metrics.engine||"Pending")),
                el("div","","Outcome: "+(metrics.outcome||m.status)));
 if(Number.isFinite(metrics.first_text_ms))details.append(el("div","","First model text: "+formatDuration(metrics.first_text_ms)));
 if(metrics.review_status)details.append(el("div","","Review: "+metrics.review_status.replaceAll("_"," ")));
 if(metrics.reference_passages)details.append(el("div","","Reference-only passages: "+metrics.reference_passages));
 if(metrics.context_characters)details.append(el("div","","Evidence characters sent in context: "+metrics.context_characters.toLocaleString()));
 if(metrics.draft_characters)details.append(el("div","","Draft characters received: "+metrics.draft_characters.toLocaleString()));
 if(m.wait_until)details.append(el("div","","Waiting for provider retry"));
 body.append(details,inspectorHeading("Response timeline"));
 const timeline=el("div","activity-timeline");
 for(const [i,step] of (metrics.steps||[]).entries()){
  const isActive=!!metrics.stage&&i===metrics.steps.length-1&&metrics.stage===step.stage;
  const row=el("div","activity-row"+(isActive?" active":""));
  row.append(el("span","",step.label),el("span","",formatDuration(step.elapsed_ms)));timeline.append(row);
 }
 body.append(timeline);
 if(!metrics.steps?.length)body.append(el("p","inspector-empty","Preparing the request…"));
 body.append(el("p","field-note","These are measured execution statistics, not a legal accuracy or confidence score."));
}
function renderSources(m){
 const body=$("inspector-body");body.replaceChildren();
 if(!m?.sources?.length){body.append(el("p","inspector-empty","No cited or reference-only passages are available for this response."));return;}
 const reference=m.answer_mode==="reference_only";
 body.append(el("p","inspector-summary",reference?"Retrieved references only: they do not establish a verified legal conclusion.":"Source passages cited by the completed response. A citation is not a guarantee of current applicability."));
 for(const s of m.sources){
  const card=el("section","inspector-source"+(state.detailsSource===s.id?" selected":""));card.dataset.sourceId=s.id;
  card.append(el("h3","",s.id+" · "+s.name),el("small","",(s.page?"PDF page "+s.page+" · ":"")+s.source),el("small","",s.heading||""));
  // Render evidence as literal source text. No active markup or injected instructions.
  card.append(el("div","source-excerpt",s.text||""));
  const actions=el("div","library-toolbar");
  actions.append(button("Copy excerpt","secondary",()=>copyText(s.text||"")));
  if(typeof s.url==="string"&&s.url.startsWith("https://")){const link=el("a","","Open original ↗");link.href=s.url;link.target="_blank";link.rel="noopener noreferrer";actions.append(link);}
  card.append(actions);body.append(card);
 }
 if(state.detailsSource)requestAnimationFrame(()=>{const selected=[...body.querySelectorAll(".inspector-source")].find(el=>el.dataset.sourceId===state.detailsSource);if(selected)selected.scrollIntoView({block:"nearest"});});
}
function renderLibraryList(){
 const list=$("library-results"),search=$("library-filter");if(!list||!search)return;
 const q=search.value.trim().toLocaleLowerCase(),docs=state.catalogue||[];
 list.replaceChildren();
 const items=docs.filter(d=>[d.name,d.category,d.id].some(v=>String(v||"").toLocaleLowerCase().includes(q)));
 $("library-count").textContent=items.length+" of "+docs.length+" reference records";
 if(!items.length)list.append(el("p","inspector-empty","No matching documents."));
 for(const d of items){
  const item=el("div","library-item");
  item.append(el("strong","",d.name),el("span","source-kind",d.private?"Private upload":"Public reference"),
              el("small","",d.pages+" pages represented · "+d.passages+" indexed passages"),el("small","",String(d.category||"").replace(/^\d+_/,"").replaceAll("_"," ")));
  if(typeof d.url==="string"&&d.url.startsWith("https://")){const a=el("a","","Open source ↗");a.href=d.url;a.target="_blank";a.rel="noopener noreferrer";item.append(a);}
  list.append(item);
 }
}
async function renderLibrary(){
 const body=$("inspector-body");body.replaceChildren(el("p","inspector-empty","Loading reference collection…"));
 try{
  const result=await api("/api/catalog");
  state.catalogue=result.documents||[];
  if(!$("inspector").open||state.inspectorTab!=="library")return;
  body.replaceChildren();
  const filter=el("input","library-filter");filter.id="library-filter";filter.type="search";filter.placeholder="Search title or category";filter.setAttribute("aria-label","Search reference documents");
  const toolbar=el("div","library-toolbar"),count=el("span");count.id="library-count";
  toolbar.append(button("Upload PDF","primary",()=>{$("inspector").close();openSettings();$("upload").click();}),count);
  const list=el("div");list.id="library-results";body.append(filter,toolbar,list);
  filter.addEventListener("input",renderLibraryList);renderLibraryList();
 }catch(e){if(state.inspectorTab==="library")body.replaceChildren(el("p","inspector-empty",e.message));}
}
function refreshActivityIfOpen(){
 if(!$("inspector").open)return;
 if(state.inspectorTab==="activity")renderActivity(currentDetailMessage());
 else if(state.inspectorTab==="sources"&&!currentDetailMessage()?.status?.includes("generating"))renderSources(currentDetailMessage());
}
function openInspector(tab,mid=null,source=null){
 state.inspectorTab=tab;
 if(mid)state.detailsMid=mid;
 else if(tab!=="library")state.detailsMid=currentDetailMessage()?.id||null;
 state.detailsSource=source;
 const m=currentDetailMessage(),title=tab==="library"?"Knowledge library":tab==="sources"?"Evidence & citations":"Response activity";
 $("inspector-title").textContent=title;
 $("inspector-subtitle").textContent=tab==="library"?"Public reference snapshots and session uploads":tab==="sources"?"Inspect exact source text":"Real-time execution details";
 for(const name of ["activity","sources","library"])$("tab-"+name).setAttribute("aria-selected",String(tab===name));
 if(!$("inspector").open)$("inspector").showModal();
 if(tab==="library")renderLibrary();
 else if(tab==="sources")renderSources(m);
 else renderActivity(m);
}
$("close-inspector").onclick=()=>$("inspector").close();
for(const tab of ["activity","sources","library"]){$("tab-"+tab).onclick=()=>openInspector(tab,state.detailsMid);}
$("library-nav").onclick=()=>openInspector("library");
$("browse-library").onclick=()=>{$("topics-dialog").close();openInspector("library");};
$("activity-button").onclick=()=>openInspector("activity",[...state.messages].reverse().find(m=>m.role==="assistant")?.id||null);
$("quick-upload").onclick=()=>{if(activeBusy())return;openSettings();$("upload").click();};
function setWorkspaceMode(advanced){
 if(activeBusy()||state.voiceMode||state.voiceRecording||state.voiceWorking||state.readingAloud)return;
 state.settings.workspace_mode=advanced?"research":"chat";
 state.settings.generation_mode=advanced?"advanced":"fast";state.settings.top_k=advanced?6:3;
 state.settings.style=advanced?"Detailed explanation":"Simple explanation";
 window.DSGPTStorage.setItem("vakeel-settings",JSON.stringify(state.settings));
 renderComposer();toast(advanced?"Research · plan, retrieve, review and revise":"Chat · lower API usage");
}
$("chat-mode").onclick=()=>setWorkspaceMode(false);
$("research-mode").onclick=()=>setWorkspaceMode(true);
$("quick-mode").onclick=()=>setWorkspaceMode(state.settings.generation_mode!=="advanced");
$("export-chat").onclick=()=>{
 if(activeBusy()||!state.messages.length)return;
 const title=state.chats.find(c=>c.id===state.active)?.title||"Vakeel AI conversation";
 const lines=["# "+title,"","Exported conversation · Legal information, not legal advice.",""];
 for(const m of state.messages){
  if(m.status==="generating")continue;
  lines.push("## "+(m.role==="user"?"You":"Vakeel AI"),"",m.content||m.error||"");
  if(m.sources?.length){lines.push("","### "+(m.answer_mode==="reference_only"?"Retrieved references (not verified conclusions)":"Sources"));
   for(const s of m.sources)lines.push("- "+s.id+" · "+s.name+(s.page?" · PDF page "+s.page:"")+(s.url?" · "+s.url:""));
  }
  if(m.error&&m.content)lines.push("","Error: "+m.error);
  lines.push("");
 }
 const url=URL.createObjectURL(new Blob([lines.join("\n")],{type:"text/markdown;charset=utf-8"})),link=el("a");
 link.href=url;link.download=(title.replace(/[^a-zA-Z0-9_-]+/g,"-").slice(0,65)||"vakeel-chat")+".md";
 document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);
 toast("Conversation export requested");
};
