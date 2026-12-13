# tts.py — edge-tts через прокси облака. Использование: python3 tts.py <голос> "<текст>" <файл.mp3>
import sys, os, certifi
certifi.where = lambda: "/root/.ccr/ca-bundle.crt"
import edge_tts, asyncio
voice, text, out = sys.argv[1:4]
async def main():
    await edge_tts.Communicate(text, voice, proxy=os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")).save(out)
asyncio.run(main())
