import asyncio, subprocess, json
import edge_tts
from sentences import B2, B3, C, T
async def main():
    meta=[]
    for blk, sents in [('b2', B2), ('b3', B3)]:
        for i, s in enumerate(sents, 1):
            v = C if i % 2 == 1 else T
            cid=f'{blk}_{i:02d}'
            mp3=f'audio/full-run/src_clean/{cid}.mp3'
            await edge_tts.Communicate(s, v).save(mp3)
            subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',mp3,'-ac','1','-ar','16000','-c:a','pcm_s16le',f'audio/full-run/{cid}.wav'], check=True)
            meta.append({'id':cid,'voice':v,'ref':s})
            print(cid, v, 'ok')
    json.dump(meta, open('results/full-run/tts_meta.json','w'), ensure_ascii=False, indent=1)
asyncio.run(main())
