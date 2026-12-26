/* Pure, testable turn-taking state with RMS speech detection. */
(function(root){
 "use strict";
 function createVoiceDetector({silenceMs=1500,idleMs=12000,maxMs=45000,minSpeechMs=260}={}){
   let speechMs=0,quietMs=0,totalMs=0,noiseFloor=.006,heard=false;
   return function step(rms,dt){
     dt=Math.max(0,Math.min(dt,250));totalMs+=dt;
     const threshold=Math.max(.012,Math.min(.055,noiseFloor*2.7));
     if(rms>=threshold){speechMs+=dt;quietMs=0;if(speechMs>=minSpeechMs)heard=true;}
     else {if(!heard){noiseFloor=.93*noiseFloor+.07*Math.min(rms,.035);speechMs=Math.max(0,speechMs-dt*.5);}quietMs+=dt;}
     if(heard&&quietMs>=silenceMs)return "submit";
     if(totalMs>=maxMs)return heard?"submit":"idle";
     if(!heard&&totalMs>=idleMs)return "idle";
     return heard?"speech":"waiting";
   };
 }
 if(typeof module==="object"&&module.exports)module.exports=createVoiceDetector;
 else root.createVoiceDetector=createVoiceDetector;
})(typeof window!=="undefined"?window:globalThis);
