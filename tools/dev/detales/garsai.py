import sys,os,uuid; W=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path[:0]=[W+'../..']
import genaudio as GA; from concurrent.futures import ThreadPoolExecutor
P={'tune':('distant violin tuning up behind a closed door, single instrument playing a few open strings, muffled, small theatre backstage',4),
'espresso':('old espresso coffee machine steam hiss and cups clinking in a cafe, short, a few metres away',4),
'slot':('old mechanical slot machine reels spinning and stopping, a few coins drop, small bar',4),
'pages':('turning old paper pages of a big book in a quiet archive, a cardboard box slides on a metal shelf',4),
'dispatch':('old two way taxi radio: short squelch, static crackle, unintelligible muffled voice, click',4),
'fence':('chain link fence and metal gate rattling in the wind in an empty yard',4),
'copier':('old photocopier makes one copy, scanning hum and paper feed, office',4),
'kettle':('pot of soup gently boiling on an old stove, lid softly rattling, quiet kitchen',4),
'washer':('high pressure water hose spraying a car in a garage, short burst, dripping water after',4),
'embers':('burnt wooden beam creaks and small embers crackle, bits of ash fall, quiet ruin',4),
'pump':('old petrol pump running, mechanical counter ticking, nozzle clunk',4),
'fax':('old fax machine receiving, short beeps and paper feeding, office',4),
'fire':('calm fireplace crackling in a quiet living room',4),
'chime':('grandfather clock strikes two soft chimes in a quiet study, distant room',4),
'cutlery':('quiet restaurant: cutlery on plates, a glass set down on a table, distant',4),
'fridge':('old refrigerator compressor shudders, hums and switches off, small kitchen',4),
'mouse':('mouse scratching behind wooden planks, a board creaks, quiet shed',3),
'dotmatrix':('dot matrix printer prints two short lines, 1990s office',3)}
def r(k): p,d=P[k]; o=W+'ev_'+k+'.wav'; return k,os.path.exists(o) or GA.run({'taskType':'audioInference','taskUUID':str(uuid.uuid4()),'model':'mirelo:1@1','positivePrompt':p,'duration':d,'outputType':'base64Data','outputFormat':'WAV','numberResults':1,'includeCost':True},o)
only=sys.argv[1:]
with ThreadPoolExecutor(3) as ex: print([k for k,v in ex.map(r,[k for k in P if not only or k in only]) if not v])
