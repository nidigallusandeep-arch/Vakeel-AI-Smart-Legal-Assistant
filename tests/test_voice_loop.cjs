const fs=require("fs"),vm=require("vm"),assert=require("assert"),path=require("path");
const script=fs.readFileSync(path.join(__dirname,"../cloud_ui/voice.js"),"utf8");
const events=[],nodes={},winEvents={};let hostedCalls=0,hostedPlayback=0,hostedFail=false,permit=true,lastSpeechRequest=null;let captures=0,stopped=0,frames=0;let playbackDelay=1,pendingSpeech=null;const spoken=[];let failGeneration=false;
function node(id){return nodes[id]??=( {textContent:"",hidden:false,disabled:false,setAttribute(){},classList:{toggle(){}}});}
const state={settings:{language:"English"},key:"test-key",serverKey:false,messages:[],busy:false,active:null};
class AudioContext {
 constructor(){this.state="running";}
 resume(){return Promise.resolve();}
 close(){return Promise.resolve();}
 decodeAudioData(){return Promise.resolve({duration:1});}
 createBufferSource(){return {buffer:null,connect(){},disconnect(){},start(){hostedPlayback++;this.timer=setTimeout(()=>this.onended?.(),playbackDelay);},stop(){clearTimeout(this.timer);}};}
 get destination(){return {}; }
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
const synth={getVoices:()=>[{lang:"en-IN"}],cancel(){if(pendingSpeech!==null){clearTimeout(pendingSpeech);pendingSpeech=null;}},resume(){},speak(u){events.push("speak");spoken.push(u.text);u.onstart?.();pendingSpeech=setTimeout(()=>{pendingSpeech=null;u.onend?.();},playbackDelay);}};
const navigator={mediaDevices:{async getUserMedia(){captures++;events.push("mic"+captures);return {getTracks:()=>[{stop(){stopped++;}}]};}}};
const document={hidden:false,addEventListener(){}};
const window={VakeelVoiceQuality:require("../cloud_ui/voice-quality.js"),AudioContext,MediaRecorder,SpeechSynthesisUtterance,speechSynthesis:synth,
 createVoiceDetector:()=>()=>++frames%2===0?"submit":"speech",addEventListener:(name,fn)=>winEvents[name]=fn};
const errors=[];
const context={window,navigator,document,state,MediaRecorder,AudioContext,SpeechSynthesisUtterance,FileReader,Blob,Float32Array,Uint8Array,atob,
 performance,console,URL,setTimeout,clearTimeout,requestAnimationFrame:cb=>setTimeout(()=>cb(performance.now()+100),1),cancelAnimationFrame:clearTimeout,
 $:node,renderComposer(){},activeBusy:()=>false,showError:e=>{if(e)errors.push(e);},toast(){},openSettings(){},confirm:()=>permit,
 async api(url,opts){if(url==="/api/speech"){hostedCalls++;lastSpeechRequest=JSON.parse(opts.body);assert.equal(lastSpeechRequest.consent,true);if(hostedFail)throw Error("Mock provider failure");return {data:"YXVkaW8=",mime:"audio/wav"};}if(url==="/api/transcribe"){events.push("transcribe");return {text:"What is BNS?"};}return {};},
 async start(q){events.push("generate");assert.equal(q.question,"What is BNS?");if(failGeneration)return null;state.messages=[{id:"answer-"+captures,role:"assistant",status:"done",content:"Test answer."}];return state.messages[0].id;}};
vm.createContext(context);vm.runInContext(script,context);
(async()=>{
 const loop=nodes["voice-chat"].onclick();
 for(let i=0;i<100;i++){if(captures>=2)break;await new Promise(r=>setTimeout(r,10));}
 assert(captures>=2,"Listening should resume after speech");
 assert.deepEqual(events.slice(0,6),["speak","mic1","transcribe","generate","speak","mic2"]);
 assert.match(spoken[0],/Welcome to Vakeel AI/);assert.equal(spoken[1],"Test answer.");
 await nodes["voice-chat"].onclick();
 await loop;
 assert.equal(state.voiceMode,false);assert(stopped>=2);assert.equal(errors.length,0);
 console.log("PASS: spoken greeting precedes microphone; auto transcription, generation, spoken reply, microphone restart, stop");
 // Manual message playback uses the same speech engine and never opens the mic.
 const before=captures;
 assert.equal(await vm.runInContext('readAloud("Read the answer aloud.")',context),true);
 assert.equal(spoken.at(-1),"Read the answer aloud.");assert.equal(captures,before);
 assert.equal(state.readingAloud,false);
 // Stop a manual replay while the utterance is still playing.
 playbackDelay=5000;
 const replay=vm.runInContext('readAloud("Long answer.")',context);
 assert.equal(nodes["voice-chat"].textContent,"Stop audio");
 await nodes["voice-chat"].onclick();
 assert.equal(await replay,false);assert.equal(state.readingAloud,false);assert.equal(captures,before);
 console.log("PASS: manual read aloud and stop audio");
 // Stop during greeting: the microphone must never start.
 const greet=nodes["voice-chat"].onclick();
 assert.equal(state.voiceMode,true);
 await nodes["voice-chat"].onclick();
 await greet;
 assert.equal(captures,before);assert.equal(state.voiceMode,false);
 console.log("PASS: stop during greeting prevents microphone activation");
 state.settings.language="Telugu";assert.match(vm.runInContext('voiceGreeting()',context),/నమస్కారం/);
 state.settings.language="Hindi";assert.match(vm.runInContext('voiceGreeting()',context),/नमस्ते/);
 state.settings.language="Telugu";playbackDelay=1;
 const missingVoice=await vm.runInContext('readAloud("తెలుగు")',context);
 assert.equal(missingVoice,false);assert.match(nodes["voice-status"].textContent,/No matching te-IN voice/);
 assert.equal(captures,before);
 console.log("PASS: language-specific greetings and unavailable-voice feedback");
 // If a new question fails, do not play the previous successful answer.
 state.settings.language="English";failGeneration=true;playbackDelay=1;
 const speechCount=spoken.length, previousCaptures=captures;
 await nodes["voice-chat"].onclick();
 assert.equal(spoken.length,speechCount+1,"Only the greeting, not a stale previous answer");
 assert.equal(captures,previousCaptures+1);assert.equal(state.voiceMode,false);
 assert.match(nodes["voice-status"].textContent,/No completed reply/);
 console.log("PASS: failed question never replays an old answer");
 failGeneration=false;state.settings.voice_engine="groq";
 assert.equal(await vm.runInContext('readAloud("Natural speech test.")',context),true);
 assert.equal(hostedCalls,1);assert.equal(hostedPlayback,1);
 permit=false;
 assert.equal(await vm.runInContext('readAloud("Do not send.")',context),false);
 assert.equal(hostedCalls,1);
 permit=true;hostedFail=true;
 assert.equal(await vm.runInContext('readAloud("Fallback test.")',context),true);
 assert.equal(hostedCalls,2);assert.equal(spoken.at(-1),"Fallback test.");
 console.log("PASS: hosted audio decoding/playback, explicit consent, and device fallback (simulated)");
 hostedFail=false;state.settings.voice_engine="azure";state.settings.language="Telugu";
 assert.equal(await vm.runInContext('readAloud("నమస్కారం.")',context),true);
 assert.equal(hostedCalls,3);assert.equal(hostedPlayback,2);
 console.log("PASS: hosted Telugu playback (simulated)");
 state.settings.voice_engine="gemini";state.settings.provider="gemini";
 assert.equal(await vm.runInContext('readAloud("నమస్కారం.")',context),true);
 assert.equal(hostedCalls,4);assert.equal(hostedPlayback,3);
 console.log("PASS: Gemini Telugu neural playback route (simulated)");
 // Browser-native WAV player: autoplay rejected, explicit Play completes.
 const player=node("voice-player");
 Object.assign(player,{play(){return Promise.reject(Error("NotAllowedError"));},pause(){},load(){},removeAttribute(){this.src="";}});
 state.settings.voice_engine="auto";state.settings.language="English";state.localVoice=true;permit=false;
 const localPlayback=vm.runInContext('readAloud("Local speech without a cloud key.")',context);
 for(let i=0;i<20&&!player.onplaying;i++)await new Promise(r=>setTimeout(r,5));
 assert.equal(lastSpeechRequest.provider,"mac");assert.equal(lastSpeechRequest.api_key,"");
 assert.equal(player.hidden,false);assert.match(nodes["voice-status"].textContent,/Press.*Play/);
 player.onplaying();player.onended();
 assert.equal(await localPlayback,true);assert.equal(player.hidden,true);assert.equal(state.readingAloud,false);
 console.log("PASS: local Mac route, no API key, native audio when autoplay is blocked (simulated)");
 // Stopping clears a pending native audio player without beginning microphone capture.
 const localStop=vm.runInContext('readAloud("Stop this audio.")',context);
 for(let i=0;i<20&&!player.onplaying;i++)await new Promise(r=>setTimeout(r,5));
 const micBefore=captures;
 await nodes["voice-chat"].onclick();
 assert.equal(await localStop,false);assert.equal(player.hidden,true);assert.equal(captures,micBefore);
 console.log("PASS: stop while native playback is awaiting a user gesture (simulated)");
})().catch(e=>{console.error(e);process.exitCode=1;});
