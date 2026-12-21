import io,re,edge_tts
from fastapi import FastAPI,HTTPException,Query
from fastapi.responses import Response
from pydantic import BaseModel
app=FastAPI()
V={"ar-SY-LaithNeural","ar-SY-AmanyNeural","en-US-AndrewNeural","en-US-AvaNeural","tr-TR-AhmetNeural","tr-TR-EmelNeural","fr-FR-HenriNeural","fr-FR-DeniseNeural"}
class Req(BaseModel):
    text:str
    voice:str="ar-SY-LaithNeural"
    rate:str="+0%"
async def gen(text,voice,rate):
    t=text.strip()[:900]
    if not t: raise HTTPException(400,"empty")
    v=voice if voice in V else "ar-SY-LaithNeural"
    r=rate if re.match(r"^[+-]\d{1,2}%$",rate) else "+0%"
    b=io.BytesIO()
    async for c in edge_tts.Communicate(t,v,rate=r).stream():
        if c["type"]=="audio": b.write(c["data"])
    data=b.getvalue()
    if len(data)<256: raise HTTPException(502,"empty audio")
    return Response(content=data,media_type="audio/mpeg",headers={"Cache-Control":"public, max-age=86400"})
@app.get("/")
def ok(): return {"ok":True,"voices":sorted(V)}
@app.get("/tts")
async def get_tts(text:str=Query(...,min_length=1,max_length=900),voice:str="ar-SY-LaithNeural",rate:str="+0%"): return await gen(text,voice,rate)
@app.post("/tts")
async def post_tts(q:Req): return await gen(q.text,q.voice,q.rate)
