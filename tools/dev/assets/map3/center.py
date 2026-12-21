# Centras (priartinta): A dalies iškarpa + didesni orientyrai
import json
from PIL import Image, ImageFilter, ImageEnhance
CX0, CY0, CW = 540, 415, 600          # iškarpa 1600×900 erdvėje (A dalis)
CH = CW * 900 / 1600; S = 1600 / CW
LM = json.load(open('/home/claude/kauno-seseliai/tools/dev/assets/map2/landmarks.json'))
SIZE = {'Kauno pilis':50,'Rotušė':44,'Arkikatedra':46,'Karo muziejus':50,'„Romuva“':38,'„Britanika“ (griaučiai)':46,'Soboras':48,'„Respublikos“ griaučiai':38,'Prisikėlimo bažnyčia':66,'Sporto halė':56,'Geležinkelio stotis':74,'Šančių kareivinės':64}
KEY = {'Kauno pilis':'castle','Rotušė':'townhall','Arkikatedra':'cathedral','Karo muziejus':'museum','„Romuva“':'cinema','„Britanika“ (griaučiai)':'britanika','Soboras':'sobor','„Respublikos“ griaučiai':'respublika','Prisikėlimo bažnyčia':'resurrection','Sporto halė':'hall','Geležinkelio stotis':'station','Šančių kareivinės':'barracks'}
src = Image.open('/home/claude/kauno-seseliai/tools/dev/assets/map3/h_A.png').convert('RGB'); k = src.width / 1600
crop = src.crop((int(CX0*k), int(CY0*k), int((CX0+CW)*k), int((CY0+CH)*k))).resize((2400, 1350), Image.LANCZOS).convert('RGBA')
K = 2400 / 1600; Z = 1.25   # orientyrai centre – ~1,25× didesni nei proporcingai (kad būtų aiškūs, bet nepersidengtų)
items = []
for n, x, y, t in LM['A']:
    if n not in KEY: continue
    X, Y = (x - CX0) * S, (y - CY0) * S
    if not (0 < X < 1600 and 0 < Y < 900): continue
    items.append((Y, n, X))
lab = []
for Y, n, X in sorted(items):
    sp = Image.open(f'/home/claude/kauno-seseliai/tools/dev/assets/map3/cut/{KEY[n]}.png').convert('RGBA'); sp = sp.crop(sp.getbbox())
    rgb = ImageEnhance.Brightness(sp.convert('RGB')).enhance(0.85); sp = Image.merge('RGBA', (*rgb.split(), sp.getchannel('A')))
    w = int(SIZE[n] * Z * K * 1.6); h = int(sp.height * w / sp.width); sp = sp.resize((w, h), Image.LANCZOS)
    sh = Image.new('RGBA', sp.size, (0, 0, 0, 0)); sh.putalpha(sp.getchannel('A').filter(ImageFilter.MaxFilter(7)).point(lambda v: int(v * .55)))
    px, py = int(X * K - w / 2), int(Y * K - h * 0.62)
    crop.alpha_composite(sh, (px + 3, py + 4)); crop.alpha_composite(sp, (px, py))
    lab.append([n, round(X), round(Y + (h / K) * 0.38 + 14), round(w / K)])
crop.convert('RGB').save('/home/claude/kauno-seseliai/zaidimas/img/s/map_C.jpg', quality=86)
json.dump({'crop': [CX0, CY0, CW], 'labels': lab}, open('/home/claude/kauno-seseliai/tools/dev/assets/map3/center.json', 'w'), ensure_ascii=False)
print(lab)
