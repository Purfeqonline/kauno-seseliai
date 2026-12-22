import sys,os,uuid; W=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path[:0]=[W+'../..']
import genaudio as GA
P={'dangtis':('Single flip-top brass petrol lighter lid flicked open: one crisp small metallic click-clink with a short natural ring. Very close microphone, dry quiet room, realistic foley recording. No music, no voice, no ambience.',2),
 'ratukas':('A thumb rolls the small ridged flint wheel of an old petrol lighter once: one short gritty rasping scratch, like a tiny ratchet scrape. Very close microphone, dry quiet room, realistic foley recording. Only one scratch. No music, no voice.',2),
 'liepsna':('A small petrol lighter flame catches: one very soft gentle low puff of air, then a faint quiet flutter of a tiny steady flame. Very close microphone, dry quiet room, subtle realistic foley recording. No music, no voice, no crackling wood.',4)}
for k,(p,d) in P.items():
    if len(sys.argv)<2 or k in sys.argv[1:]: GA.run({'taskType':'audioInference','taskUUID':str(uuid.uuid4()),'model':'mirelo:1@1','positivePrompt':p,'duration':d,'outputType':'base64Data','outputFormat':'WAV','numberResults':1,'includeCost':True},W+k+'.wav')
