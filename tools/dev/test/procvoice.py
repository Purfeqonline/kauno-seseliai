import os, subprocess, glob, re
R='/home/claude/audio/raw'; D='/home/claude/kauno-seseliai/zaidimas/snd'
keys=[]
for f in sorted(glob.glob(R+'/v_*.mp3')):
    k=os.path.basename(f)[2:-4]
    if not re.fullmatch(r'[0-9a-z]+', k): continue
    out=f'{D}/v_{k}.mp3'
    if not os.path.exists(out):
        subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ac','1','-ar','24000','-af','loudnorm=I=-17:TP=-1.5,afade=t=in:d=0.02','-b:a','48k',out])
    keys.append(k)
p='/home/claude/kauno-seseliai/zaidimas/assets.js'; s=open(p).read()
keys=sorted(set(keys)|set(re.search(r"vset = new Set\('([^']*)'",s).group(1).split(',')))  # niekada neišmesti jau įgarsintų
s=s[:s.index('/* VOICES */')]+'/* VOICES */\nGAME.assets.vset = new Set(\'' + ','.join(keys) + '\'.split(\',\'));\n'
open(p,'w').write(s); print(len(keys))
