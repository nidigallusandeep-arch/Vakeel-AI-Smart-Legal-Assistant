/* Speech-only formatting and locale-aware selection; no change to the visible answer. */
(function(root){
 "use strict";
 function cleanSpeech(input){
   return String(input||"").normalize("NFC")
    .replace(/```[\s\S]*?```/g," ")
    .replace(/!\[([^\]]*)\]\([^)]*\)/g,"$1 ")
    .replace(/\[([^\]]+)\]\([^)]*\)/g,"$1")
    .replace(/\[\[?S\d+\]?\]/gi,"")
    .replace(/\[(?:whisper|cheerful|dramatic|professionally|authoritatively|laugh|laughing|sad|angry|excited)\]/gi,"")
    .replace(/https?:\/\/[^\s)]+/g," ")
    .replace(/^\s*\|?\s*:?-{2,}:?(?:\s*\|\s*:?-{2,}:?)+\s*\|?\s*$/gm,"")
    .replace(/^\s*(?:#{1,6}\s+|[-*+]\s+|>\s+)/gm,"")
    .replace(/[|]+/g,". ").replace(/[\x60*_#]/g,"")
    .replace(/<\/?[a-z][^>]*>/gi," ")
    .replace(/\n+/g,". ").replace(/\s+/g," ").replace(/(?:\.\s*){2,}/g,". ").replace(/\s+([.!?।])/g,"$1").trim();
 }
 function selectedLocale(language){return language==="Telugu"?"te-IN":language==="Hindi"?"hi-IN":"en-IN";}
 function localeFor(text,language){
   if(/[\u0C00-\u0C7F]/u.test(text))return "te-IN";
   if(/[\u0900-\u097F]/u.test(text))return "hi-IN";
   return language==="English + Telugu"?"en-IN":selectedLocale(language);
 }
 function chunks(input,language,max=180,total=6000){
   const all=cleanSpeech(input),truncated=all.length>total;
   const text=all.slice(0,total).replace(/\s+\S*$/u,truncated?"":"$&").trim();
   const result=[];
   let sentences;
   if(typeof Intl!=="undefined"&&Intl.Segmenter){
     sentences=[...new Intl.Segmenter(selectedLocale(language),{granularity:"sentence"}).segment(text)].map(x=>x.segment.trim());
   }else sentences=text.split(/(?<=[.!?।])\s+/u);
   for(let sentence of sentences){
     const locale=localeFor(sentence,language);
     while(sentence.length>max){
       let cut=sentence.lastIndexOf(" ",max);
       if(cut<Math.floor(max/2))cut=max;
       // Do not split inside a grapheme cluster if an unusually long token has no spaces.
       if(typeof Intl!=="undefined"&&Intl.Segmenter&&cut===max){
         const segments=[...new Intl.Segmenter(locale,{granularity:"grapheme"}).segment(sentence)];
         const safe=segments.map(x=>x.index+x.segment.length).filter(n=>n<=max);
         if(safe.length)cut=safe.at(-1);
       }
       result.push({text:sentence.slice(0,cut).trim(),locale});sentence=sentence.slice(cut).trim();
     }
     if(sentence)result.push({text:sentence,locale});
   }
   // Merge adjacent same-language sentences to reduce hosted latency.
   const merged=[];
   for(const part of result){
     const last=merged.at(-1);
     if(last&&last.locale===part.locale&&last.text.length+part.text.length+1<=max)last.text+=" "+part.text;
     else if(part.text)merged.push({...part});
   }
   return {parts:merged,truncated};
 }
 function chooseVoice(voices,locale,preferred=""){
   const compatible=voices.filter(v=>String(v.lang||"").toLowerCase().split("-")[0]===locale.toLowerCase().split("-")[0]);
   const requested=compatible.find(v=>v.voiceURI===preferred);
   if(requested)return requested;
   const score=v=>(String(v.lang).toLowerCase()===locale.toLowerCase()?10:0)+(/premium|enhanced|neural|natural|online/i.test(v.name||"")?8:0)+(v.default?1:0);
   return compatible.slice().sort((a,b)=>score(b)-score(a))[0]||null;
 }
 const api={cleanSpeech,chunks,chooseVoice,selectedLocale,localeFor};
 if(typeof module==="object"&&module.exports)module.exports=api;
 else root.VakeelVoiceQuality=api;
})(typeof window!=="undefined"?window:globalThis);
