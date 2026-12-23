# Miestas perpiešiamas žaidimo stiliumi pagal eskizą (tikros vietos ir dydžiai), priekis jau baigtas
import sys
D='/home/claude/kauno-seseliai/tools/dev/titulinis/'; sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genr
P=("IMAGE 1 is an unfinished pixel art painting for the title screen of a cosy, mysterious detective game set in Kaunas, Lithuania, in the snowy winter of 1994. "
"The FOREGROUND (wooden stairs, funicular car and its station, frosted trees, houses on the near bank, the near half of the river with ice floes) is finished: keep it exactly as it is. "
"The CITY on the far side of the river, everything between the horizon and the river, is only a blurry computer sketch. Paint it properly now, by hand, in exactly the same pixel art technique, pixel size, line work, palette and light as the foreground and as IMAGE 2 (close-ups of finished parts of this game). It must look as if one artist painted the whole picture. "
"KEEP the sketch's geography, positions and SIZES exactly; the city stays small and far away, no building may become larger: "
"the peninsula with a snowy park and small bare trees ends in a point at the far left where the two rivers join; the narrow river Neris runs behind the old town from the upper right to the left; beyond it lies the dark sleepy district Vilijampole with rows of low houses and a few blocks, faint tiny lights, then dark forest hills at the horizon. No other rivers. "
"In the old town: crowded old houses of two or three storeys with steep snow-covered roofs, chimneys, some with a thin wisp of smoke, walls in warm muted ochre, cream, brown and brick red, many tiny warm lit windows, narrow lanes glowing softly from street lamps. "
"Landmarks, each exactly where and as small as in the sketch: a low round brick castle tower with a cone roof and a long low wall (x=705,y=262); the white town hall with one slender tiered tower with a dark spire (x=750,y=275); just right of it the white baroque Jesuit church with two equal towers with green copper caps and a rounded apse (x=797,y=300); near the river the red-brick gothic Vytautas church with one octagonal tower and a stepped gable (x=870,y=350); the long red-brick cathedral with a snowy roof and only one square tower at its left end (x=1045,y=285). "
"The bridge: a straight steel girder bridge with a snowy roadway, railings and glowing lamps, standing on massive concrete piers; on the two middle piers square concrete pylons with flat caps rise above the roadway on both sides, four pylons in total, as in the sketch. "
"Mood: quiet winter night, deep blue-grey darkness, thin mist over the rivers, warm windows, mysterious and inviting. The white towers are softly moonlit. No people, no cars, no text, no letters, no frame, one single full picture.")
refs=[D+'r_eskizas.png',D+'r_stilius2.png']+[D+x for x in sys.argv[3:]]
genr.genr(D+sys.argv[1],'google:4@3','1K',P+(' '+sys.argv[2] if len(sys.argv)>2 else ''),refs)
