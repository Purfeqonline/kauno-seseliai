import sys,os; sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genr,trailer
from concurrent.futures import ThreadPoolExecutor
O='/home/claude/kauno-seseliai/tools/dev/lm2/'
HEAD=("Reference image 1 shows ONLY the art style. Reference image 2 is an untextured massing model of a REAL building: keep exactly its camera position, perspective, "
 "building proportions, tower position and layout, and turn it into a finished, richly detailed scene in the art style of image 1. ")
P={'respublika':('/tmp/mr.png',"The real unfinished hotel 'Respublika' (the 'ghost' building) on Karaliaus Mindaugo avenue in Kaunas, Lithuania, architect Henrikas Balciunas, construction stopped in 1993, demolished in 2017: a huge heavy long horizontal 13-storey postmodern building shell of raw grey monolithic concrete with some infill walls of bare red brick, "
 "two narrow tall risalits projecting forward from the facade, long horizontal bands of empty black window openings without glass, and one giant semicircular arched window opening recessed into the facade between the two risalits, dark inside. Stained, damp, abandoned, a concrete panel and wire fence, snowy heaps of building rubble, a wide avenue in front. No crane, no lights in the building, eerie ghost-like mood. "),
 'karo':('/tmp/mk.png',"The real Vytautas the Great War Museum on Vienybes square in Kaunas, Lithuania (architects Dubeneckis, Reisonas, Kriksciukaitis, 1936), as in real photographs: a monumental symmetrical "
 "light-grey plastered interwar modernist facade with a row of very tall narrow windows between tall flat pilasters, plain projecting side blocks, wide dark granite stairs to the entrance doors, "
 "and on the LEFT, standing apart, the tall plain square carillon tower with a stepped top and open bell openings, linked to the building by an arcade gallery with arches. "
 "The two dark green boxes on pedestals are the famous pair of large LYING/RESTING cast-metal LIONS with manes on stone pedestals, one on each side of the stairs, facing the viewer: they are the most important foreground detail, big, clearly readable, with snow on their backs. "),
 'britanika':('/tmp/mb.png',"The real unfinished 'Britanika' hotel on Kestucio street in Kaunas, Lithuania, abandoned around 1990, as in real photographs: a long narrow 14-storey slab of raw grey reinforced concrete seen from its street corner, "
 "empty black window and balcony openings, floor slabs and precast concrete panels streaked with rust and damp, some openings bricked up, a low unfinished concrete gallery on pillars along the street, "
 "a rounded stair tower at the far end, a wooden site fence and heaps of rubble in the snow, low pre-war town houses next to it. No crane. ")}
def go(j):
    k,i=j; m,d=P[k]
    return genr.genr(f'{O}{k}_{i}.png','google:4@3','1K',HEAD+d+trailer.STYLE+"night, winter 1994, falling snow, warm street lamps, building softly lit so that it is easy to recognise, nobody in the foreground, no car interior, no text, no letters, wide 16:9.",[trailer.REF,m])
js=[(a.split(':')[0],a.split(':')[1]) for a in sys.argv[1:]]
with ThreadPoolExecutor(4) as ex: print(list(ex.map(go,js)))
