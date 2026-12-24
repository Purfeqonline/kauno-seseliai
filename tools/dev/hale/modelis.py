"""Kauno sporto halės (Perkūno al. 5) erdvinis modelis metrais – pagal 1938 m. brėžinius (KAA f. 218, ap. 2, b. 7583), VLE matmenis (62,8 × 61 × 15,2 m)
ir fasado nuotraukas. X – palei galinį fasadą (0…61), Y – gilyn palei šoną (0…62,8), Z – aukštis. Galinis fasadas Y=0, šoninis X=0."""
import numpy as np
A, L, C = 61.0, 62.8, 30.5                      # galo plotis, šono ilgis, arkos ašis
LV = (2.6, 5.2, 8.1, 10.7)                      # horizontalios juostos (brėžinio tinklelis)
VX = [C + 5 * i for i in range(-4, 5)]          # vertikalios juostos kas 5 m
ARK = lambda d: 14.85 - .0163 * d * d   # 15,2 m brėžinyje – nuo grindų; virš žemės ~14,85 (patikrinta nuotraukoje)
NOD = [-17.9, -15, -10, -5, 0, 5, 10, 15, 17.9] # arka surinkta iš tiesių dalių
ark = [(C + d, max(ARK(d), 9.7)) for d in NOD]
PZ, PZ2, EZ = 9.05, 9.7, 8.4                    # parapetas, aukštesnis parapetas, šono karnizas
LANG = (20.5, 40.5, 5.2, 10.7)                  # didysis langas: 4 tarpai × 2 eilės, pertvara ties 8.1
m2 = lambda r: [r] + [(2 * C - r[1], 2 * C - r[0], r[2], r[3])]
# galinis fasadas: (x0,x1,z0,z1)
G_DID = m2((3.7, 6.9, .7, 3.55)) + m2((12.6, 15.3, .75, 3.5)); G_SIAUR = m2((17.35, 18.85, 1.4, 3.4)); G_AUKST = m2((5.35, 7.1, 6.45, 7.65)) + m2((12.65, 15.4, 6.6, 7.7))
G_DURYS = m2((20.8, 23.6, 0, 3.4)); G_VENT = m2((1.05, 3.65, 4.55, 5.35)); G_STOG = (24.7, 36.3, 3.75, 1.9)   # stogelis: x0,x1,z,gylis
# šoninis fasadas: (y0,y1,z0,z1), simetriškas apie vidurį 31.4
s2 = lambda r: [r] + [(L - r[1], L - r[0], r[2], r[3])]
S_AUKST = s2((9.7, 12.7, 6.3, 7.4)) + s2((21.6, 24.4, 6.3, 7.4)); S_KRYZ = s2((5.3, 6.7, 1.5, 3.7)) + s2((17.4, 18.9, 1.5, 3.7)); S_HOR = s2((10.4, 13.3, 2.7, 3.8)); S_DID = s2((22.6, 25.4, .4, 3.5))
S_VENT = s2((.9, 3.9, 5.5, 6.4)); S_STOG = (26.0, 36.8, 3.75, 1.9); S_LIET = [.5, 8.2, 16.2, 25.4, 37.4, 46.6, 54.6, 62.3]; S_VERT = [3.9, 8.6, 13.9, 19.6, 25.6, 31.4, 37.2, 43.2, 48.9, 54.2, 58.9]
LANT = (C - 4.5, C + 4.5, 20., 42., 14.6, 17.0, 17.9)  # žalias skardinis stoglangis ant arkos: x0,x1,y0,y1,z apačia, z šonas, z kraigas
class Cam:
    def __init__(s, pos, yaw, pitch, f, cx, cy, roll=0.):
        y, p, r = np.radians([yaw, pitch, roll]); fw = np.array([np.sin(y) * np.cos(p), np.cos(y) * np.cos(p), np.sin(p)]); rt = np.array([np.cos(y), -np.sin(y), 0]); up = np.cross(rt, fw)
        s.rt, s.up = rt * np.cos(r) + up * np.sin(r), up * np.cos(r) - rt * np.sin(r); s.fw, s.pos, s.f, s.cx, s.cy = fw, np.float64(pos), f, cx, cy
    def pr(s, P):
        d = np.atleast_2d(np.float64(P)) - s.pos; z = d @ s.fw; return np.stack([s.cx + s.f * (d @ s.rt) / z, s.cy - s.f * (d @ s.up) / z], 1)
