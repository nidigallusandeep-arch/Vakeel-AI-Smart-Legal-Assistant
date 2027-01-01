/* Convert browser PCM to portable mono 16 kHz WAV for speech recognition. */
(function(root){
 "use strict";
 function wavBytes(chunks,sourceRate){
  if(!Number.isFinite(sourceRate)||sourceRate<8000||sourceRate>192000)throw Error("Unsupported audio sample rate.");
  const length=chunks.reduce((n,c)=>n+c.length,0);
  if(!length||length>sourceRate*46)throw Error("Invalid PCM length.");
  const samples=new Float32Array(length);
  let at=0;for(const chunk of chunks){samples.set(chunk,at);at+=chunk.length;}
  const rate=16000,ratio=sourceRate/rate,count=Math.max(1,Math.floor(length/ratio));
  const bytes=new Uint8Array(44+count*2),dv=new DataView(bytes.buffer);
  const ascii=(i,value)=>{for(let n=0;n<value.length;n++)bytes[i+n]=value.charCodeAt(n);};
  ascii(0,"RIFF");dv.setUint32(4,bytes.length-8,true);ascii(8,"WAVE");ascii(12,"fmt ");dv.setUint32(16,16,true);
  dv.setUint16(20,1,true);dv.setUint16(22,1,true);dv.setUint32(24,rate,true);dv.setUint32(28,rate*2,true);
  dv.setUint16(32,2,true);dv.setUint16(34,16,true);ascii(36,"data");dv.setUint32(40,count*2,true);
  for(let n=0;n<count;n++){
   const start=Math.min(length-1,Math.floor(n*ratio)),end=Math.min(length,Math.max(start+1,Math.floor((n+1)*ratio)));
   let sum=0;for(let j=start;j<end;j++)sum+=Number.isFinite(samples[j])?samples[j]:0;
   const value=Math.max(-1,Math.min(1,sum/(end-start)));
   dv.setInt16(44+n*2,Math.round(value*(value<0?32768:32767)),true);
  }
  return bytes;
 }
 if(typeof module==="object"&&module.exports)module.exports=wavBytes;
 else root.VakeelWavBytes=wavBytes;
})(typeof window!=="undefined"?window:globalThis);
