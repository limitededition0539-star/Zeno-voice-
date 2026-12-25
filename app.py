import re
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, Response, PlainTextResponse
import edge_tts

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# शून्य या न्यूनतम पिच बदलाव ताकि आवाज़ का असली इंसानी लहजा बना रहे
PRESETS = {
    "m_deep": ("hi-IN-MadhurNeural", "-2Hz", "-2%"),
    "m_natural": ("hi-IN-MadhurNeural", "+0Hz", "+2%"),
    "m_story": ("en-US-BrianMultilingualNeural", "+0Hz", "-2%"),
    "m_friend": ("en-US-AndrewMultilingualNeural", "+0Hz", "+0%"),
    "f_warm": ("hi-IN-SwaraNeural", "-1Hz", "-2%"),
    "f_natural": ("hi-IN-SwaraNeural", "+0Hz", "+2%"),
    "f_expressive": ("en-US-AvaMultilingualNeural", "+0Hz", "+0%"),
    "f_soft": ("en-US-EmmaMultilingualNeural", "+0Hz", "+0%"),
}

VOICES = {
    ("hi", "M"): PRESETS["m_deep"],
    ("hi", "F"): PRESETS["f_warm"],
    ("en", "M"): ("en-US-BrianMultilingualNeural", "+0Hz", "-2%"),
    ("en", "F"): ("en-US-AvaMultilingualNeural", "+0Hz", "+0%"),
}

def humanize_text(text: str) -> str:
    t = " ".join(text.strip().split())
    if not t:
        return ""
    t = re.sub(
        r"(^|\s)(और भाई|अरे भाई|अरे यार|सुनो|अच्छा|देखो|हाँ|नहीं|वैसे)\s+(?![,।?!])",
        r"\1\2, ",
        t,
    )
    t = re.sub(r"\s+([,।?!])", r"\1", t)
    t = re.sub(r"([?।!])([^\s])", r"\1 \2", t)
    if t[-1] not in "।.?!":
        t += "।" if re.search(r"[\u0900-\u097F]", t) else "."
    return t[:600]

HTML = """<!doctype html>
<html lang="hi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ज़ेनो इंसानी आवाज़ स्टूडियो</title>
<style>
body{background:#0b1120;color:#f8fafc;font-family:sans-serif;text-align:center;padding:18px 14px;margin:0}
h2{margin:6px 0 4px;font-size:21px}
p.sub{margin:0 0 12px;color:#94a3b8;font-size:13px}
h3{margin:16px 0 8px;color:#cbd5e1;font-size:15px}
textarea{width:94%;max-width:380px;height:78px;border-radius:12px;border:1px solid #334155;background:#1e293b;color:#fff;padding:10px;font-size:15px;line-height:1.45}
.opt{width:94%;max-width:380px;margin:10px auto;padding:10px 12px;background:#1e293b;border-radius:10px;display:flex;align-items:center;justify-content:space-between;font-size:14px}
button{width:94%;max-width:380px;padding:13px;margin:6px auto;display:block;font-size:15px;font-weight:600;border:0;border-radius:11px;color:#fff;cursor:pointer}
.m{background:#2563eb}
.m2{background:#1d4ed8}
.f{background:#db2777}
.f2{background:#be185d}
#st{margin:10px;color:#38bdf8;font-size:14px;min-height:20px}
audio{width:94%;max-width:380px;margin-top:6px}
</style>
</head>
<body>
<h2>ज़ेनो — इंसानी आवाज़ जाँच केंद्र</h2>
<p class="sub">पूरी तरह निःशुल्क — बिना किसी एपीआई कुंजी के</p>
<textarea id="txt">और भाई, कैसा है? क्या हालचाल है? क्या चल रहा है?</textarea>

<label class="opt">
  <span>स्टूडियो वार्म फ़िल्टर (मशीनीपन घटाए)</span>
  <input id="warm" type="checkbox" checked style="width:18px;height:18px">
</label>

<div id="st">नीचे किसी भी आवाज़ पर टैप करें</div>
<audio id="au" controls></audio>

<h3>पुरुष आवाज़ें (इंसानी लहजा)</h3>
<button class="m2" onclick="go('m_deep')">1. मधुर — गहरा व स्वाभाविक (विराज जैसा अंदाज़)</button>
<button class="m" onclick="go('m_natural')">2. मधुर — सामान्य बातचीत वाला अंदाज़</button>
<button class="m" onclick="go('m_story')">3. ब्रायन — शांत व गंभीर कहानीकार</button>
<button class="m" onclick="go('m_friend')">4. एंड्रयू — दोस्ताना इंसानी लहजा</button>

<h3>महिला आवाज़ें (इंसानी लहजा)</h3>
<button class="f2" onclick="go('f_warm')">5. स्वरा — मधुर व स्वाभाविक बातचीत</button>
<button class="f" onclick="go('f_natural')">6. स्वरा — स्पष्ट और सामान्य</button>
<button class="f" onclick="go('f_expressive')">7. एवा — भावपूर्ण इंसानी लहजा</button>
<button class="f" onclick="go('f_soft')">8. एम्मा — कोमल और शांत</button>

<script>
let ctx, low, mid, high;
function setupWarmth(au){
  if(ctx) return;
  const AC = window.AudioContext || window.webkitAudioContext;
  if(!AC) return;
  ctx = new AC();
  const src = ctx.createMediaElementSource(au);
  low = ctx.createBiquadFilter();
  low.type = 'lowshelf';
  low.frequency.value = 150;
  mid = ctx.createBiquadFilter();
  mid.type = 'peaking';
  mid.frequency.value = 3400;
  mid.Q.value = 1.2;
  high = ctx.createBiquadFilter();
  high.type = 'lowpass';
  high.frequency.value = 9000;
  const comp = ctx.createDynamicsCompressor();
  src.connect(low); low.connect(mid); mid.connect(high); high.connect(comp); comp.connect(ctx.destination);
}
function applyWarmth(){
  if(!ctx) return;
  const on = document.getElementById('warm').checked;
  low.gain.value = on ? 4.0 : 0.0;
  mid.gain.value = on ? -3.0 : 0.0;
  high.frequency.value = on ? 8500 : 20000;
}
document.getElementById('warm').addEventListener('change', applyWarmth);

async function go(p){
  const st = document.getElementById('st');
  const au = document.getElementById('au');
  const t = document.getElementById('txt').value.trim();
  if(!t){ st.textContent = 'कृपया ऊपर कोई वाक्य लिखें।'; return; }
  st.textContent = 'आवाज़ तैयार हो रही है...';
  try{
    try{ setupWarmth(au); applyWarmth(); if(ctx && ctx.state==='suspended') await ctx.resume(); }catch(_){}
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
    t = humanize_text(text)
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
        
