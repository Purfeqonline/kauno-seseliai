import sys,os,uuid; W=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path[:0]=[W+'../..']
import genaudio as GA; from concurrent.futures import ThreadPoolExecutor
P={'v1':('zippo lighter opening, metal lid flips open with a click, foley',2),'v2':('Zippo lighter: lid clicks open, then flint wheel strike and flame ignites, close-up foley sound effect',3),'v3':('Zippo lighter: lid clicks open, then flint wheel strike and flame ignites, close-up foley sound effect',3),'v4':('metal lighter lid click open, single sharp metallic clink, silence after',2),'v5':('lighter flint wheel spark and small gas flame whoosh ignition, soft',2)}
def r(k): p,d=P[k]; return GA.run({'taskType':'audioInference','taskUUID':str(uuid.uuid4()),'model':'mirelo:1@1','positivePrompt':p,'duration':d,'outputType':'base64Data','outputFormat':'WAV','numberResults':1,'includeCost':True},W+k+'.wav')
with ThreadPoolExecutor(3) as ex: list(ex.map(r,P))
