# Paskutinis žingsnis: tikslus pikselizuotas 3D vaizdas (r_gidas.png) tik išdailinamas, geometrija nekeičiama
import sys
D='/home/claude/kauno-seseliai/tools/dev/titulinis/'; sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genr
P=("IMAGE 1 is an almost finished pixel art picture of a snowy old town by a river at night. Refine it WITHOUT CHANGING ITS COMPOSITION AT ALL. "
"Every house, tower, church, tree, bridge pier, river bank and the horizon must stay at exactly the same place and exactly the same small size, so that the result laid over IMAGE 1 matches pixel for pixel. Add no new buildings, no towers, no castle, no big objects in front; nothing may be enlarged. The town stays small and far away. "
"Only improve how it is drawn, in the technique of IMAGE 2 (style sheet with four samples of the same game: pixel size, line work, muted dark blue-grey palette, warm windows): "
"cleaner pixel clusters instead of noisy dithering; crisp snowy roofs with tile rows, chimneys and dormers; plaster walls with small windows, some warmly lit; the white church and the white tiered tower softly lit so they stand out; red-brown brick on the brick churches; river with ice floes and soft light reflections; steel girder bridge with railing and lamps; "
"beautiful bare frosted trees along the near bank; replace the tiny umbrella-like bushes on the hillside by natural low dry bushes, tufts of grass and soft snow drifts with animal tracks; the funicular car at the lower right, same place and same size, as a nice old wooden car with warm lit windows on its rails; dark night sky with soft low clouds. "
"No people, no text, no letters, no borders, one single full-frame picture.")
genr.genr(D+sys.argv[1],'google:4@3','1K',P,[D+'r_gidas.png',D+'r_stilius.png'])
