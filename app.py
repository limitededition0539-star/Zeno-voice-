from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, Response, PlainTextResponse
import edge_tts

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

VOICES = {
    ("hi", "M"): ("hi-IN-MadhurNeural", "-10Hz", "-4%"),
    ("hi", "F"): ("hi-IN-SwaraNeural", "+0Hz", "+0%"),
    ("en", "M"): ("en-GB-RyanNeural", "-8Hz", "-3%"),
    ("en", "F"): ("en-IN-NeerjaNeural", "+0Hz", "+0%"),
}

@app.get("/", response_class=HTMLResponse)
def home():
    return (
        '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<body style="background:#111;color:#fff;text-align:center;font-family:sans-serif;padding:30px">'
        '<h2>Zeno Voice Ready</h2>'
        '<p><a style="display:block;padding:15px;margin:10px auto;max-width:320px;background:#2563eb;color:#fff;border-radius:10px;text-decoration:none" '
        'href="/tts?lang=hi&tone=M&text=नमस्ते+मैं+ज़ेनो+हूँ">जार्विस आवाज़ सुनें (पुरुष)</a></p>'
        '<p><a style="display:block;padding:15px;margin:10px auto;max-width:320px;background:#db2777;color:#fff;border-radius:10px;text-decoration:none" '
        'href="/tts?lang=hi&tone=F&text=नमस्ते+मैं+ज़ेनो+हूँ">मधुर आवाज़ सुनें (महिला)</a></p>'
        '</body>'
    )

@app.get("/tts")
async def tts(text: str = "", lang: str = "hi", tone: str = "M"):
    t = text.strip()[:600]
    if not t:
        return PlainTextResponse("Zeno Voice Ready")
    v, pitch, rate = VOICES.get((lang, tone), VOICES[("hi", "M")])
    try:
        com = edge_tts.Communicate(t, voice=v, pitch=pitch, rate=rate)
        data = bytearray()
        async for chunk in com.stream():
            if chunk["type"] == "audio":
                data.extend(chunk["data"])
        return Response(content=bytes(data), media_type="audio/mpeg")
    except Exception as e:
        return PlainTextResponse(f"Error: {e}", status_code=500)
        
