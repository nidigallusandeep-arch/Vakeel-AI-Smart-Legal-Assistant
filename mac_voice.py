"""On-device macOS speech. Only enabled by the loopback-only desktop server.

No cloud call, no shell, no arbitrary executable, no retained audio files.
"""
from __future__ import annotations
import base64
import functools
from pathlib import Path
import platform
import re
import subprocess
import tempfile

SAY = Path("/usr/bin/say")
AFCONVERT = Path("/usr/bin/afconvert")

def available():
    return platform.system()=="Darwin" and SAY.is_file() and AFCONVERT.is_file()

@functools.lru_cache(maxsize=1)
def installed_voices():
    if not available():return ()
    try:
        result=subprocess.run([str(SAY),"-v","?"],capture_output=True,text=True,check=True,timeout=5)
        return tuple((match.group(1).strip(),match.group(2).lower().replace("_","-"))
                     for line in result.stdout.splitlines()
                     if (match:=re.match(r"^(.+?)\s+([a-z]{2,3}[_-][A-Z]{2})\s+#",line.strip())))
    except (OSError,subprocess.SubprocessError):return ()

def choose(voices,locale,gender):
    lang=locale.split("-")[0].lower()
    candidates=[p for p in voices if p[1].split("-")[0]==lang]
    if not candidates:return None
    preferences={"en":{"female":("rishi","samantha","karen","moira"),"male":("rishi","daniel","alex")},
                 "hi":{"female":("lekha",),"male":("lekha",)}}.get(lang,{}).get(gender,())
    def rank(p):
        name,code=p
        return (code==locale.lower(),next((len(preferences)-i for i,n in enumerate(preferences) if name.lower().startswith(n)),0))
    return max(candidates,key=rank)[0]

def synthesize_local(text,locale,gender="female",rate=.9):
    if not available():raise ValueError("Mac system voice is available only in local Mac mode.")
    if not isinstance(text,str) or not text.strip() or len(text)>1000 or locale not in ("en-IN","te-IN","hi-IN") or gender not in ("female","male") or rate not in (.8,.9,1.,1.1):
        raise ValueError("Invalid local speech request.")
    voice=choose(installed_voices(),locale,gender)
    if not voice:raise ValueError("No installed Mac voice for "+locale+". Add a matching voice in macOS Accessibility settings or select Gemini speech.")
    try:
        with tempfile.TemporaryDirectory(prefix="vakeel-speech-") as directory:
            root=Path(directory)
            src=root/"speech.txt";aiff=root/"speech.aiff";wav=root/"speech.wav"
            src.write_text(text,encoding="utf-8")
            subprocess.run([str(SAY),"-v",voice,"-r",str(round(175*rate)),"-f",str(src),"-o",str(aiff)],check=True,capture_output=True,timeout=20)
            subprocess.run([str(AFCONVERT),"-f","WAVE","-d","LEI16@22050",str(aiff),str(wav)],check=True,capture_output=True,timeout=8)
            if wav.stat().st_size>4*1024*1024:raise ValueError("Local speech exceeds the audio size limit.")
            audio=wav.read_bytes()
            if len(audio)<44 or not audio.startswith(b"RIFF") or audio[8:12]!=b"WAVE":raise ValueError("Mac did not return playable WAV audio.")
    except (OSError,subprocess.SubprocessError) as e:
        raise ValueError("Mac speech generation failed. Test an installed voice in System Settings.") from None
    return {"data":base64.b64encode(audio).decode("ascii"),"mime":"audio/wav"}
