# Prisikėlimo bažnyčia pagal tikras 1989 m. ir sovietmečio nuotraukas (raudonai rudos plytos, laiptuotas tūris)
import sys, os
D='/home/claude/kauno-seseliai/tools/dev/prisik/'; sys.path[:0]=['/home/claude/kauno-seseliai/tools','/home/claude/kauno-seseliai/tools/dev/wxvar']
import genr
B=("the real Resurrection Church of Kaunas as it stood in 1994, exactly the building in the photographs: a huge stepped 1930s building of DARK RED-BROWN BRICK (not white, not plastered, not concrete), used for forty years as a radio factory. "
 "Architecture to copy exactly: ONE massive very tall square brick tower at the right end, each face with a bundle of long narrow vertical window slits running almost its whole height between thin brick ribs, a pale horizontal concrete band near the top, above the band a short group of slits stepped like organ pipes (tallest in the middle), a flat overhanging cornice, and on top a small low two-step square brick lantern with a thin bare mast. No cross, no spire, no dome, no belfry opening. "
 "Left of the tower a long high central block with a flat roof, a thin pale parapet line and two rows of many small square windows; at the far left end a lower blocky stepped tower. In front of it a lower side aisle with brick buttresses and two rows of large multi-pane rectangular factory windows. Everything has flat roofs with snow. The building is empty and neglected: dark windows, a few broken panes, damp stains on the brick. ")
if __name__=='__main__':
    k=sys.argv[1]; o=D+sys.argv[2]
    if k=='auto':
        P=("Edit reference image 1 (pixel art, a view through a car windscreen at night). Replace ONLY the white church on the hill with "+B+"The photographs (images 2, 3 and 4) show the real building: follow them for shape, proportions, windows and brick colour, but draw it in exactly the pixel art technique, pixel size, night lighting and muted palette of image 1. Seen from the same side as photograph 2 (long side facing left-front, tall tower on the right), placed on the same hill at the same place in the picture, the tower rising to the same height as the old tower, its lower part partly behind the same snowy trees. It is softly lit by moonlight and street glow so the red-brown brick and the window rhythm are clearly recognisable. "
           "Keep EVERYTHING else exactly unchanged: the car interior, windscreen frost, wipers, road, street lamps, hill, trees, apartment blocks, starry sky with snow. No text, no letters.")
        genr.genr(o,'google:4@3','1K',P,[D+'../wxvar/lm_prisikelimo_1k.png',D+'f_spalvota.png',D+'f_1989.png',D+'f_bokstas.png'])
    if k=='orai':
        import run
        from concurrent.futures import ThreadPoolExecutor
        V={'diena':run.GREY,'diena_sauleta':run.SUN,'diena_slapia':run.WETD,'naktis_slapia':run.WETN}
        def go(v): return genr.genr(D+'auto_1__'+v+'.png','google:4@3','0.5K',V[v]+' The big dark red-brown brick building with the tall tower stays exactly the same in shape, windows, size and position; it is empty, no light in its windows.'+run.KEEP,[D+'auto_1.png'])
        with ThreadPoolExecutor(4) as ex: print(list(ex.map(go,V)))
    if k=='k8':
        P=("Edit reference image 1 (pixel art winter night). Replace ONLY the white church on the hill with "+B+"The photographs (images 2 and 3) and the already approved pixel art drawing of the same building (image 4) show it: keep exactly that building, but seen from below, from the same low viewpoint as the old church in image 1: the long side runs to the left behind the bare trees, the tall tower stands at the right end at the same place in the picture as the old tower and reaches the same height. Moonlit brick, clearly readable against the dark sky. A few crows sit on the roof edge. "
           "Keep EVERYTHING else exactly unchanged: wooden houses with lit windows, cars, street lamps, bare trees, crow, snow, sky, pixel size and muted palette. No text, no letters.")
        genr.genr(o,'google:4@3','1K',P,[D+'../trailer/k8.png',D+'f_spalvota.png',D+'f_1989.png',D+'auto_1.png'])
    if k=='zem':
        P=("Reference image 1 is a zoomed-in crop of a pixel-art illustrated map of Kaunas on a snowy winter night in 1994, seen from above with a gentle 3D tilt. Replace whatever stands on the footprint outlined in red with "+B+
           "The photographs (images 2 and 3) and the pixel art drawing (image 4) show the building. Its base must sit exactly on the red-outlined footprint with the same outline and orientation, the tall tower at the same end of the footprint where the outline narrows, rising upwards in the image. Flat roofs covered with snow. Draw it small, detailed and clearly recognisable in exactly the pixel art style, scale, lighting and muted blue-grey night palette of image 1, no light in its windows. "
           "Remove the red outline. Keep EVERYTHING else in image 1 exactly unchanged: same streets, other buildings, trees, snow. No text, no labels.")
        M4='/home/claude/kauno-seseliai/tools/dev/assets/map4/lm/'
        genr.genr(o,'google:4@3','1K',P,[M4+'in_prisikelimo.png',D+'f_spalvota.png',D+'f_1989.png',D+'auto_1.png'])
