import sys, os, numpy as np
from PIL import Image, ImageFilter
Z = '/home/claude/kauno-seseliai/zaidimas/img/'
def compose(n, save=True):
    o = Image.open(Z + 'p/' + n + '.png').convert('RGB'); W, H = o.size
    e = Image.open('raw/' + n + '.png').convert('RGB').resize((W, H), Image.LANCZOS)
    A = np.asarray(o).astype(int); B = np.asarray(e).astype(int)
    d = np.abs(A - B).sum(2)
    m = np.zeros((H, W), bool)
    y0, y1, x0, x1 = int(H*.18), int(H*.58), int(W*.18), int(W*.82)
    m[y0:y1, x0:x1] = d[y0:y1, x0:x1] > 70
    # eyes = largest changed blobs; keep rows with many changes
    mi = Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(3))
    mm = np.asarray(mi) > 0
    ys, xs = np.nonzero(mm)
    if len(ys) == 0: return None, 0
    # bounding box of eye area, constrained
    by0, by1 = np.percentile(ys, 2), np.percentile(ys, 98); bx0, bx1 = np.percentile(xs, 2), np.percentile(xs, 98)
    box = np.zeros_like(mm); box[int(by0)-4:int(by1)+5, int(bx0)-4:int(bx1)+5] = True
    mask = Image.fromarray(((mm & box)*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    out = Image.composite(e, o, mask)
    if save:
        os.makedirs('out/p', exist_ok=True); os.makedirs('out/pc', exist_ok=True)
        out.save(f'out/p/{n}_b.png')
        pc = Image.open(Z + 'pc/' + n + '.png').convert('RGBA')
        if pc.size == o.size:
            pcb = pc.copy(); rgb = Image.composite(e.convert('RGBA'), pc, mask)
            rgb.putalpha(pc.getchannel('A')); rgb.save(f'out/pc/{n}_b.png')
    return out, int(mm.sum()), (int(bx0), int(by0), int(bx1), int(by1))
if __name__ == '__main__':
    for n in sys.argv[1:]:
        r = compose(n); print(n, r[1:] if r[0] else 'NOCHANGE')
