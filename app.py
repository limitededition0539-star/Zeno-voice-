from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, Response, PlainTextResponse
import edge_tts

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

PRESETS = {
    "m1": ("hi-IN-MadhurNeural", "+0Hz", "+4%"),
    "m2": ("hi-IN-MadhurNeural", "-3Hz", "+2%"),
    "m3": ("en-US-BrianMultilingualNeural", "+0Hz", "+0%"),
    "m4": ("en-US-AndrewMultilingualNeural", "+0Hz", "+0%"),
    "f1": ("hi-IN-SwaraNeural", "+0Hz", "+5%"),
    "f2": ("en-US-AvaMultilingualNeural", "+0Hz", "+0%"),
    "f3": ("en-US-EmmaMultilingualNeural", "+0Hz", "+0%"),
}

VOICES = {
    ("hi", "M"): PRESETS["m2"],
    ("hi", "F"): PRESETS["f1"],
    ("en", "M"): ("en-GB-RyanNeural", "-2Hz", "+0%"),
    ("en", "F"): ("en-IN-NeerjaNeural", "+0Hz", "+0%"),
}

HTML = """<!doctype html>
<html lang="hi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Zeno Voice Studio</title>
<style>
body{background:#0f172a;color:#fff;font-family:sans-serif;text-align:center;padding:20px 14px;margin:0}
h2{margin:8px 0 6px}
h3{margin:18px 0 8px;color:#94a3b8;font-size:15px}
textarea{width:94%;max-width:360px;height:68px;border-radius:10px;border:1px solid #334155;background:#1e293b;color:#fff;padding:10px;font-size:15px}
button{width:94%;max-width:360px;padding:13px;margin:6px auto;display:block;font-size:15px;font-weight:600;border:0;border-radius:10px;color:#fff;cursor:pointer}
.m{background:#2563eb}
.f{background:#db2777}
#st{margin:12px;color:#38bdf8;font-size:14px;min-height:20px}
audio{width:94%;max-width:360px;margin-top:8px}
</style>
</head>
<body>
<h2>ज़ेनो आवाज़ जाँच केंद्र</h2>
<textarea id="txt">नमस्ते दोस्त, मैं ज़ेनो हूँ। बताओ, आज हम किस काम से शुरुआत करें? सारे सिस्टम बिल्कुल तैयार हैं।</textarea>
<div id="st">नीचे किसी भी आवाज़ पर टैप करके सुनें</div>
<audio id="au" controls></audio>

<h3>पुरुष आवाज़ें (जार्विस विकल्प)</h3>
<button class="m" onclick="go('m1')">1. मधुर — स्वाभाविक (सामान्य पिच)</button>
<button class="m" onclick="go('m2')">2. मधुर — हल्की भारी (जार्विस टच)</button>
<button class="m" onclick="go('m3')">3. ब्रायन — नई न्यूरल (गहरी व शांत)</button>
<button class="m" onclick="go('m4')">4. एंड्रयू — नई न्यूरल (बेहद इंसानी)</button>

<h3>महिला आवाज़ें</h3>
<button class="f" onclick="go('f1')">5. स्वरा — स्वाभाविक हिंदी</button>
<button class="f" onclick="go('f2')">6. एवा — नई न्यूरल (बेहद स्वाभाविक)</button>
<button class="f" onclick="go('f3')">7. एम्मा — नई न्यूरल (मधुर व स्पष्ट)</button>

<script>
async function go(p){
  const st = document.getElementById('st');
  const au = document.getElementById('au');
  const t = document.getElementById('txt').value.trim();
  st.textContent = 'आवाज़ तैयार हो रही है...';
  try{
    const r = await fetch('/tts?preset='+p+'&text='+encodeURIComponent(t));
    if(!r.ok){ st.textContent = 'त्रुटि: ' + await r.text(); return; }
    const b = await r.blob();
    au.src = URL.createObjectURL(b);
    try{
      await au.play();
      st.textContent = 'आवाज़ चल रही है!';
    }catch(_){
      st.textContent = 'आवाज़ तैयार है — ऊपर प्ले (▶) बटन दबाएँ।';
    }
  }catch(e){
    st.textContent = 'त्रुटि: ' + e.message;
  }
}
</script>
</body>
</html>"""

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML

@app.get("/tts")
async def tts(text: str = "", lang: str = "hi", tone: str = "M", preset: str = ""):
    t = text.strip()[:600]
    if not t:
        return PlainTextResponse("Zeno Voice Ready")
    v, pitch, rate = PRESETS.get(preset) or VOICES.get((lang, tone), VOICES[("hi", "M")])
    try:
        com = edge_tts.Communicate(t, voice=v, pitch=pitch, rate=rate)
        data = bytearray()
        async for chunk in com.stream():
            if chunk["type"] == "audio":
                data.extend(chunk["data"])
        if not data:
            return PlainTextResponse("आवाज़ नहीं मिली, दूसरा विकल्प आज़माएँ।", status_code=500)
        return Response(content=bytes(data), media_type="audio/mpeg")
    except Exception as e:
        return PlainTextResponse(f"Error: {e}", status_code=500)
        
