"""„Jis meluoja“ (reelsas 12): batai švarūs ir sausi, o ant radiatoriaus džiūsta šlapios tamsios pirštinės – sunkiau pastebėti.
Pagrindas – perpieštas batai.png (/home/claude/reels/misles/ba_v.png); čia pirštinės pritemdomos, lašai ir balutė sumažinami."""
import cv2, numpy as np, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'; G = '/home/claude/reels/misles/'
o = cv2.resize(cv2.imread(D + '../batai.png'), None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST).astype(np.float32); a = cv2.imread(G + 'ba_v.png').astype(np.float32)
h = cv2.cvtColor(np.uint8(a), cv2.COLOR_BGR2HSV); yy, xx = np.mgrid[0:1376, 0:768]
box = (xx > 540) & (xx < 628) & (yy > 670) & (yy < 775); red = box & ((h[..., 0] < 8) | (h[..., 0] > 165)) & (h[..., 1] > 95)
m = cv2.dilate(cv2.morphologyEx(red.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7))), np.ones((3, 3))).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), .8)[..., None]
g = a.mean(2, keepdims=True); a = a * (1 - m) + (g * np.float32([.92, .95, 1.12]) * .72 + a * .10) * .86 * m  # tamsi vilna
dr = (xx > 545) & (xx < 600) & (yy > 778) & (yy < 872) & (np.uint8(np.clip(a, 0, 255)).max(2) > 120)
a = cv2.inpaint(np.uint8(np.clip(a, 0, 255)), cv2.dilate(dr.astype(np.uint8), np.ones((5, 5))), 4, cv2.INPAINT_TELEA).astype(np.float32)
pb = ((xx > 470) & (xx < 616) & (yy > 868) & (yy < 932)).astype(np.float32); e = np.exp(-(((xx - 566) / 46.) ** 2 + ((yy - 902) / 21.) ** 2) ** 4); w = cv2.GaussianBlur(pb * (1 - e * .82), (0, 0), 1.5)[..., None]
a = np.uint8(np.clip(a * (1 - w) + o * w, 0, 255)); cv2.imwrite(D + 'batai3.png', a)
if __name__ == '__main__': cv2.imwrite('/tmp/b3.png', a[660:960, 440:700].repeat(4, 0).repeat(4, 1))
