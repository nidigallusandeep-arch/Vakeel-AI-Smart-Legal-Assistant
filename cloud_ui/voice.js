/* Consent-based, turn-by-turn voice mode. No listening while AI audio plays. */
"use strict";
state.voiceMode=false;state.voiceRecording=false;state.voiceWorking=false;state.readingAloud=false;
let voiceEpoch=0,recorder=null,voiceStream=null,voiceContext=null,frame=null,hardTimer=null,recordDiscard=false,speechFinish=null,speechCancel=false,manualBusy=false;
const mic=$("mic"),voiceButton=$("voice-chat"),voiceStatus=$("voice-status");
function voiceNote(text){voiceStatus.textContent=text;voiceStatus.hidden=!text;}
function refreshVoice(){
 voiceButton.setAttribute("aria-pressed",String(state.voiceMode||state.readingAloud));
 voiceButton.textContent=state.voiceMode?"End voice chat":state.readingAloud?"Stop audio":"Voice chat";
 mic.classList.toggle("recording",state.voiceRecording);mic.textContent=state.voiceRecording?"■ Send":"🎙";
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
 refreshVoice();voiceNote("");
 if(wasVoice&&state.busy){state.stopRequested=true;if(state.active)api("/api/chats/"+state.active+"/stop",{method:"POST",body:"{}"}).catch(()=>{});}
}
function speechLanguage(){return state.settings.language==="Telugu"?"te-IN":state.settings.language==="Hindi"?"hi-IN":"en-IN";}
function voiceGreeting(){
 const greetings={English:"Hello! Welcome to Vakeel AI. I can help you understand Indian law. Ask your question when I finish speaking.",Telugu:"నమస్కారం! వకీల్ ఏఐకి స్వాగతం. భారతీయ చట్టాల గురించి మీ ప్రశ్న అడగండి.",Hindi:"नमस्ते! वकील एआई में आपका स्वागत है। भारतीय कानून के बारे में अपना सवाल पूछिए।"};
 return greetings[state.settings.language]||greetings.English;
}
function speechParts(input){
 const text=String(input).replace(/\[S\d+\]/g,"").replace(/https?:\/\/\S+/g,"").replace(/[*#`]/g,"").replace(/\s+/g," ").trim().slice(0,12000);
 const parts=[];let rest=text;
 while(rest.length){let end=Math.min(rest.length,200);if(end<rest.length){const cut=rest.lastIndexOf(" ",end);if(cut>40)end=cut;}parts.push(rest.slice(0,end).trim());rest=rest.slice(end).trim();}
 return parts;
}
async function speak(text,epoch=voiceEpoch){
 const synth=window.speechSynthesis;
 if(!synth||!window.SpeechSynthesisUtterance){voiceNote("Read aloud is unavailable in this browser.");return false;}
 speechCancel=false;synth.cancel();
 const lang=speechLanguage();let voices=synth.getVoices();
 if(!voices.length){await new Promise(resolve=>setTimeout(resolve,500));voices=synth.getVoices();}
 if(epoch!==voiceEpoch||speechCancel)return false;
 const voice=voices.find(v=>v.lang.toLowerCase()===lang.toLowerCase())||voices.find(v=>v.lang.toLowerCase().split("-")[0]===lang.split("-")[0]);
 if(!voice&&lang!=="en-IN"){voiceNote("No matching voice is installed for "+state.settings.language+". Choose English or install a matching browser/OS voice.");return false;}
 const parts=speechParts(text);if(!parts.length)return false;
 for(const part of parts){
   if(epoch!==voiceEpoch||speechCancel)return false;
   const ok=await new Promise(resolve=>{
     const utterance=new SpeechSynthesisUtterance(part);utterance.lang=lang;if(voice)utterance.voice=voice;utterance.rate=.98;
     let done=false;let timer;
     const finish=ok=>{if(done)return;done=true;clearTimeout(timer);speechFinish=null;resolve(ok);};
     speechFinish=finish;
     utterance.onstart=()=>voiceNote("Vakeel AI is speaking…");
     utterance.onend=()=>finish(true);
     utterance.onerror=()=>finish(false);
     timer=setTimeout(()=>{synth.cancel();finish(false);},45000);
     try{synth.speak(utterance);}catch{finish(false);}
   });
   if(!ok){if(epoch===voiceEpoch)voiceNote("Audio playback was blocked or unavailable. Check your browser and voice settings, or use Listen on the response.");return false;}
 }
 voiceNote("");return true;
}
async function readAloud(text){
 if(state.voiceMode||state.voiceRecording||state.voiceWorking||activeBusy()){toast("End voice chat or generation before replaying a message.");return false;}
 if(state.readingAloud){stopVoice();}
 const epoch=++voiceEpoch;state.readingAloud=true;refreshVoice();
 try{window.speechSynthesis?.resume();return await speak(text,epoch);}
 catch(e){if(epoch===voiceEpoch)voiceNote("Read aloud failed. Check your audio settings.");return false;}
 finally{if(epoch===voiceEpoch){state.readingAloud=false;refreshVoice();}}
}
function canRecord(){
 if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder){showError("Microphone unavailable. Try Chrome with HTTPS or the included native_app.py.");return false;}
 if(!state.key&&!state.serverKey){openSettings();toast("Configure a Groq API key first.");return false;}
 return true;
}
function captureQuestion(epoch){
 return new Promise(async resolve=>{
   if(epoch!==voiceEpoch||activeBusy())return resolve(null);
   let chunks=[];recordDiscard=false;let finished=false;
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
       const blob=new Blob(chunks,{type:localRecorder.mimeType||"audio/webm"});
       complete(blob.size?blob:null);
     };
     recorder.start(250);state.voiceRecording=true;refreshVoice();voiceNote("Listening… speak your question, then pause.");
     // Always bound recording even when Web Audio or the animation loop fails.
     hardTimer=setTimeout(()=>stopRecording(false),45000);
     const AC=window.AudioContext||window.webkitAudioContext;
     if(!AC){voiceNote("Automatic silence detection unavailable. Press Send when finished.");return;}
     try{
       voiceContext=new AC();await voiceContext.resume();
       if(epoch!==voiceEpoch||recorder!==localRecorder||localRecorder.state!=="recording")return;
       const analyser=voiceContext.createAnalyser();analyser.fftSize=512;
       voiceContext.createMediaStreamSource(stream).connect(analyser);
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
   }catch(e){closeMic();recorder=null;showError("Microphone permission denied or unavailable. Allow microphone access, or use native_app.py.");complete(null);}
 });
}
async function transcribe(blob,epoch){
 if(!blob||epoch!==voiceEpoch)return "";
 if(blob.size>8*1024*1024)throw Error("Recording exceeds 8 MB.");
 voiceNote("Transcribing your question…");
 const data=await new Promise((resolve,reject)=>{const r=new FileReader();r.onload=()=>resolve(String(r.result).split(",")[1]);r.onerror=reject;r.readAsDataURL(blob);});
 if(epoch!==voiceEpoch)return "";
 const mime=blob.type;const extension=mime.includes("mp4")?"mp4":mime.includes("ogg")?"ogg":mime.includes("wav")?"wav":"webm";
 const result=await api("/api/transcribe",{method:"POST",body:JSON.stringify({data,extension,consent:true,api_key:state.key,language:state.settings.language})});
 return epoch===voiceEpoch?String(result.text||"").trim():"";
}
async function voiceLoop(epoch){
 try{
  while(state.voiceMode&&epoch===voiceEpoch&&!document.hidden){
   const blob=await captureQuestion(epoch);
   if(!blob||epoch!==voiceEpoch)return;
   const text=await transcribe(blob,epoch);
   if(!text||epoch!==voiceEpoch){voiceNote("No speech was transcribed.");return;}
   voiceNote("Vakeel AI is thinking…");
   const answerId=await start({question:text.slice(0,4000)});
   if(epoch!==voiceEpoch||!state.voiceMode)return;
   const answer=answerId?state.messages.find(m=>m.id===answerId):null;
   if(answer?.role!=="assistant"||answer.status!=="done"||!answer.content){voiceNote("No completed reply. Restart voice chat to try again.");return;}
   if(!await speak(answer.content,epoch))return;
   await new Promise(resolve=>setTimeout(resolve,350));
  }
 }catch(e){showError(e.message||"Voice conversation failed.");}
 finally{if(epoch===voiceEpoch){state.voiceMode=false;closeMic();refreshVoice();}}
}
voiceButton.onclick=async()=>{
 if(state.voiceMode||state.readingAloud){stopVoice();return;}
 if(activeBusy()||manualBusy||state.voiceRecording||!canRecord())return;
 if(!confirm("Start voice chat? Your microphone will record only during your turns and audio will be sent to Groq for transcription. Click End voice chat to stop. Do not share confidential information."))return;
 const epoch=++voiceEpoch;state.voiceMode=true;speechCancel=false;refreshVoice();
 // Establish speech permission during the user gesture on browsers that require it.
 if(window.speechSynthesis){try{window.speechSynthesis.resume();}catch{}}
 // Speak before requesting microphone access; never record the AI greeting.
 let greeted=false;
 try{greeted=await speak(voiceGreeting(),epoch);}catch(e){if(epoch===voiceEpoch)voiceNote("Greeting audio unavailable.");}
 if(epoch!==voiceEpoch||!state.voiceMode)return;
 if(!greeted){voiceNote("Greeting audio unavailable. Check the selected browser voice. You can still ask a question.");}
 await voiceLoop(epoch);
};
mic.onclick=async()=>{
 if(state.voiceRecording){voiceNote("Sending recording…");stopRecording(false);return;}
 if(state.voiceMode||state.readingAloud||activeBusy()||manualBusy||!canRecord())return;
 if(!confirm("Record and send your audio to Groq for transcription?"))return;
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
