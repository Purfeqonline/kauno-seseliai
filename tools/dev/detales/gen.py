# scenų būsenos: paimti daiktai, atrakinti stalčiai. gen.py [vardas …]
import sys,os; W=os.path.dirname(os.path.abspath(__file__))+'/'; R=os.path.abspath(W+'../../..')+'/'; sys.path[:0]=[R+'tools']
import genr; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
K=' Change nothing else at all: exactly the same composition, framing, camera angle, objects, light, colours and the same crisp detailed pixel art technique and pixel size. No text, no letters, no logos, no people added.'
P={
 'stalcius':('c0_desk','Edit this image. The desk drawer on the lower right is now fully CLOSED: pushed completely into the desk, only its flat dark wooden front is visible, flush with the desk front, and the same small brass combination padlock hangs on the closed drawer front.'),
 'scena':('c1_stage_b','Edit this image. Remove the black scarf that hangs over the wooden crate on the right. The crate stands open and empty, its lid leaning beside it, the yellow-black police tape stays.'),
 'deze':('c1_crate_close','Edit this image. Remove the violin, its bow and the dark silk cloth from the crate completely. Under the flashlight beam there is only the empty wooden bottom of the crate with a little fine white dust and the big shiny black piano lid as before.'),
 'krepsys':('c1_lobby','Edit this image. Add one plain black sports gym bag with two handles and a small green patch, standing on the floor right beside the dark red chair in the foreground just right of the centre-left round table.'),
 'zurnalas':('c2_archive','Edit this image. Remove the big open book from the wooden table in the foreground bottom right. The table top is empty there, the ink pot and the pen stay.'),
 'masinele':('c2_office','Edit this image. Replace the computer monitor and keyboard on the left desk with an old grey mechanical typewriter of the 1980s with one white sheet of paper sticking up from its roller. Everything else on the desk stays.'),
 'puodelis':('c2_basement','Edit this image. Put a white coffee mug and a small broken old black film camera side by side on the seat of the wooden chair.'),
 'uzrasai':('c2_flat','Edit this image. Remove the brown leather notebook with a strap from the desk. The desk top is empty at that spot, the lamp, the paper sheets, pen, ink pot and books stay.'),
 'kanistras':('c3_garden','Edit this image. Remove the big green jerrycan from the snow in the foreground completely. Only smooth untouched snow with a shallow dent remains there.'),
 'notaras_atv':('c4_notary','Edit this image. The right side drawer of the big wooden desk is pulled out open towards us, empty inside. Everything else stays.'),
 'notaras_uzd':('c4_notary_b','Edit this image. The open drawer on the right side of the big desk is now fully closed, pushed in, only its flat front is visible. Everything else stays, the same blue night light.'),
}
def run(k):
    s,p=P[k]; o=W+k+'.png'; r='/tmp/dt_'+s+'.png'; Image.open(R+'zaidimas/img/s/'+s+'.webp').convert('RGB').save(r); return k,os.path.exists(o) or genr.genr(o,'google:4@3','0.5K',p+K,[r])
only=sys.argv[1:]
with ThreadPoolExecutor(4) as ex: print([k for k,v in ex.map(run,[k for k in P if not only or k in only]) if not v])
