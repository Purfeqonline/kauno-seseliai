# „Prieš…“ – trumpos įžangos prieš skyrių: pirmas (a) ir paskutinis (b) kadras. gen.py a|b [c1 …]
import sys,os; W=os.path.dirname(os.path.abspath(__file__))+'/'; R=os.path.abspath(W+'../../..')+'/'; sys.path[:0]=[R+'tools']
import genr; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
def ref(k):
    o='/tmp/ref_'+k+'.png'; Image.open(R+'zaidimas/img/s/'+k+'.webp').convert('RGB').save(o); return o
ST=' Same detailed crisp pixel art technique, muted dark palette and moody lighting as the reference image. Kaunas, Lithuania, winter 1994. Cinematic wide 16:9 composition, nobody visible, no people, no hands, no faces. No text, no letters, no numbers, no logos, no watermark, no border.'
A={
 'c1':('c1_room2','A completely new close shot in the same dressing room and same art style: a beautiful antique violin with its bow lying in the open violin case lined with red velvet, on the wooden dressing table, seen slightly from above, three-quarter view, filling most of the frame. Behind it the lower edge of the mirror with a few warm glowing bulbs. No window in the frame, no curtains, no powder box. Warm soft light on the varnish of the violin.'),
 'c2':('k_c2_intro','A completely new shot in the same art style: night, view from inside a small 1980s hatchback car, from the middle of the cabin looking forward over the dashboard through the windscreen. Nobody is in the car. The steering wheel on the left, the car key sits in the ignition with a small plain metal ring keychain hanging from it, faint green dashboard lights. Through the windscreen the bright headlight beams light up thick fog, untouched snow and an old empty wooden pier leading out onto a frozen lake. The driver door on the left stands wide open to the cold night. The air is still, no snow is falling.'),
 'c3':('c3_villa_fire','A completely new close shot in the same art style, BEFORE any fire: one tall old wooden villa window seen from outside at night, carved wooden window frame, snow on the window sill, small icicles, the glass panes covered with beautiful thick frost flowers, dark room behind the glass, cold blue moonlight on the dark wooden wall planks. No fire, no smoke, no light inside. No snow is falling.'),
 'c4':('c4_notary','A completely new shot in the same art style: a dark narrow corridor of an old office building at night, low camera close to the worn parquet floor, looking straight at a closed heavy dark wooden double door at the end. The only light is a thin bright warm strip of lamp light shining out from the gap under the door, reflecting on the polished parquet. A brass door handle glints. Everything else sinks into darkness.')}
K=' Change nothing else: keep exactly the same composition, framing, camera, every object, line and pixel art detail in exactly the same place. No people, no hands, no text.'
B={'c1':'Edit this image: a large soft dark shadow with a blurry shapeless edge has fallen over the whole violin, the case and the table, so they are now in deep shade; the mirror bulbs glow weaker.',
 'c2':'Edit this image: the headlights have died. No light beams any more, outside only the dark blue foggy night with the pier barely visible as a faint silhouette, and the dashboard lights are out.',
 'c3':'Edit this image: deep inside the room behind the glass a strong orange fire glow now shines through the frosted panes, the frost flowers are lit orange and are melting in the middle, warm orange light spills onto the snow on the sill and the frame.',
 'c4':'Edit this image: two dark shadows now interrupt the bright strip of light under the door, as if somebody is standing still right behind the closed door; their two dark streaks stretch along the reflection on the parquet floor towards us.'}
w,only=sys.argv[1],sys.argv[2:]
def run(k):
    o=W+k+w+'.png'
    if os.path.exists(o): return k,'yra'
    return k,genr.genr(o,'google:4@3','1K',A[k][1]+ST if w=='a' else B[k]+K,[ref(A[k][0]) if w=='a' else W+k+'a.png'])
with ThreadPoolExecutor(4) as ex: print(list(ex.map(run,[k for k in A if not only or k in only])))
