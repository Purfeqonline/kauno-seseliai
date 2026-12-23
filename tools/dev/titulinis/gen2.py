# Pagrindinio puslapio vaizdas: tikslus 3D Senamiesčio modelis (senamiestis3d/pagrindinis.py) perpiešiamas žaidimo pikselių stiliumi
import sys
D='/home/claude/kauno-seseliai/tools/dev/titulinis/'; sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genr
P=("Repaint IMAGE 1 as a finished pixel art night landscape. IMAGE 1 is an exact 3D model of Kaunas Old Town in the snowy winter of 1994 seen from the Aleksotas hill. "
"KEEP ITS GEOMETRY EXACTLY: same camera, same horizon height, every building, tower, bridge pier, river bank, tree group and the funicular at the same position and THE SAME SIZE. Do not enlarge, move, add or remove any landmark, do not add any other tower or church. "
"IMAGE 2 is only a style sheet (four samples): copy its pixel art technique, visible pixel size, dark muted blue-grey night palette, small warm lit windows, snowy roofs with dark outlines, bare frosted trees, ice floes. Do not copy its objects or layout. "
"IMAGE 3 shows photographs of the real buildings; use them for the look of details, colours and roofs. "
"Landmarks from left to right, all already in IMAGE 1 at the right place: "
"1) x=400: big gothic red-brick St George church with a huge steep roof. "
"2) x=572, far behind the town: the small KAUNAS CASTLE RUIN as in the top-right photograph: one low round tower, brick above and fieldstone below, with a wide low dark-red metal cone roof under snow, and a long low wall under small shed roofs running to the left; nothing else, no other towers. "
"3) x=743: the TOWN HALL, slender white tiered tower with a dark pointed spire, white body with a snowy roof. "
"4) x=787: the white baroque JESUIT CHURCH with TWO identical white towers with green copper onion caps, and its rounded apse and dark roof towards the river (top-left photograph). "
"5) x=920-1015, near the river: the red-brick gothic VYTAUTAS CHURCH with one octagonal tower with a low pointed tiled roof at its left end, steep snowy roof and a stepped gable. "
"6) x=940-1075, behind it: the big red-brick CATHEDRAL, a long high nave with a snowy roof and only ONE square tower with a low pyramid roof at its left end. "
"Ordinary houses: light plaster walls (cream, ochre, pale grey), two or three storeys, steep snowy roofs, chimneys, many different; they are NOT red brick. Behind the town the narrow river Neris and far dark districts with a few tiny lights. "
"At the right the steel girder BRIDGE with stone piers, the paired square stone pylons, railings and lamp posts, exactly as in IMAGE 1. The wide dark river with ice floes and soft light reflections. Near bank: bare frosted trees, snowy hillside. At the lower right the old wooden FUNICULAR car with warm lit windows standing on its rails at the edge of the slope. "
"Make the hillside in front natural: gentle snow drifts, a few dry bushes, dark bare tree branches at the far left edge. Night sky dark and calm with soft clouds, like the style sheet. Light the towers softly so they stand out from the dark background. "
"No people, no cars, no text, no letters, no borders, no split panels: one single picture filling the whole 16:9 frame.")
genr.genr(D+sys.argv[1],'google:4@3','1K',P+(' '+sys.argv[2] if len(sys.argv)>2 else ''),[D+'r_gidas.png',D+'r_stilius.png',D+'r_nuotraukos.png'])
