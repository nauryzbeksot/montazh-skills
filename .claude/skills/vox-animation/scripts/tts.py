# tts.py — edge-tts через прокси облака. Использование: python3 tts.py <голос> "<текст>" <файл.mp3> [темп, напр. +10%]
import sys, os, certifi
certifi.where = lambda: "/root/.ccr/ca-bundle.crt"
import edge_tts, asyncio
voice, text, out = sys.argv[1:4]
rate = sys.argv[4] if len(sys.argv) > 4 else "+0%"
async def main():
    await edge_tts.Communicate(text, voice, rate=rate, proxy=os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")).save(out)
asyncio.run(main())
