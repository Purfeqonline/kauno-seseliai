# Pagrindinio puslapio vaizdas: Senamiestis nuo Aleksoto kalno pagal tikrą geografiją (schema – orientyrai/vaizdas3d.py)
import sys
D='/home/claude/kauno-seseliai/tools/dev/titulinis/'; sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genr
P=("Create a wide 16:9 pixel art night panorama: Kaunas Old Town, Lithuania, in the snowy winter of 1994, seen from the top of the Aleksotas hill on the south bank of the river Nemunas, looking north. "
"IMAGE 1 is an exact 3D layout made from real map coordinates. Follow its composition precisely: horizon height, the wide river crossing the whole picture, the far bank, the position and size of every highlighted (orange) building. It is only a geometric guide: do not copy its flat colours or boxes. "
"IMAGE 2 defines the art style: copy its pixel art technique, pixel size, dark blue-grey night palette, warm small lit windows, snow, bare snowy trees and mood, but NOT its layout. "
"IMAGE 3 shows three buildings as they must look. "
"Layout from far to near: at the horizon dark forests; behind the town the thin second river Neris, joining the wide river far at the LEFT edge (the confluence, with a flat snowy park on the tip of land). "
"On the far bank the low Old Town: dense two-storey brick and plaster houses with snowy roofs and small lit windows. In it, from left to right: "
"(a) behind the town on its left side, near the Neris, the small CASTLE RUIN: only one low round red-brick tower with a low snowy conical roof, a low semicircular bastion in front of it and a stretch of low broken wall, nothing more, no complete castle, no other towers; "
"(b) slightly to the right of the castle the TOWN HALL: long white two-storey building with a snowy mansard roof and one tall slender white tiered tower at its right end, the tallest white landmark, softly lit; "
"(c) directly on the river bank in front of the town hall, left of the bridge head, the small red-brick gothic VYTAUTAS CHURCH with one stepped tower with a pointed spire; "
"(d) right of the bridge head, further back, the big red-brick CATHEDRAL with a long steep snowy roof and ONE massive square tower with a low pyramid roof (never two towers). "
"One bridge with simple steel spans and a row of street lamps crosses the river exactly where the layout shows it. The river is dark with ice floes and light reflections. "
"Near bank at the bottom: a few houses at the foot of the hill, then the steep snowy hillside with bare trees and bushes; in the lower right a small old wooden FUNICULAR car with lit windows going down two rails towards the river, with a small lower station. A wooden viewing stairway with railing in the lower left foreground. "
"The left third of the picture stays calm and darker, without important details. No people, no cars, no text, no letters, no modern glass buildings, no arena.")
genr.genr(D+sys.argv[1],'google:4@3','1K',P+(' '+sys.argv[2] if len(sys.argv)>2 else ''),[D+'r_schema.png',D+'r_senas.png',D+'r_pastatai.png']+[D+x for x in sys.argv[3:]])
