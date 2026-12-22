set -e; cd "$(dirname "$0")/../../.."; T=tools/dev/trailer
python3 tools/dev/hd94/garsas.py $T/ziebt.wav 0; python3 tools/dev/hd94/garsas.py $T/ziebt_r.wav -0.22
python3 tools/dev/hd94/sniegas.py; cp tools/dev/hd94/k4_sninga.mp4 $T/k4.mp4; ffmpeg -v error -y -ss 0.22 -i $T/k4.mp4 -vf fps=30 -an -crf 14 $T/k4r.mp4
sed -i 's/\[\$ZI:a\]adelay=33600|33600,volume=[0-9.]*/[$ZI:a]adelay=33600|33600,volume=0.8/' $T/cut.sh; (cd $T && bash cut.sh)
for p in 1 2; do ffmpeg -v error -y -i $T/anonsas.mp4 -t 44.79 -an -c:v libx264 -profile:v high -level 4.0 -preset medium -b:v 850k -maxrate 2500k -bufsize 4000k -pass $p -passlogfile /tmp/2p -pix_fmt yuv420p -g 48 -movflags +faststart zaidimas/media/prolog.mp4; done
ffmpeg -v error -y -i /tmp/prolog_old.mp3 -i $T/ziebt.wav -filter_complex "[1:a]adelay=33600|33600,volume=0.95[z];[0:a][z]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95:level=false[a]" -map "[a]" -b:a 128k zaidimas/snd/prolog.mp3
python3 tools/reels/reels.py treileris 2>&1 | head -1
