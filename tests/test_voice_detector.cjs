const assert=require("assert");
const create=require("../cloud_ui/voice-detector.js");
function feed(detector,rms,count){let value;for(let i=0;i<count;i++)value=detector(rms,100);return value;}
let d=create();
assert.equal(feed(d,.002,10),"waiting");
assert.equal(feed(d,.055,6),"speech");
assert.equal(feed(d,.002,10),"speech");
assert.equal(feed(d,.002,5),"submit");
d=create();assert.equal(feed(d,.002,120),"idle");
d=create();assert.equal(feed(d,.003,8),"waiting");assert.equal(feed(d,.05,440),"speech");assert.equal(feed(d,.05,2),"submit");
d=create();assert.equal(feed(d,.08,1),"waiting");assert.equal(feed(d,.001,119),"idle");
console.log("PASS: initial silence, speech detection, pause-based auto submission, idle stop, maximum recording duration, brief noise rejection");
