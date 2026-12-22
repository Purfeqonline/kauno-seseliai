import sys; sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genr,trailer
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
O='/home/claude/kauno-seseliai/tools/dev/klipai/'; R='/home/claude/kauno-seseliai/'
def crop(src,x,out):
    im=Image.open(src).convert('RGB'); w=int(im.height*9/16); x=max(0,min(im.width-w,x-w//2)); im.crop((x,0,x+w,im.height)).resize((720,1280),Image.NEAREST).save(out)
crop(R+'tools/dev/lm2/karo_1.png',1120,O+'r_karo.png'); crop(R+'tools/reels/stalas.png',785,O+'r_stalas.png'); crop('/home/claude/assets/s/c1_street.png',200,O+'r_gatve.png')
ST=trailer.STYLE.replace('cinematic wide 16:9 composition','tall vertical 9:16 portrait composition')
J={'liutas':('1K',['r_karo.png'],'Redraw this place as a tall vertical 9:16 portrait picture in exactly the same pixel art style: the stone museum with tall lit windows between pilasters and wide stairs; in the lower half, close to the viewer, the big dark cast-metal lion with a mane lies on its stone pedestal beside the stairs, snow on its back, warm street lamp next to it, heavy night snowfall. '),
 'vokas':('1K',['r_stalas.png'],'Same art style, same desk, same lamp and window as in the reference, as a tall vertical 9:16 portrait picture: on the wooden desk in the centre of the lower half lies ONE closed brown paper envelope sealed with a round red wax seal, next to it a steaming cup of tea; the desk lamp shines on the envelope; dark room, night window with falling snow in the upper part. '),
 'langas':('1K',['r_gatve.png'],'Match the art style of the reference exactly, new scene, tall vertical 9:16 portrait picture: a dark old brick Kaunas apartment house at night seen from the snowy yard, three floors, ALL windows dark except one warmly lit window in the middle of the picture with the black silhouette of a standing person behind a thin curtain, bare tree branches, snow falling, a lone street lamp below. '),
 'batai':('0.5K',['r_gatve.png'],'Match the art style of the reference exactly, new scene, tall vertical 9:16 portrait picture: a cosy small Soviet-era apartment hallway in 1994 seen from the front door into the living room: in the background an old man in slippers and a knitted cardigan sits calmly in an armchair in front of a glowing old TV set; in the foreground on the floor mat stands a pair of men\'s winter boots thickly covered with fresh white snow, with a small shiny puddle of melted water around them; coats on hooks, a striped rug, a warm lamp. '),
 'masina':('0.5K',['r_gatve.png'],'Match the art style of the reference exactly, new scene, tall vertical 9:16 portrait picture: a snowy courtyard of an old apartment house at night after a heavy snowfall, seen from a second-floor window looking down: FOUR parked old 1980s Soviet and European cars in a row; three of them are completely buried under a thick white layer of snow; the ONE second from the left is a dark red car whose bonnet, roof and windscreen are completely clean, bare and wet with no snow at all, with fresh tyre tracks leading to it. One street lamp. No people. ')}
def go(k):
    r,rf,p=J[k]; return genr.genr(O+k+'.png','google:4@3',r,p+ST,[O+x for x in rf])
if __name__=='__main__':
    with ThreadPoolExecutor(5) as ex: print(list(ex.map(go,sys.argv[1:] or J)))
