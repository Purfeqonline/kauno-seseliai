import sys, os
sys.path[:0] = ['/home/claude/kauno-seseliai/tools', '/home/claude/kauno-seseliai/tools/prompts']
import genr
from concurrent.futures import ThreadPoolExecutor
ST = ' Detailed dark moody pixel art, same style as the reference: muted desaturated palette, soft cinematic light, realistic proportions, wide landscape composition. No text, no letters, no readable signs, no watermark.'
SC = {
 'ext_hq': 'Kaunas police headquarters at night in winter: a grey late-Soviet era multi-storey administrative building with a few lit office windows, police cars parked outside with faint blue lights, sodium street lamps, snow on the ground.',
 'ext_aidas': 'Entrance of a 1930s Kaunas modernist concert hall on Laisvės alėja on a snowy December evening: rounded corner facade with long horizontal windows, warm light pouring from tall glass doors, people in winter coats and fur hats arriving, linden trees with snow, old street lamps.',
 'ext_butas': 'A typical interwar Kaunas apartment house in the Žaliakalnis district at night: three-storey plastered building with a lit wooden staircase window, bare trees, a few parked old cars, a small courtyard gate, snow and drizzle.',
 'ext_savivaldybe': 'Kaunas city municipality building on Laisvės alėja at winter dusk: a 1960s modernist administrative building with long ribbon windows, a flagpole with the Lithuanian tricolour flag, people with umbrellas walking past, wet snow, warm street lamps.',
 'ext_archyvas': 'An old red-brick 19th-century archive building on Maironio street in Kaunas at night: a dark back courtyard with a single lamp above a heavy back door, snow on cobblestones, a grey van shadow at the gate.',
 'ext_skydas': 'The yard of a small private security company on the outskirts of Kaunas at night: chain-link fence with barbed wire, a lifting barrier gate, a dark grey windowless van, a two-storey brick office with one lit window, harsh floodlight, snow.',
 'ext_linkuvos': 'An abandoned old wooden house on the edge of the Žaliakalnis district in Kaunas at night: windows boarded up with planks, a wooden gate with a shiny new padlock, fresh van tyre tracks in the snow leading to the gate, bare trees, one distant street lamp. Nothing lying on the ground.',
 'ext_zaliakalnis': 'A quiet street of old wooden villas on Žaliakalnis hill in Kaunas at night in winter: decorative wooden verandas, tall pine trees, old street lamps, snowdrifts; further down the street one villa is blackened by fire, with police tape and a parked police car.',
 'ext_kairys': 'A modern glass-and-concrete office building of a real estate developer by the Nemunas river in Kaunas at night: lit marble reception, a black SUV parked at the entrance, and across the river the old town church towers lit up.',
 'ext_degaline': 'A 24-hour gas station on a wide Soviet-era city avenue (Savanorių prospektas) in Kaunas at night: bright white canopy lights, one red car at the pump, a small shop with a lit window, grey apartment blocks behind, snow, trolleybus wires above the avenue.',
 'ext_darius': 'A used car dealership lot on the outskirts of Vilnius on a grey winter day: rows of second-hand cars with price cards on windscreens, a small glass showroom cabin with flags, slush on asphalt, grey low sky.',
 'ext_notaras': 'A grand 1930s stone building on Laisvės alėja in Kaunas at night: tall windows, one lit window on the fourth floor, a glass entrance door, snow-covered linden trees, wet pavement reflecting lamps.',
 'ext_slezai': 'A large private house of a wealthy family in a Kaunas suburb at night: modern two-storey house behind a trimmed hedge, warm light in the living room window, a dark car in the driveway, fresh snow. Nothing lying on the ground.',
 'court': 'The Kaunas courthouse on a grey winter morning: an interwar stone building with columns and wide stairs, people in dark coats walking up, a few journalists with cameras, snow on the steps.',
 'cemetery': 'Petrašiūnai cemetery in Kaunas in winter: snowy graves and crosses among tall pines, a small group of mourners in black far away, candles in red glass holders glowing on the snow, grey sky.',
 'title_kaunas': 'Panoramic night view of Kaunas from the Aleksotas hill in winter: the confluence of the Nemunas and Neris rivers, the Old Town with the slim white Town Hall tower, the red-brick cathedral and Kaunas castle, church spires, the small Aleksotas funicular car on its rails in the foreground, city lights reflected on the dark river, snow and mist.',
 'tr_trolley': 'View from inside a Kaunas trolleybus at night looking out through a fogged side window with water drops: a blurred snowy street with old buildings, street lamps and shop lights passing by, a yellow handrail and a seat back in the foreground.',
 'tr_taxi': 'View from the back seat of a taxi at night in Kaunas: the driver as a dark silhouette, dashboard glow, and through the windscreen the wipers and a snowy old town street with red tail lights ahead and bridge lights.',
 'tr_highway': 'View through a car windscreen at night on a straight snowy highway through dark pine forest: headlights on the road, oncoming truck lights far away, a blue road sign without readable text, snow flakes in the beams.',
 'tr_day': 'View from inside a Kaunas trolleybus on a grey winter day: through the window a hilly street with old wooden houses and a white church tower on the hill, slush, people waiting at a stop, a handrail in the foreground.',
}
names = sys.argv[1:] or list(SC)
def job(n):
    return n, genr.genr(f's/{n}.png', 'google:4@3', '0.5K', SC[n] + ST, [os.environ.get('REF','ref_land.png')])
with ThreadPoolExecutor(6) as ex:
    print(list(ex.map(job, names)))
