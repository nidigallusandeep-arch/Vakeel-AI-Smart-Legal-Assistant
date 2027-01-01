// Exercise the actual UI code against a lightweight DOM and fake workspace transport.
// This does not claim browser rendering, layout or real provider/audio verification.
const fs=require("fs"), path=require("path"), vm=require("vm"), assert=require("assert");
const root=path.join(__dirname,"../cloud_ui"), html=fs.readFileSync(path.join(root,"index.html"),"utf8");
const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);
assert.equal(new Set(ids).size,ids.length);
class Element {
  constructor(tag="div"){this.tagName=tag.toUpperCase();this.children=[];this.dataset={};this.style={};this.hidden=false;this.disabled=false;this.value="";this.open=false;this.textContent="";this.className="";this.attributes={};this.events={};this.scrollTop=0;this.scrollHeight=0;this.clientHeight=0;}
  get classList(){const self=this;return {contains:c=>self.className.split(" ").includes(c),add:c=>{if(!self.className.split(" ").includes(c))self.className+=(self.className?" ":"")+c;},remove:c=>{self.className=self.className.split(" ").filter(x=>x!==c).join(" ");},toggle:(c,force)=>{const b=force===undefined?!self.classList.contains(c):force;b?self.classList.add(c):self.classList.remove(c);return b;}};}
  append(...nodes){this.children.push(...nodes);}
  replaceChildren(...nodes){this.children=[];this.append(...nodes);}
  addEventListener(name,cb){this.events[name]=cb;}
  setAttribute(name,value){this.attributes[name]=value;}
  showModal(){this.open=true;}
  close(){this.open=false;}
  focus(){}
  select(){}
  click(){if(!this.disabled)return this.onclick?this.onclick():this.events.click?.();}
  querySelectorAll(selector){const result=[];for(const node of this.children){if(!(node instanceof Element))continue;if(selector==="button"&&node.tagName==="BUTTON"||selector[0]==="."&&node.classList.contains(selector.slice(1)))result.push(node);result.push(...node.querySelectorAll(selector));}return result;}
}
const nodes=new Map(ids.map(id=>[id,new Element()])), attrs=new Map();
const document={
  getElementById:id=>nodes.get(id)||null,
  documentElement:new Element("html"),
  body:new Element("body"),
  createElement:tag=>new Element(tag),createTextNode:text=>String(text),
  createDocumentFragment:()=>new Element("fragment"),
  addEventListener(){},querySelectorAll(selector){return [...nodes.values()].flatMap(n=>n.querySelectorAll(selector));},
};
const window={DSGPTStorage:{getItem:k=>attrs.get(k)||null,setItem:(k,v)=>attrs.set(k,v)},addEventListener(){}};
const context={window,document,console,FormData,URL,Blob,fetch:async()=>({ok:true,json:async()=>({chats:[],server_key:false,knowledge:{ready:true,documents:52,engine:"BM25",dataset:"Reference collection"}})}),
  matchMedia:()=>({matches:false}),requestAnimationFrame:fn=>{fn();return 1;},setInterval(){},setTimeout(){},clearTimeout(){},innerWidth:1280,confirm:()=>true,navigator:{},
  marked:require(path.join(root,"vendor/marked.umd.js"))};
vm.createContext(context);
vm.runInContext(fs.readFileSync(path.join(root,"app.js"),"utf8"),context);
(async()=>{
 await new Promise(r=>setImmediate(r));
 const el=id=>nodes.get(id),run=code=>vm.runInContext(code,context);
 run("renderComposer()");
 assert(el("workspace").classList.contains("home"));assert.equal(el("home-actions").hidden,false);
 assert.equal(el("topics").children.length,15);assert.equal(el("welcome-questions").children.length,3);
 el("topics-nav").click();assert(el("topics-dialog").open);
 el("close-topics").click();assert(!el("topics-dialog").open);
 el("browse-topics").click();assert(el("topics-dialog").open);
 run("start=async payload=>{globalThis.lastQuestion=payload.question;}");
 el("topics").children[1].click();
 assert(!el("topics-dialog").open);assert.equal(context.lastQuestion,"What are fundamental rights in India?");
 el("welcome-questions").children[1].click();assert.equal(context.lastQuestion,"What are my consumer rights in India?");
 el("quick-mode").click();assert.equal(el("quick-mode-label").textContent,"Advanced");
 el("quick-mode").click();assert.equal(el("quick-mode-label").textContent,"Fast");
 el("research-mode").click();assert.equal(run("state.settings.workspace_mode"),"research");assert.equal(run("state.settings.top_k"),6);
 el("chat-mode").click();assert.equal(run("state.settings.workspace_mode"),"chat");assert.equal(run("state.settings.top_k"),3);
 assert.equal(el("provider-chip").textContent,"Gemini");
 el("theme").click();assert.equal(document.documentElement.dataset.theme,"dark");
 el("theme").click();assert.equal(document.documentElement.dataset.theme,"light");
 run("state.messages=[{id:'u1',role:'user',content:'Test question',status:'done'}];renderMessages()");
 assert(!el("workspace").classList.contains("home"));assert(el("home-actions").hidden);assert(el("welcome").hidden);assert(!el("messages").hidden);
 el("scroll").scrollHeight=1000;el("scroll").clientHeight=400;el("scroll").scrollTop=0;
 run("updateJump()");assert(!el("jump-latest").hidden);el("jump-latest").click();assert(el("jump-latest").hidden);
 run("state.busy=true;renderComposer()");assert(!el("stop").hidden);assert(el("send").hidden);assert(el("quick-upload").disabled);
 run("state.busy=false;state.messages=[];renderMessages()");
 assert(el("workspace").classList.contains("home"));assert(el("messages").hidden);assert(el("stop").hidden);
 console.log("PASS: actual app.js home/chat transitions, mode toggle, themes, 15 topic actions, 3 suggestions, busy/send/stop controls and DOM bindings (simulated).");
})().catch(e=>{console.error(e);process.exitCode=1;});
