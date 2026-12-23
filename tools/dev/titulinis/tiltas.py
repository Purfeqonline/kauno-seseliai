import sys,cv2,numpy as np; D='/home/claude/kauno-seseliai/tools/dev/titulinis/'; sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genr
P=("Edit IMAGE 1, a pixel art painting of the Aleksotas bridge in Kaunas on a snowy night. The bridge has too many pylons. The real bridge has only FOUR: the two pairs nearest to the old town (upper left). KEEP these four exactly as they are: at x=315, x=437, x=562, x=747 of 1376. "
"REMOVE completely the other four granite pylons, which are nearer to the viewer: the one at x=798 y=390, the one at x=1003 y=400, the one at x=1047 y=560 and the one at x=1235 y=540, including their cornices and rods. Where they stood, continue the bridge simply: the same dark cast-iron railing, the snowy pavement and the rust-red girder run on without interruption, with lamp posts; the low granite pier under the bridge at x=800 stays, but ends flat under the girder. Behind the removed pylons paint the dark river with ice floes and the snowy bank. "
"Keep EVERYTHING else exactly unchanged: same position, same pixel art style, same colours. No text, no people, no cars.")
genr.genr(D+sys.argv[1],'google:4@3','1K',P,[D+'qt.png'])
