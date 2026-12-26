"""Bounded, explicitly enabled hosted speech output. No file persistence."""
from __future__ import annotations
import base64
import json
import re
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

MAX_AUDIO = 4 * 1024 * 1024
VOICES = {
    "te-IN": {"female":"te-IN-ShrutiNeural","male":"te-IN-MohanNeural"},
    "hi-IN": {"female":"hi-IN-SwaraNeural","male":"hi-IN-MadhurNeural"},
    "en-IN": {"female":"en-IN-NeerjaNeural","male":"en-IN-PrabhatNeural"},
}
GROQ_VOICES = {"female":"hannah","male":"troy"}

def synthesize(provider, text, locale, gender, rate, groq_key="", azure_key="", azure_region=""):
    if provider not in ("groq","azure") or locale not in VOICES or gender not in GROQ_VOICES:
        raise ValueError("Select a supported voice.")
    if rate not in (.8,.9,1.0,1.1):
        raise ValueError("Unsupported voice speed.")
    if not isinstance(text,str) or not text.strip() or len(text)>(180 if provider=="groq" else 1000):
        raise ValueError("Speech text is empty or exceeds the segment limit.")
    if provider=="groq":
        if locale!="en-IN":
            raise ValueError("Groq natural speech supports English only. Choose device voices or Azure for Telugu/Hindi.")
        if not groq_key:
            raise ValueError("Configure a Groq key for natural English speech.")
        payload={"model":"canopylabs/orpheus-v1-english","voice":GROQ_VOICES[gender],
                 "input":text,"response_format":"wav"}
        req=Request("https://api.groq.com/openai/v1/audio/speech",
            data=json.dumps(payload,ensure_ascii=False).encode("utf-8"),
            headers={"Authorization":"Bearer "+groq_key,"Content-Type":"application/json"},method="POST")
        mime="audio/wav"
    else:
        region=azure_region.strip().lower()
        if not azure_key or not re.fullmatch(r"[a-z0-9]{2,35}",region):
            raise ValueError("Azure Speech requires AZURE_SPEECH_KEY and AZURE_SPEECH_REGION in server secrets.")
        voice=VOICES[locale][gender]
        # Escape input so generated text never becomes executable SSML markup.
        ssml=(f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="{locale}">'
              f'<voice name="{voice}"><prosody rate="{round((rate-1)*100):+d}%">{escape(text)}</prosody></voice></speak>')
        req=Request(f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1",
            data=ssml.encode("utf-8"),headers={"Ocp-Apim-Subscription-Key":azure_key,
            "Content-Type":"application/ssml+xml","X-Microsoft-OutputFormat":"audio-24khz-96kbitrate-mono-mp3",
            "User-Agent":"VakeelAI"},method="POST")
        mime="audio/mpeg"
    with urlopen(req,timeout=25) as response:
        audio=response.read(MAX_AUDIO+1)
    if not audio or len(audio)>MAX_AUDIO:
        raise RuntimeError("Speech service returned an invalid audio size.")
    if mime=="audio/wav" and not (audio.startswith(b"RIFF") and audio[8:12]==b"WAVE"):
        raise RuntimeError("Speech service did not return WAV audio.")
    if mime=="audio/mpeg" and not (audio.startswith(b"ID3") or (len(audio)>=2 and audio[0]==255 and audio[1]&224==224)):
        raise RuntimeError("Speech service did not return MP3 audio.")
    return {"data":base64.b64encode(audio).decode("ascii"),"mime":mime}
