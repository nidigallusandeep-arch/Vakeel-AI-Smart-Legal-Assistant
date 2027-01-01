/* Consent-based, turn-by-turn voice mode. No listening while AI audio plays. */
"use strict";
state.voiceMode=false;state.voiceRecording=false;state.voiceWorking=false;state.readingAloud=false;
let voiceEpoch=0,recorder=null,voiceStream=null,voiceContext=null,frame=null,hardTimer=null,recordDiscard=false,speechFinish=null,speechCancel=false,manualBusy=false,playbackContext=null,playbackSource=null,previewPlaying=false,activePlayer=null,playerURL=null;
const mic=$("mic"),voiceButton=$("voice-chat"),voiceStatus=$("voice-status"),preview=$("voice-preview");
function voiceNote(text){voiceStatus.textContent=text;voiceStatus.hidden=!text;if(previewPlaying)$("voice-preview-status").textContent=text;}
function refreshVoice(){
 voiceButton.setAttribute("aria-pressed",String(state.voiceMode||state.readingAloud));
 voiceButton.textContent=state.voiceMode?"End voice chat":state.readingAloud?"Stop audio":"Voice chat";
 mic.classList.toggle("recording",state.voiceRecording);$("mic-label").hidden=!state.voiceRecording;
 mic.setAttribute("aria-label",state.voiceRecording?"Send recording":"Dictate voice question");
 preview.textContent=previewPlaying?"Stop preview":"Test voice";
 mic.disabled=state.readingAloud||state.voiceMode&&!state.voiceRecording||manualBusy&&!state.voiceRecording;
 renderComposer();
}
function closeMic(){
 if(frame!==null){cancelAnimationFrame(frame);frame=null;}
 if(hardTimer!==null){clearTimeout(hardTimer);hardTimer=null;}
 voiceStream?.getTracks().forEach(track=>track.stop());voiceStream=null;
 if(voiceContext){voiceContext.close().catch(()=>{});voiceContext=null;}
 state.voiceRecording=false;refreshVoice();
}
function stopRecording(discard=false){
 recordDiscard=discard;
 if(recorder?.state==="recording"){recorder.stop();}
 else closeMic();
}
function stopVoice(){
 const wasVoice=state.voiceMode||state.voiceWorking;
 voiceEpoch++;state.voiceMode=false;manualBusy=false;state.voiceWorking=false;state.readingAloud=false;
 stopRecording(true);speechCancel=true;
 if(window.speechSynthesis)window.speechSynthesis.cancel();
 if(speechFinish)speechFinish(false);
 closePlayback();previewPlaying=false;refreshVoice();voiceNote("");
 if(wasVoice&&state.busy){state.stopRequested=true;if(state.active)api("/api/chats/"+state.active+"/stop",{method:"POST",body:"{}"}).catch(()=>{});}
}
const quality=window.VakeelVoiceQuality;
function voiceConfig(settings=state.settings){
 const selected=["auto","mac","device","groq","azure","gemini"].includes(settings.voice_engine)?settings.voice_engine:"device";
 const engine=selected==="auto"?(state.localVoice?"mac":"device"):selected;
 const rate=[.8,.9,1,1.1].includes(Number(settings.voice_speed))?Number(settings.voice_speed):.9;
 return {engine,selected,rate,gender:settings.voice_gender==="male"?"male":"female",preferred:settings.device_voice||"",language:settings.language||"English"};
}
function voiceGreeting(config=voiceConfig()){
 const greetings={English:"Hello! Welcome to Vakeel AI. Ask your legal question when I finish speaking.",Telugu:"నమస్కారం! వకీల్ ఏఐకి స్వాగతం. భారతీయ చట్టాల గురించి మీ ప్రశ్న అడగండి.",Hindi:"नमस्ते! वकील एआई में आपका स्वागत है। भारतीय कानून के बारे में अपना सवाल पूछिए।"};
 return greetings[config.language]||greetings.English;
}
function readVoiceSettings(){
 return {voice_engine:$("voice-engine").value,voice_speed:Number($("voice-speed").value),voice_gender:$("voice-gender").value,device_voice:$("device-voice").value};
}
function updateVoiceOptions(preferred=$("device-voice").value){
 const list=$("device-voice");list.replaceChildren();
 const auto=document.createElement("option");auto.value="";auto.textContent="Automatic best match";list.append(auto);
 const language=$("language").value;
 const locales=language==="English + Telugu"?["en","te"]:[quality.selectedLocale(language).split("-")[0]];
 for(const v of (window.speechSynthesis?.getVoices()||[])){
  if(!locales.includes(String(v.lang).toLowerCase().split("-")[0]))continue;
  const option=document.createElement("option");option.value=v.voiceURI;option.textContent=v.name+" ("+v.lang+")";list.append(option);
 }
 list.value=[...list.options].some(o=>o.value===preferred)?preferred:"";
 const engine=$("voice-engine").value;
 $("voice-engine-note").textContent=engine==="auto"?(state.localVoice?"Automatic: local Mac speech first; no speech API key needed.":"Automatic: browser device voice. For Mac speech run python run_voice.py."):engine==="mac"?(state.localVoice?"Mac speech is available. Installed voices determine language quality.":"Mac speech requires the local voice launcher: python run_voice.py."):engine==="groq"?"Groq natural voices support English only and use their native speed. Telugu/Hindi use the matching device voice. Hosted speech may incur charges.":
 engine==="gemini"?"Gemini neural speech uses a Gemini key for Telugu, Hindi and English. Save settings before testing; usage may incur charges. Device voice is the fallback.":
 engine==="azure"?(state.azureVoice?"Azure Speech is configured. Neural voices support Telugu, Hindi and Indian English. Charges may apply.":"Azure needs AZURE_SPEECH_KEY and AZURE_SPEECH_REGION in server secrets; device voice is the fallback."):
 "Device voices use the browser or operating system. Select an enhanced or natural voice when available.";
}
function loadVoiceSettings(){
 const config=voiceConfig();
 $("voice-engine").value=config.selected;$("voice-speed").value=String(config.rate);$("voice-gender").value=config.gender;
 updateVoiceOptions(config.preferred);
}
$("voice-engine").onchange=()=>updateVoiceOptions();
$("language").onchange=()=>updateVoiceOptions();
window.speechSynthesis?.addEventListener?.("voiceschanged",()=>{if($("settings-dialog").open)updateVoiceOptions();});
function hostedConsent(config){
 if(config.engine==="device"||config.engine==="mac")return true;
 return confirm("Use "+(config.engine==="groq"?"Groq":config.engine==="gemini"?"Gemini":"Azure Speech")+" to generate spoken audio? The spoken answer text may be sent to that provider and usage may be charged. Do not share confidential information.");
}
function preparePlayback(config){
 if(config.engine==="device")return;
 try{
  const AC=window.AudioContext||window.webkitAudioContext;
  if(AC){if(!playbackContext||playbackContext.state==="closed")playbackContext=new AC();playbackContext.resume().catch(()=>{});}
 }catch{}
}
function closePlayback(){
 if(activePlayer){
  const player=activePlayer;activePlayer=null;
  try{player.pause();player.removeAttribute("src");player.load();}catch{}
  player.hidden=true;
 }
 if(playerURL){try{URL.revokeObjectURL(playerURL);}catch{}playerURL=null;}
 if(playbackSource){try{playbackSource.stop();}catch{}playbackSource=null;}
 if(playbackContext){try{playbackContext.close().catch(()=>{});}catch{}playbackContext=null;}
}
async function devicePart(part,config,epoch){
 const synth=window.speechSynthesis;
 if(!synth||!window.SpeechSynthesisUtterance){voiceNote("Device speech is unavailable in this browser.");return false;}
 let voices=synth.getVoices();
 if(!voices.length){await new Promise(resolve=>setTimeout(resolve,500));voices=synth.getVoices();}
 if(epoch!==voiceEpoch||speechCancel)return false;
 const voice=quality.chooseVoice(voices,part.locale,config.preferred);
 if(!voice&&part.locale!=="en-IN"){voiceNote("No matching "+part.locale+" voice installed. Choose Gemini or Azure neural voice, or install a device voice.");return false;}
 return new Promise(resolve=>{
  const utterance=new SpeechSynthesisUtterance(part.text);utterance.lang=part.locale;if(voice)utterance.voice=voice;
  utterance.rate=config.rate;utterance.pitch=1;utterance.volume=1;
  let done=false,timer,startTimer;
  const finish=ok=>{if(done)return;done=true;clearTimeout(timer);clearTimeout(startTimer);speechFinish=null;resolve(ok);};
  speechFinish=finish;utterance.onstart=()=>{clearTimeout(startTimer);voiceNote("Speaking · "+(voice?.name||part.locale));};
  utterance.onend=()=>finish(true);utterance.onerror=()=>{if(epoch===voiceEpoch&&!speechCancel)voiceNote("Device voice playback failed. Try another voice or check your sound settings.");finish(false);};
  startTimer=setTimeout(()=>{voiceNote("Device voice did not start. On Mac use local voice mode, or choose another installed voice.");synth.cancel();finish(false);},6000);
  timer=setTimeout(()=>{synth.cancel();finish(false);},90000);
  try{synth.speak(utterance);}catch{finish(false);}
 });
}
function nativePlay(raw,mime,epoch,engine){
 const player=$(previewPlaying?"voice-preview-player":"voice-player");
 if(!player||typeof player.play!=="function"||typeof URL==="undefined"||!URL.createObjectURL)return null;
 if(!["audio/wav","audio/mpeg"].includes(mime))throw Error("Unsupported audio reply format.");
 const url=URL.createObjectURL(new Blob([raw],{type:mime}));
 playerURL=url;activePlayer=player;player.hidden=false;player.src=url;
 return new Promise(resolve=>{
  let done=false,timer;
  const finish=ok=>{
   if(done)return;done=true;clearTimeout(timer);speechFinish=null;
   player.onended=player.onerror=player.onplaying=null;
   try{player.pause();player.removeAttribute("src");player.load();}catch{}
   player.hidden=true;if(activePlayer===player)activePlayer=null;
   if(playerURL===url)playerURL=null;
   URL.revokeObjectURL(url);resolve(ok);
  };
  speechFinish=finish;
  player.onended=()=>finish(true);
  player.onerror=()=>{voiceNote("Audio could not be played. Try another speech engine.");finish(false);};
  player.onplaying=()=>{clearTimeout(timer);voiceNote("Speaking · "+(engine==="mac"?"Mac system voice":engine==="gemini"?"Gemini neural":engine==="azure"?"Azure neural":"Groq natural"));timer=setTimeout(()=>finish(false),150000);};
  // User can click native Play directly if browser blocks programmatic playback.
  timer=setTimeout(()=>{voiceNote("Audio did not start. Click Listen and then press Play on the audio control.");finish(false);},30000);
  try{Promise.resolve(player.play()).catch(()=>{
   if(!done&&epoch===voiceEpoch)voiceNote("Audio is ready. Press ▶ Play on the audio control to continue.");
  });}catch{voiceNote("Audio is ready. Press ▶ Play on the audio control to continue.");}
 });
}
async function hostedPart(part,config,epoch){
 const ctx=playbackContext;
 voiceNote(config.engine==="mac"?"Preparing Mac voice…":"Preparing natural voice…");
 const result=await api("/api/speech",{method:"POST",body:JSON.stringify({provider:config.engine,text:part.text,locale:part.locale,gender:config.gender,rate:config.rate,api_key:config.engine==="mac"?"":state.providerKeys?.[config.engine]||(config.engine===(state.settings.provider||"groq")?state.key:""),consent:true})});
 if(epoch!==voiceEpoch||speechCancel)return false;
 const raw=Uint8Array.from(atob(result.data),c=>c.charCodeAt(0));
 const playerAttempt=nativePlay(raw,result.mime,epoch,config.engine);
 if(playerAttempt)return await playerAttempt;
 if(!ctx||typeof ctx.decodeAudioData!=="function")throw Error("Browser audio engine unavailable.");
 const buffer=await ctx.decodeAudioData(raw.buffer);
 if(epoch!==voiceEpoch||speechCancel)return false;
 let resumeTimer;
 try{await Promise.race([ctx.resume(),new Promise((_,reject)=>{resumeTimer=setTimeout(()=>reject(Error("Audio was blocked by the browser.")),3500);})]);}
 finally{clearTimeout(resumeTimer);}
 if(epoch!==voiceEpoch||speechCancel)return false;
 return new Promise(resolve=>{
  const source=ctx.createBufferSource();playbackSource=source;source.buffer=buffer;source.connect(ctx.destination);
  let done=false,timer;
  const finish=ok=>{if(done)return;done=true;clearTimeout(timer);speechFinish=null;if(playbackSource===source)playbackSource=null;source.disconnect();resolve(ok);};
  speechFinish=ok=>{try{source.stop();}catch{}finish(ok);};
  source.onended=()=>finish(true);
  timer=setTimeout(()=>{try{source.stop();}catch{}finish(false);},Math.min(120000,(buffer.duration+10)*1000));
  voiceNote("Speaking · "+(config.engine==="azure"?"Azure neural":config.engine==="gemini"?"Gemini neural":"Groq natural"));
  try{source.start();}catch{finish(false);}
 });
}
async function speak(text,epoch=voiceEpoch,config=voiceConfig()){
 speechCancel=false;window.speechSynthesis?.cancel();
 const max=config.engine==="groq"?180:config.engine==="mac"?520:["azure","gemini"].includes(config.engine)?800:240;
 const {parts,truncated}=quality.chunks(text,config.language,max,config.engine==="device"?12000:4500);
 if(!parts.length)return false;
 let fallback=false,usedDevice=false;
 for(const part of parts){
   if(epoch!==voiceEpoch||speechCancel)return false;
   let ok=false;
   const hosted=!fallback&&(config.engine==="mac"||config.engine==="azure"||config.engine==="gemini"||(config.engine==="groq"&&part.locale==="en-IN"));
   if(hosted){
    try{ok=await hostedPart(part,config,epoch);}catch(e){
     if(epoch!==voiceEpoch||speechCancel)return false;
     fallback=true;
     voiceNote("Speech service unavailable. Trying device voice. "+String(e.message||"").slice(0,150));
    }
    if(epoch!==voiceEpoch||speechCancel)return false;
    if(!ok&&!fallback){voiceNote("Audio playback stopped. Use Listen to retry.");return false;}
   }
   if(!hosted||fallback){
    usedDevice=true;
    if(fallback&&state.localVoice&&config.engine!=="mac"){
     try{if(await hostedPart(part,{...config,engine:"mac"},epoch))continue;}catch{}
     if(epoch!==voiceEpoch||speechCancel)return false;
    }
    // Split a long hosted segment when falling back to browser speech.
    const deviceParts=quality.chunks(part.text,part.locale==="te-IN"?"Telugu":part.locale==="hi-IN"?"Hindi":"English",240).parts;
    for(const dp of deviceParts){if(epoch!==voiceEpoch||speechCancel)return false;ok=await devicePart(dp,config,epoch);if(!ok)return false;}
   }
   if(!ok)return false;
 }
 const notice=truncated?"Voice playback limit reached; the full text remains in the conversation.":fallback?"Playback completed with an alternative voice.":config.engine!=="device"&&usedDevice?"Playback used a matching device voice for unsupported hosted language.":"";
 voiceNote(notice);return true;
}
async function readAloud(text,config=voiceConfig(),isPreview=false){
 if(state.voiceMode||state.voiceRecording||state.voiceWorking||activeBusy()){toast("End voice chat or generation before replaying a message.");return false;}
 if(state.readingAloud){stopVoice();}
 if(!hostedConsent(config))return false;
 showError("");voiceNote("Preparing to speak…");
 const epoch=++voiceEpoch;state.readingAloud=true;previewPlaying=isPreview;refreshVoice();preparePlayback(config);
 try{window.speechSynthesis?.resume();return await speak(text,epoch,config);}
 catch(e){if(epoch===voiceEpoch)voiceNote("Read aloud failed. Check audio settings.");return false;}
 finally{if(epoch===voiceEpoch){if(previewPlaying&&!$("voice-preview-status").textContent)$("voice-preview-status").textContent="Preview finished.";state.readingAloud=false;previewPlaying=false;closePlayback();refreshVoice();}}
}
preview.onclick=async()=>{
 if(previewPlaying){stopVoice();$("voice-preview-status").textContent="Preview stopped.";return;}
 const config=voiceConfig({...readVoiceSettings(),language:$("language").value});
 $("voice-preview-status").textContent="";
 await readAloud(voiceGreeting(config),config,true);
};
$("settings-dialog").addEventListener?.("close",()=>{if(previewPlaying)stopVoice();});
function canRecord(){
 if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder){showError("Microphone unavailable. Run python run_voice.py and open http://127.0.0.1:8501 in Chrome.");return false;}
 const policy=document.permissionsPolicy||document.featurePolicy;
 if(policy?.allowsFeature&&!policy.allowsFeature("microphone")){showError("Microphone is blocked by the embedded page. Stop Streamlit and run python run_voice.py. Allow microphone access from the browser address bar.");return false;}
 if(!state.key&&!state.serverKey){showError("Voice chat needs a Gemini or Groq API key for transcription. Add your own key in Settings or .env. Listen can use the Mac voice without a key.");openSettings();return false;}
 return true;
}
function captureQuestion(epoch){
 return new Promise(async resolve=>{
   if(epoch!==voiceEpoch||activeBusy())return resolve(null);
   let chunks=[],pcm=[],pcmRate=0,pcmStarted=false,recordStart=0;recordDiscard=false;let finished=false;
   const complete=value=>{if(finished)return;finished=true;resolve(value);};
   voiceNote("Requesting microphone permission…");
   try{
     const stream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true}});
     if(epoch!==voiceEpoch){stream.getTracks().forEach(t=>t.stop());return complete(null);}
     voiceStream=stream;
     const mime=["audio/webm;codecs=opus","audio/mp4","audio/ogg;codecs=opus"].find(t=>MediaRecorder.isTypeSupported?.(t));
     const localRecorder=mime?new MediaRecorder(stream,{mimeType:mime}):new MediaRecorder(stream);recorder=localRecorder;
     recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data);};
     recorder.onerror=()=>{closeMic();recorder=null;showError("Microphone recording failed.");complete(null);};
     recorder.onstop=()=>{
       const discard=recordDiscard||epoch!==voiceEpoch;
       closeMic();recorder=null;
       if(discard)return complete(null);
       let blob=new Blob(chunks,{type:localRecorder.mimeType||"audio/webm"});
       // Use captured PCM only if the audio processor started promptly. Otherwise
       // preserve the entire MediaRecorder recording, including opening words.
       if(pcmStarted&&pcmRate&&pcm.reduce((n,c)=>n+c.length,0)>pcmRate*.25){
        try{blob=new Blob([window.VakeelWavBytes(pcm,pcmRate)],{type:"audio/wav"});}catch{}
       }
       complete(blob.size?blob:null);
     };
     recordStart=performance.now();recorder.start(250);state.voiceRecording=true;refreshVoice();voiceNote("Listening… speak your question, then pause.");
     // Always bound recording even when Web Audio or the animation loop fails.
     hardTimer=setTimeout(()=>stopRecording(false),45000);
     const AC=window.AudioContext||window.webkitAudioContext;
     if(!AC){voiceNote("Automatic silence detection unavailable. Press Send when finished.");return;}
     try{
       voiceContext=new AC();await voiceContext.resume();
       if(epoch!==voiceEpoch||recorder!==localRecorder||localRecorder.state!=="recording")return;
       const analyser=voiceContext.createAnalyser();analyser.fftSize=512;
       const input=voiceContext.createMediaStreamSource(stream);input.connect(analyser);
       // Direct PCM reduces WebM/Opus incompatibility on Gemini. The node is
       // connected through zero gain; microphone input never echoes to speakers.
       if(window.VakeelWavBytes&&voiceContext.createScriptProcessor&&voiceContext.createGain){
        try{
         const processor=voiceContext.createScriptProcessor(4096,1,1),zero=voiceContext.createGain();
         zero.gain.value=0;pcmRate=voiceContext.sampleRate;
         processor.onaudioprocess=e=>{
          if(epoch!==voiceEpoch||localRecorder.state!=="recording")return;
          if(!pcm.length)pcmStarted=performance.now()-recordStart<750;
          pcm.push(new Float32Array(e.inputBuffer.getChannelData(0)));
         };
         input.connect(processor);processor.connect(zero);zero.connect(voiceContext.destination);
        }catch{}
       }
       const samples=new Float32Array(analyser.fftSize),step=window.createVoiceDetector();
       let previous=performance.now();
       const tick=now=>{
         if(epoch!==voiceEpoch||localRecorder.state!=="recording")return;
         analyser.getFloatTimeDomainData(samples);let squares=0;for(const x of samples)squares+=x*x;
         const status=step(Math.sqrt(squares/samples.length),now-previous);previous=now;
         if(status==="submit"){voiceNote("Speech ended. Sending…");stopRecording(false);return;}
         if(status==="idle"){voiceNote("No speech detected. Microphone stopped.");stopRecording(true);return;}
         if(status==="speech")voiceNote("Listening… pause when finished.");
         frame=requestAnimationFrame(tick);
       };
       frame=requestAnimationFrame(tick);
     }catch(e){voiceNote("Silence detection unavailable. Press Send when finished.");}
   }catch(e){closeMic();recorder=null;
     const why=e?.name==="NotFoundError"?"No microphone found. Connect or enable your microphone.":
       e?.name==="NotReadableError"?"Microphone is busy or disabled in macOS. Check System Settings → Privacy & Security → Microphone.":
       "Microphone denied or unavailable. Allow microphone access in the address bar and macOS System Settings. If embedded, run python run_voice.py.";
     showError(why);voiceNote(why);complete(null);}
 });
}
async function transcribe(blob,epoch){
 if(!blob||epoch!==voiceEpoch)return "";
 if(blob.size>8*1024*1024)throw Error("Recording exceeds 8 MB.");
 voiceNote("Transcribing your question…");
 if(!blob.type.includes("wav")&&window.VakeelWavBytes&&typeof blob.arrayBuffer==="function"){
  let ctx;
  try{
   const AC=window.AudioContext||window.webkitAudioContext;
   if(AC){
    ctx=new AC();
    const buffer=await ctx.decodeAudioData(await blob.arrayBuffer());
    if(buffer.duration<=46){
     const mono=new Float32Array(buffer.length);
     for(let i=0;i<buffer.numberOfChannels;i++){const channel=buffer.getChannelData(i);for(let j=0;j<mono.length;j++)mono[j]+=channel[j]/buffer.numberOfChannels;}
     blob=new Blob([window.VakeelWavBytes([mono],buffer.sampleRate)],{type:"audio/wav"});
    }
   }
  }catch{}finally{if(ctx)ctx.close().catch(()=>{});}
 }
 if(epoch!==voiceEpoch)return "";
 const data=await new Promise((resolve,reject)=>{const r=new FileReader();r.onload=()=>resolve(String(r.result).split(",")[1]);r.onerror=reject;r.readAsDataURL(blob);});
 if(epoch!==voiceEpoch)return "";
 const mime=blob.type;const extension=mime.includes("mp4")?"mp4":mime.includes("ogg")?"ogg":mime.includes("wav")?"wav":"webm";
 const result=await api("/api/transcribe",{method:"POST",body:JSON.stringify({data,extension,provider:state.settings.provider||"groq",consent:true,api_key:state.key,language:state.settings.language})});
 return epoch===voiceEpoch?String(result.text||"").trim():"";
}
async function voiceLoop(epoch,config=voiceConfig()){
 try{
  while(state.voiceMode&&epoch===voiceEpoch&&!document.hidden){
   const blob=await captureQuestion(epoch);
   if(!blob||epoch!==voiceEpoch)return;
   const text=await transcribe(blob,epoch);
   if(!text||epoch!==voiceEpoch){voiceNote("No speech was transcribed.");return;}
   voiceNote("Vakeel AI is thinking…");
   const answerId=await start({question:text.slice(0,4000),voice_mode:true});
   if(epoch!==voiceEpoch||!state.voiceMode)return;
   const answer=answerId?state.messages.find(m=>m.id===answerId):null;
   if(answer?.role!=="assistant"||answer.status!=="done"||!answer.content){voiceNote("No completed reply. Restart voice chat to try again.");return;}
   if(!await speak(answer.content,epoch,config))return;
   await new Promise(resolve=>setTimeout(resolve,350));
  }
 }catch(e){showError(e.message||"Voice conversation failed.");}
 finally{if(epoch===voiceEpoch){state.voiceMode=false;closeMic();closePlayback();refreshVoice();}}
}
voiceButton.onclick=async()=>{
 if(state.voiceMode||state.readingAloud){stopVoice();return;}
 if(activeBusy()||manualBusy||state.voiceRecording||!canRecord())return;
 const config=voiceConfig();
 if(!confirm("Start voice chat? Audio from your microphone will be sent to "+(state.settings.provider==="gemini"?"Gemini":"Groq")+" for transcription. Click End voice chat to stop. Do not share confidential information."))return;
 if(!hostedConsent(config))return;
 showError("");voiceNote("Starting voice chat…");
 const epoch=++voiceEpoch;state.voiceMode=true;speechCancel=false;refreshVoice();preparePlayback(config);
 // Establish speech permission during the user gesture on browsers that require it.
 if(window.speechSynthesis){try{window.speechSynthesis.resume();}catch{}}
 // Speak before requesting microphone access; never record the AI greeting.
 let greeted=false;
 try{greeted=await speak(voiceGreeting(config),epoch,config);}catch(e){if(epoch===voiceEpoch)voiceNote("Greeting audio unavailable.");}
 if(epoch!==voiceEpoch||!state.voiceMode)return;
 if(!greeted){showError("Greeting could not play. You can still speak; use Settings → Automatic or Mac voice to fix playback.");voiceNote("Greeting audio unavailable. You can still ask a question.");}
 await voiceLoop(epoch,config);
};
mic.onclick=async()=>{
 if(state.voiceRecording){voiceNote("Sending recording…");stopRecording(false);return;}
 if(state.voiceMode||state.readingAloud||activeBusy()||manualBusy||!canRecord())return;
 if(!confirm("Record and send your audio to "+(state.settings.provider==="gemini"?"Gemini":"Groq")+" for transcription?"))return;
 manualBusy=true;state.voiceWorking=true;const epoch=++voiceEpoch;refreshVoice();
 try{
   const blob=await captureQuestion(epoch);
   const text=await transcribe(blob,epoch);
   if(text&&epoch===voiceEpoch){voiceNote("Generating voice question response…");await start({question:text.slice(0,4000)});}
   else if(epoch===voiceEpoch)voiceNote("No speech detected.");
 }catch(e){showError(e.message||"Voice recording failed.");}
 finally{if(epoch===voiceEpoch){manualBusy=false;state.voiceWorking=false;closeMic();refreshVoice();}}
};
document.addEventListener("visibilitychange",()=>{if(document.hidden&&(state.voiceMode||state.voiceRecording||state.voiceWorking||state.readingAloud))stopVoice();});
window.addEventListener("pagehide",stopVoice);
refreshVoice();
