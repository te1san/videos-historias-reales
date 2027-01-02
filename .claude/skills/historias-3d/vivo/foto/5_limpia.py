# deja en cada rasgo solo su pieza principal: fuera pedazos de ceja o pelo vecinos
import glob,sys,os,numpy as np,cv2
from PIL import Image
W=os.environ.get('FOTO',os.getcwd())
for f in sorted(x for k in ('ojoI','ojoD','cejaI','cejaD','boca','guino') for x in glob.glob(W+f'/out/*-{k}.webp')):
    a=np.array(Image.open(f).convert('RGBA')); m=(a[...,3]>40).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(m)
    if n<3: continue
    g=1+st[1:,4].argmax(); fuera=m.sum()-st[g,4]
    if 'guino' in f or 'boca' in f and fuera>.25*st[g,4]: print('revisar',f.split('/')[-1],fuera,st[g,4]); continue
    k=cv2.dilate((l==g).astype(np.uint8),np.ones((9,9)))>0; a[...,3]=np.where(k,a[...,3],0); Image.fromarray(a).save(f,quality=94,exact=True); print(f.split('/')[-1],int(fuera))
