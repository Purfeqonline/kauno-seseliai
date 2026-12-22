import sys; sys.path[:0]=['/home/claude/kauno-seseliai/tools']
import genr,cv2,numpy as np
D='/home/claude/kauno-seseliai/tools/dev/lm2/'
im=cv2.imread('/mnt/user-data/uploads/aab30da5-image.png')[23:744,10:1220]
# 16:9 su dangaus juosta viršuje, kad tilptų dešiniojo sparno viršus
h=int(721*1.16); w=int(h*16/9); c=np.full((h,w,3),(226,205,186),np.uint8); x0=(w-1210)//2; c[h-721:,x0:x0+1210]=im
c[h-721:,:x0]=cv2.resize(im[:,:6],(x0,721)); c[h-721:,x0+1210:]=cv2.resize(im[:,-6:],(w-x0-1210,721)); cv2.imwrite('/tmp/rf3.png',cv2.resize(c,(1376,768)))
P=("Repaint this photograph as detailed high-resolution pixel art: crisp visible square pixels, limited muted palette, painterly pixel shading, noir detective game mood. "
"Trace the building EXACTLY as it stands in the photo: identical camera position, identical perspective, identical silhouette, identical proportions and identical positions of every edge. The building is ASYMMETRICAL and must stay so: "
"the RIGHT wing is close, very tall and huge, leaning in perspective, with a wide front of horizontal slot openings and an overhanging corner bay with a slanted underside; the LEFT wing is much smaller and farther away and turned at a different angle; the main block between them is set back and off-centre to the left, with small square window holes, an open concrete frame below and one low semicircular arch window on its roof line. Do NOT mirror or balance the two wings, do NOT centre the arch. "
"The top of the right wing, cut off by the photo, continues a little higher into the empty sky strip and ends with a sloping roof edge. "
"Change only: a night in winter 1994, dark blue-grey sky with light snowfall, raw stained grey concrete softly lit from below by warm street lamps, all window openings black and empty, an old grey fence of concrete panels and wooden boards in place of the white metal fence, snow on the ground instead of grass and dirt. Remove the person, the goal posts, the sign on the wall and the dark object at the lower right. No text, no letters, no logos, no border.")
genr.genr(D+'respublika_3.png','google:4@3','1K',P,['/tmp/rf3.png'])
a=cv2.imread(D+'respublika_3.png'); cv2.imwrite('/tmp/o.png',np.vstack([cv2.resize(cv2.imread('/tmp/rf3.png'),(1032,576)),cv2.resize(a,(1032,576))]))
