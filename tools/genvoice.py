#!/usr/bin/env python3
"""Balso įrašai (Gemini TTS per Runware) ir fortepijono fragmentas telefonų įkalčiams."""
import sys, os, json, uuid
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import genaudio as GA
from concurrent.futures import ThreadPoolExecutor
TTS = 'google:gemini@3.8-flash-tts'
from prompts.voice import V  # tekstai – tools/prompts/voice.py (bylos.pak)
def tts(name):
    v = V[name]; u = str(uuid.uuid4())
    sp = {'text': v['text']}
    if 'voices' in v: sp['voices'] = v['voices']
    else: sp['voice'] = v['voice']
    t = {'taskType': 'audioInference', 'taskUUID': u, 'model': TTS, 'speech': sp, 'settings': {'style': v['style']}, 'outputFormat': 'MP3', 'outputType': 'base64Data', 'deliveryMethod': 'async', 'includeCost': True}
    open('pending.txt', 'a').write(f'{name} {u}\n')
    d = GA.post([t])
    if d.get('errors'): print(name, 'ERR', json.dumps(d['errors'])[:400]); return False
    return GA.poll(name, u, TTS)
def piano():
    GA.MUSIC['piano'] = 'Solo piano nocturne in E-flat major in the style of Chopin, slow, romantic, intimate, a single grand piano played gently with rubato, no other instruments, no vocals.'
    return GA.music('piano')
if __name__ == '__main__':
    os.makedirs('raw', exist_ok=True)
    names = sys.argv[1:] or list(V) + ['piano']
    with ThreadPoolExecutor(5) as ex: print(list(ex.map(lambda n: piano() if n == 'piano' else tts(n), names)))
