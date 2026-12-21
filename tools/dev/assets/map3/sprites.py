import sys
sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genr
from concurrent.futures import ThreadPoolExecutor
BASE=("Use the reference image ONLY for the art style: the same detailed pixel art, the same three-quarter top-down view from above at a steep angle, snow on roofs, warm lit windows, muted dark palette. "
      "Draw ONE single isolated building (a city map landmark icon), centred, filling about 80% of the image, on a completely flat plain solid white background with nothing else around it: no streets, no other houses, no trees, no ground, no shadow on the background. "
      "Kaunas, Lithuania, winter night 1994. No text, no letters, no numbers. The building: ")
S={
 'castle':'the medieval Kaunas Castle: a short ruined red-brick castle with one round brick tower with a pointed conical roof and a piece of brick wall.',
 'townhall':'the white baroque Kaunas Town Hall ("White Swan"): a long white building with a very tall slender white tower with a pointed spire.',
 'cathedral':'Kaunas Cathedral: a large gothic red-brick basilica with a long steep roof and one massive square bell tower.',
 'museum':'the 1930s Vytautas the Great War Museum: a symmetrical light grey modernist museum building with a tall central tower.',
 'cinema':'the 1940 Romuva cinema: a small modernist light plastered building with a tall narrow vertical lit sign panel without letters and a flat canopy over the entrance.',
 'britanika':'an unfinished 14-storey concrete hotel tower abandoned in 1994: bare grey concrete frame, empty window holes, no glass, a rusty construction crane beside it.',
 'respublika':'an unfinished concrete hotel building abandoned in 1994: a wide grey concrete monolith of about 10 storeys with empty window openings, rusty rebars, no glass, a construction fence.',
 'sobor':'the white neo-byzantine St. Michael the Archangel Church (Soboras): a white church with a large blue-green dome, four small domes and a portico with columns.',
 'resurrection':"Christ's Resurrection Church in 1994: a huge white functionalist concrete church with a long flat roof and a very tall slender rectangular white tower, unfinished and grey, with scaffolding on the tower.",
 'hall':'the 1939 Kaunas Sports Hall: a large oval/rounded modernist sports hall with a curved roof and long rows of windows.',
 'station':'the Kaunas railway station of 1953: a long symmetrical neoclassical station building with a central portico and a clock, and two short railway platforms with tracks in front.',
 'barracks':'the old Šančiai army barracks: a long three-storey red-brick 19th century barracks building with a courtyard.',
 'power':'an old Soviet thermal power plant: a large dark industrial hall with two tall striped smoking chimneys.',
 'monastery':'the baroque Pažaislis monastery: a church with a big green copper dome and two towers, enclosed by a low monastery wall with corner towers.',
 'dam':'the Kaunas hydroelectric dam: a long concrete dam with sluice gates across a frozen river and a rectangular power station building on it.',
}
def job(k): return k, genr.genr(f'{k}.png','google:4@3','0.5K',BASE+S[k],['styleref.png'])
names=sys.argv[1:] or list(S)
with ThreadPoolExecutor(5) as ex: print(list(ex.map(job,names)))
