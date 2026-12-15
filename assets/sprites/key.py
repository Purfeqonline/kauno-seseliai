import sys, numpy as np
from PIL import Image, ImageFilter
def key(src, dst, H=118):
    a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # kiek „žalumo“: 0 – objektas, 1 – fonas
    gx = (g - np.maximum(r, b))
    alpha = np.clip(1 - (gx - 25) / 60, 0, 1)
    alpha[(g > 150) & (gx > 70)] = 0
    # žalio atspindžio slopinimas
    a[..., 1] = np.where(gx > 0, np.maximum(r, b) + gx * 0.15, g) * (alpha > 0) + g * (alpha == 0)
    A = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))
    alpha = np.asarray(A).astype(np.float32) / 255
    pre = a * alpha[..., None]
    im_pre = Image.fromarray(np.clip(pre, 0, 255).astype(np.uint8))
    bb = A.point(lambda v: 255 if v > 40 else 0).getbbox()
    im_pre, A = im_pre.crop(bb), A.crop(bb)
    w, h = A.size; W = max(1, round(w * H / h))
    P = np.asarray(im_pre.resize((W, H), Image.BOX)).astype(np.float32)
    Al = np.asarray(A.resize((W, H), Image.BOX)).astype(np.float32) / 255
    rgb = np.where(Al[..., None] > 0.02, P / np.maximum(Al[..., None], 1e-3), 0)
    rgb = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    q = rgb.quantize(colors=128, method=Image.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    al = Image.fromarray(((Al > 0.55) * 255).astype(np.uint8))
    Image.merge('RGBA', (*q.split(), al)).save(dst)
    return (W, H)
if __name__ == '__main__':
    for n in sys.argv[1:]: print(n, key(n + '.png', 'k_' + n + '.png'))
