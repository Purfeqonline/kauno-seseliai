import sys,os,uuid,json; sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genaudio as GA; from concurrent.futures import ThreadPoolExecutor
ST='Lithuanian language, native clear pronunciation. A tired 39-year-old detective speaking close to the microphone. Low, calm, a little dry irony, quiet tension, natural pace. Leave a clear one second silence at every pause mark.'
T={'rb_batai':'Klausiu: kur buvot šį vakarą? <long pause> Sako: namie, nė kojos iš namų nekėliau. <long pause> Meluoja. Įrodymas – tiesiai prieš tave. <long pause> Radai?',
 'rb_masina':'Keturios mašinos, keturi kaimynai. <long pause> Visi prisiekia: nuo vakar nevažiavau niekur. <long pause> Vienas meluoja. Kuris? <long pause> Radai?',
 'rb_filmas':'Vietoj filmo šįvakar – byla. <long pause> Įtariamieji – televizoriuje. <long pause> Įkalčiai – ant stalo. <long pause> O kaltas – kažkur čia.',
 'rb_svetaine':'Kaunas. Devyniasdešimt ketvirtieji. <long pause> Tiksliau... mūsų svetainė. <long pause> Viena byla. <long pause> Du detektyvai. <long pause> O su kuo spręstum tu?',
 'rb_langas':'Žiūrėk į tą langą. <long pause> Nemirksėk. <long pause> Jis tave pamatė.'}
def go(k):
    u=str(uuid.uuid4()); d=GA.post([{'taskType':'audioInference','taskUUID':u,'model':'google:gemini@3.8-flash-tts','speech':{'text':T[k],'voice':'Enceladus'},'settings':{'style':ST},'outputFormat':'MP3','outputType':'base64Data','deliveryMethod':'async','includeCost':True}])
    if d.get('errors'): print(k,d['errors']); return False
    return GA.poll(k,u,'google:gemini@3.8-flash-tts')
with ThreadPoolExecutor(4) as ex: print(list(ex.map(go,sys.argv[1:] or T)))
