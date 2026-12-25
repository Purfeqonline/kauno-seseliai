"""Ar reelso QR kortelės tikrai niekas nenuskaito: python3 tools/reels/qr_tikrinti.py <mp4> [nuo sekundės]. Tikrina du skaitytuvai, kiekvienas kadras."""
import sys, cv2, zxingcpp
v = cv2.VideoCapture(sys.argv[1]); v.set(cv2.CAP_PROP_POS_MSEC, float(sys.argv[2]) * 1000 if len(sys.argv) > 2 else 0); n = r = 0; q = cv2.QRCodeDetector()
while True:
    ok, f = v.read()
    if not ok: break
    n += 1; g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    if any(x.text for x in zxingcpp.read_barcodes(g)) or q.detectAndDecode(g)[0]: r += 1
print(n, 'kadrų, nuskaityta', r); sys.exit(r > 0)
