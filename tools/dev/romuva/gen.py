# Kino teatras „Romuva“ pagal tikras nuotraukas (1956 m., pokario ir sovietmečio): stiklo bokštas, atitrauktas nuo Laisvės alėjos
import sys
D='/home/claude/kauno-seseliai/tools/dev/romuva/'; sys.path[:0]=['/home/claude/kauno-seseliai/tools','/home/claude/kauno-seseliai/tools/dev/wxvar']
import genr
B=("the real cinema building of Kaunas exactly as in the photographs: a 1940 modernist cinema with smooth LIGHT warm-grey plaster walls and flat roofs. Architecture to copy exactly: "
 "a tall slender FACETED (octagonal) GLASS TOWER, like a glass lantern, made of large glass panes in a thin dark metal grid (seven rows of panes), standing at the right-hand part of the facade directly above the entrance and rising clearly higher than the roof, with a flat dark metal cap; "
 "below the tower a wide dark SEMICIRCULAR canopy over the recessed entrance with glass doors; "
 "to the LEFT of the tower a plain plaster wall with a large rectangular frame of several stepped parallel mouldings, inside the frame a row of three small square windows, and under it a row of four tall narrow windows with diamond lattice grilles; "
 "to the RIGHT of the tower a narrow lower plain plaster wing. ")
S=("The cinema stands SET BACK from the avenue at the far end of a small paved forecourt square, between the plain side wall of a taller plastered house on the left and a three-storey house with balconies on the right, exactly as in photograph 'square'. ")
if __name__=='__main__':
    k=sys.argv[1]; o=D+sys.argv[2]
    if k=='auto':
        P=("Edit reference image 1 (pixel art, a view through a car windscreen at night in winter 1994). Replace the invented cinema and the street with "+B+S+"Image 2 shows two photographs of the real building; image 3 is the already approved pixel art drawing of it: draw exactly that building, that square, those neighbouring houses, lamps and the queue, but recomposed for a WIDE LANDSCAPE 16:9 picture with the framing of image 1 (the camera stands further back, more of the neighbouring houses and sky at the sides). The output has the same landscape format as image 1 and fills it completely, no borders. Draw everything in exactly the pixel art technique, pixel size, night lighting and muted palette of image 1. "
           "The whole cinema including the top of the glass tower is visible in the middle of the picture, a little left of the centre, large and clearly recognisable. The glass tower glows from inside with warm yellow light, the entrance under the canopy is lit, and a queue of about eight people in winter coats and hats waits in front of it. The square is covered with trampled snow, with one or two of the same old double-headed street lamps, bare lime trees. "
           "This is a pedestrian area: NO cars, NO traffic, NO road, NO trolleybus, no wires. Keep the car interior (dark windscreen frame, steering wheel, dashboard with gauges, wipers) exactly unchanged. Dark cloudy sky with light snow. No text, no letters, no signs, no posters with writing.")
        genr.genr(o,'google:4@3','1K',P,[D+'../wxvar/lm_romuva_1k.png',D+'r_foto.png',D+'r_pav.png'])
    if k=='orai':
        import run
        from concurrent.futures import ThreadPoolExecutor
        V={'diena':run.GREY,'diena_sauleta':run.SUN,'diena_slapia':run.WETD,'naktis_slapia':run.WETN}
        def go(v): return genr.genr(D+sys.argv[2]+'__'+v+'.png','google:4@3','0.5K',V[v]+' The cinema with the faceted glass tower, the semicircular canopy and both neighbouring houses stay exactly the same in shape, windows, size and position. No cars anywhere outside.'+run.KEEP,[D+sys.argv[2]+'.png'])
        with ThreadPoolExecutor(4) as ex: print(list(ex.map(go,V if len(sys.argv)<4 else sys.argv[3:])))
    if k=='k2':
        P=("Edit reference image 1 (pixel art winter night, a pedestrian avenue with lime trees). Replace ONLY the building with the lit vertical panel on the left with "+B+"Image 2 shows two photographs of the real building, image 3 is the already approved pixel art drawing of it: keep exactly that building. It stands on the left side of the picture, slightly set back behind a small snowy forecourt, seen a little from the right side, the whole glass tower and its cap visible and glowing warmly from inside, the entrance under the semicircular canopy lit, people standing by the doors. "
           "Remove the trolleybus and any vehicles and overhead wires; the avenue is only for pedestrians. Remove the walking people in the middle of the avenue, leave the snow there empty. "
           "Keep EVERYTHING else exactly unchanged: the big dark tree trunks at both edges, street lamps, avenue going into the distance, houses on the right with lit windows, starry sky with snow, pixel size and muted palette. No text, no letters.")
        genr.genr(o,'google:4@3','1K',P,[D+'../trailer/k2.png',D+'r_foto.png',D+'auto_2.png'])
    if k=='zem':
        P=("Reference image 1 is a zoomed-in crop of a pixel-art illustrated map of Kaunas on a snowy winter night, seen from above with a gentle 3D tilt. Replace whatever stands inside the red outline with "+B+
           "Images 2 and 3 show the building. The facade with the glass tower faces DOWN towards the viewer at the bottom edge of the red outline; behind it, upwards, the long plain cinema hall with a flat snow-covered roof fills the outline. The base must fit the red outline exactly and must not cover any street. The glass tower glows warm yellow and rises a little above the roof. Draw it detailed and clearly recognisable in exactly the pixel art style, lighting and muted blue-grey night palette of image 1. "
           "Remove the red outline. Keep EVERYTHING else in image 1 exactly unchanged. No text, no labels, no letters.")
        genr.genr(o,'google:4@3','1K',P,[D+'zem_in.png',D+'auto_2.png',D+'f_1956.png'])
