import numpy as np,cv2,torch,os
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
W=os.path.dirname(os.path.abspath(__file__)); f=TTFont(os.path.expanduser('~/.cache/historias3d/fuentes/mano.woff2')); f.flavor=None; f.save(W+'/mano.ttf')
import json; q=[c for c in json.load(open(W+'/out/cabina.json'))['capas'] if c['n']=='cabina'][0]['caja']; g=np.array(Image.open(W+'/out/cabina-cabina.webp').convert('RGB'))[:,:,::-1]; u=lambda x:int((x-q[0])*2); v=lambda y:int((y-q[1])*2); c=g[v(400):v(1040),u(425):u(690)]; c=cv2.resize(c,(480,1200)); c=np.hstack([c,c[:,::-1]]*2); c=np.clip(c.astype(np.float32)*1.15,0,255); cv2.imwrite(W+'/out/telon.jpg',c,[1,92])
m=cv2.imread(W+'/g/manos.png')[800:1938,660:1580]; cv2.imwrite(W+'/out/fin.jpg',m,[1,93])
h=Image.open(W+'/out/cartel-hoja.webp'); a=np.array(h).astype(np.float32)/255; rgb,al=a[...,:3],a[...,3]; s=.5; sm=cv2.resize(rgb,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); l=sm.mean(2); bg=cv2.medianBlur((l*255).astype(np.uint8),61).astype(np.float32)/255; k=(((l<bg-.13)|(l<.5))&(cv2.resize(al,None,fx=s,fy=s)>.9)).astype(np.uint8); H_,Q_=k.shape; k[:int(.1*H_)]=0; k[int(.93*H_):]=0; k[:,:int(.13*Q_)]=0; k=cv2.dilate(k,np.ones((13,13)))
M=torch.jit.load(os.path.expanduser('~/.cache/historias3d/vision/lama.pt'),map_location='cpu').eval(); hh,ww=(H_+7)//8*8,(Q_+7)//8*8; A=np.pad(sm,((0,hh-H_),(0,ww-Q_),(0,0)),'edge'); B=np.pad(k,((0,hh-H_),(0,ww-Q_))).astype(np.float32)
with torch.inference_mode(): o=M(torch.from_numpy(A).permute(2,0,1)[None].float(),torch.from_numpy(B)[None,None])[0].permute(1,2,0).numpy()[:H_,:Q_]
K=cv2.GaussianBlur(k.astype(np.float32),(0,0),2); K=cv2.resize(np.clip(K*1.5,0,1),(rgb.shape[1],rgb.shape[0]))[...,None]; lim=rgb*(1-K)+cv2.resize(o,(rgb.shape[1],rgb.shape[0]),interpolation=cv2.INTER_CUBIC)*K
T=Image.new('L',(rgb.shape[1]*1,rgb.shape[0]),0); d=ImageDraw.Draw(T); X,Y=rgb.shape[1],rgb.shape[0]
for t,y,z in (('¿QUIÉN LLEVA',.28,165),('TRES DÍAS',.51,232),('CONMIGO?',.74,236)): fo=ImageFont.truetype(W+'/mano.ttf',z); d.text((X*.55,Y*y),t,font=fo,fill=255,anchor='mm',stroke_width=5,stroke_fill=255)
T=T.rotate(3.2,resample=Image.BICUBIC); t=np.array(T).astype(np.float32)[...,None]/255*.94; r=lim*(1-t)+np.array([.06,.06,.1])*t; Image.fromarray((np.dstack([r,al]).clip(0,1)*255).astype(np.uint8)).save(W+'/out/hoja2.webp',quality=93,exact=True)
