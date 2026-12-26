const fs=require("fs"),vm=require("vm"),assert=require("assert"),path=require("path");
const script=fs.readFileSync(path.join(__dirname,"../cloud_ui/voice.js"),"utf8");
const events=[],nodes={},winEvents={};let captures=0,stopped=0,frames=0;
function node(id){return nodes[id]??=( {textContent:"",hidden:false,disabled:false,setAttribute(){},classList:{toggle(){}}});}
const state={settings:{language:"English"},key:"test-key",serverKey:false,messages:[],busy:false,active:null};
class AudioContext {
 constructor(){this.state="running";}
 resume(){return Promise.resolve();}
 close(){return Promise.resolve();}
 createAnalyser(){return {fftSize:512,getFloatTimeDomainData(arr){arr.fill(.04);}};}
 createMediaStreamSource(){return {connect(){}};}
}
class MediaRecorder {
 static isTypeSupported(){return true;}
 constructor(stream){this.state="inactive";this.mimeType="audio/webm";}
 start(){this.state="recording";}
 stop(){if(this.state!=="recording")return;this.state="inactive";this.ondataavailable?.({data:new Blob(["audio"],{type:"audio/webm"})});setTimeout(()=>this.onstop?.(),0);}
}
class FileReader {readAsDataURL(){this.result="data:audio/webm;base64,YXVkaW8=";setTimeout(()=>this.onload?.(),0);}}
class SpeechSynthesisUtterance {constructor(text){this.text=text;}}
const synth={getVoices:()=>[{lang:"en-IN"}],cancel(){},resume(){},speak(u){events.push("speak");u.onstart?.();setTimeout(()=>u.onend?.(),1);}};
const navigator={mediaDevices:{async getUserMedia(){captures++;events.push("mic"+captures);return {getTracks:()=>[{stop(){stopped++;}}]};}}};
const document={hidden:false,addEventListener(){}};
const window={AudioContext,MediaRecorder,SpeechSynthesisUtterance,speechSynthesis:synth,
 createVoiceDetector:()=>()=>++frames%2===0?"submit":"speech",addEventListener:(name,fn)=>winEvents[name]=fn};
const errors=[];
const context={window,navigator,document,state,MediaRecorder,AudioContext,SpeechSynthesisUtterance,FileReader,Blob,Float32Array,
 performance,console,setTimeout,clearTimeout,requestAnimationFrame:cb=>setTimeout(()=>cb(performance.now()+100),1),cancelAnimationFrame:clearTimeout,
 $:node,renderComposer(){},activeBusy:()=>false,showError:e=>errors.push(e),toast(){},openSettings(){},confirm:()=>true,
 async api(url){if(url==="/api/transcribe"){events.push("transcribe");return {text:"What is BNS?"};}return {};},
 async start(q){events.push("generate");assert.equal(q.question,"What is BNS?");state.messages=[{role:"assistant",status:"done",content:"Test answer."}];}};
vm.createContext(context);vm.runInContext(script,context);
(async()=>{
 const loop=nodes["voice-chat"].onclick();
 for(let i=0;i<100;i++){if(captures>=2)break;await new Promise(r=>setTimeout(r,10));}
 assert(captures>=2,"Listening should resume after speech");
 assert.deepEqual(events.slice(0,5),["mic1","transcribe","generate","speak","mic2"]);
 await nodes["voice-chat"].onclick();
 await loop;
 assert.equal(state.voiceMode,false);assert(stopped>=2);assert.equal(errors.length,0);
 console.log("PASS: voice activation → microphone → automatic transcription → generation → spoken reply → next turn → stop");
})().catch(e=>{console.error(e);process.exitCode=1;});
