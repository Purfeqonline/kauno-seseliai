import sys; D='/home/claude/kauno-seseliai/tools/dev/titulinis/'; sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genr
P=("IMAGE 1 is an almost finished pixel art title picture of a cosy, mysterious detective game set in snowy Kaunas in 1994. Keep EVERYTHING in it exactly as it is: every house, tower, church, bridge, river bank, tree, the stairs, the funicular car, same positions, same sizes, same pixel size, same colours, same framing. "
"Add only atmosphere, painted in the same pixel art technique: "
"1) thin low layers of pale blue-grey mist lying over both rivers and drifting between the snowy park and the far district, so the far district slowly dissolves into the night; the old town itself and its towers stay clear and sharp. "
"2) in the upper right part of the sky a pale full moon half hidden behind torn soft night clouds, its faint silvery light on the cloud edges, on the ice floes and on the snowy roofs; the upper left part of the sky stays dark and empty. "
"3) on the snowy slope at the lower right, to the right of the funicular rails, about x=1215 y=650, one small lonely dark figure seen from behind: a man in a long dark coat and a hat, only about 60 pixels tall, standing still and looking down at the town, with a line of footprints in the snow behind him leading to the lower right corner. No face visible. "
"4) a little softer warm glow around the lit windows of the old town, the lamps on the bridge with faint warm reflections in the dark water. "
"No other people, no text, no letters, no frame. The picture stays dark, quiet, cosy and mysterious.")
genr.genr(D+sys.argv[1],'google:4@3','1K',P,[D+'b2.png'])
