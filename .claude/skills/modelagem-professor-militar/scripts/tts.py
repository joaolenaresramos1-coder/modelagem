import sys, asyncio, certifi
certifi.where = lambda: "/root/.ccr/ca-bundle.crt"
import edge_tts
async def main(text, out, voice, rate, pitch):
    c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    subs = []
    with open(out, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary": subs.append((ch["offset"]/1e7, (ch["offset"]+ch["duration"])/1e7, ch["text"]))
    import json; json.dump(subs, open(out + ".words.json", "w"), ensure_ascii=False)
text = open(sys.argv[1]).read().strip()
asyncio.run(main(text, sys.argv[2], sys.argv[3] if len(sys.argv)>3 else "pt-BR-AntonioNeural", sys.argv[4] if len(sys.argv)>4 else "+8%", sys.argv[5] if len(sys.argv)>5 else "-2Hz"))
