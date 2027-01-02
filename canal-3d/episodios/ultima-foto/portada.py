import sys,re,math,random,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
K='/home/user/videos-historias-reales/.claude/skills/historias-3d/blender/miniatura.py'; src=open(K).read(); W,H=1080,1920
hx=lambda s:tuple(int(s[i:i+2],16) for i in (1,3,5)); COL={'oro':('#fff6a8','#ffcf1f','#f58a00')}
import glob,os
FT=os.path.expanduser('~/.cache/historias3d/fuentes/titulo.ttf')
m=re.search(r"def letras\(im, t\):.*?(?=\n\n\ndef flecha)",src,re.S).group(0); exec(m)
O='out/'; A=lambda n:Image.open(O+n+'.webp').convert('RGBA')
def esc(i,s,rot=0): i=i.resize((round(i.width*s),round(i.height*s)),Image.LANCZOS); return i.rotate(rot,Image.BICUBIC,expand=True) if rot else i
def halo(im,i,x,y,col,g=9,bl=26,f=1.):
    c=Image.new('L',(W,H)); c.paste(i.getchannel('A'),(x,y)); gr=c.filter(ImageFilter.GaussianBlur(g*.5)).point(lambda v:min(255,v*7)); b=c.filter(ImageFilter.GaussianBlur(bl))
    im.paste(Image.new('RGB',(W,H),col),(0,0),b.point(lambda v:int(min(255,v*1.5)*f))); im.paste(Image.new('RGB',(W,H),'#eaffff'),(0,0),gr)
    z=Image.new('RGBA',(W,H)); z.paste(i,(x,y)); im.paste(z,(0,0),z)
# fondo: agua del colegio en morados y turquesa, con rayos
f=Image.open('g/ballena.png').convert('RGB') if 0 else A('cartel-fondo').convert('RGB'); f=f.resize((round(H*f.width/f.height*1.1),round(H*1.1)),Image.LANCZOS).crop((80,60,80+W,60+H)).filter(ImageFilter.GaussianBlur(5)); a=np.asarray(f,np.float32)/255
y,x=np.mgrid[0:H,0:W].astype(np.float32); cx,cy=W*.5,H*.40; an=np.arctan2(y-cy,x-cx); r=np.hypot(x-cx,y-cy)/H
ra=(np.sin(an*23+1)*.5+.5)**5*np.clip(r*2.1,0,1); gl=np.exp(-(r/.34)**2); lu=a.mean(2,keepdims=True)
a=lu*np.array([.42,.16,.85])*1.25*(1-.4*r[...,None])+a*.18+ra[...,None]*np.array([.1,.75,.9])*.55+gl[...,None]*np.array([.15,.85,1.])*.75
im=Image.fromarray((a.clip(0,1)*255).astype('uint8'))
def mete(c,i,x,y,k,rot=0): i=esc(i,k,rot); c.alpha_composite(i,(round(x-i.width/2),round(y-i.height/2)))
E0=A('ecotoca-eco'); 
def brillo(c,x,y,w,h,rot,n):
    z=Image.new('L',c.size); q=ImageDraw.Draw(z); q.ellipse((x-w,y-h,x+w,y+h),fill=255); z=z.rotate(rot,center=(x,y)); 
    for b,f in ((90,1.5),(36,1.3)): g=z.filter(ImageFilter.GaussianBlur(b)).point(lambda v:int(min(255,v*f))); t=Image.new('RGBA',c.size,'#35e0ff'); t.putalpha(ImageChops.multiply(g,c.getchannel('A'))); c.alpha_composite(t)
    t=Image.new('RGBA',c.size,'#ffffff'); t.putalpha(z.filter(ImageFilter.GaussianBlur(2))); c.alpha_composite(t)
brillo(E0,540,1110,66,92,14,0); brillo(E0,872,1178,60,86,14,0)
e=esc(E0,.66,-9); ex,ey=-10,-215; halo(im,e,ex,ey,'#a13cff',8,34)
# foto inclinada y Lia saliendose
fo=A('manos-foto'); fo=esc(fo,960/fo.width*1.0,5); fx,fy=60,850; halo(im,fo,fx,fy,'#19d6ff',7,40)
L0=A('manos-lia'); P=lambda b:(((b[0]+b[2])/2-128)*2,((b[1]+b[3])/2-398)*2)
for n,b,k in (('ojoI',[428,638,503,711],1.28),('ojoD',[528,616,593,692],1.28),('cejaD',[513,600,577,623],1.3)): x0,y0=P(b); mete(L0,A('manos-lia-'+n),x0,y0-(24 if n=='cejaD' else 0),k)
bo=A('cartel-lia-boca'); x0,y0=P([502,713,572,766]); mete(L0,bo,x0-6,y0+10,210/bo.width,8)
q=ImageDraw.Draw(L0)
for tx,ty,r in ((640,672,16),(652,742,12),(893,650,16),(912,722,12)): q.polygon([(tx,ty-r*2.3),(tx-r*.85,ty-r*.3),(tx+r*.85,ty-r*.3)],fill='#d8f8ff'); q.ellipse((tx-r,ty-r,tx+r,ty+r),fill='#d8f8ff'); q.ellipse((tx-r*.5,ty-r*.4,tx,ty+r*.1),fill='#ffffff')
l=esc(L0,1130/L0.width,-3); lx,ly=-50,790; halo(im,l,lx,ly,'#29e6ff',10,30)
d=Image.new('RGBA',(W,H)); q=ImageDraw.Draw(d); random.seed(4)
for i in range(60):
    t=random.random()*6.28; R=random.uniform(560,1080); px,py=540+math.cos(t)*R*.62,1180+math.sin(t)*R*.72; s=random.uniform(5,26)*(R/800)
    if (130<px<880 and 380<py<830) or (420<px<800 and 1050<py<1500): continue
    k=random.random()*6.28; q.polygon([(px+math.cos(k+j*2.1+random.random()*.6)*s*random.uniform(.6,1.5),py+math.sin(k+j*2.1)*s*random.uniform(.6,1.5)) for j in range(3)],fill=random.choice([(255,255,255,240),(150,245,255,230),(60,215,255,210)]))
im.paste(d,(0,0),d); im=im.convert('RGBA'); g=np.linspace(0,1,H)[:,None]; sh=Image.fromarray((np.repeat(np.clip((g-.78)/.22,0,1)**1.2,W,1)*205).astype('uint8')); im.paste(Image.new('RGB',(W,H),'#12041f'),(0,0),sh)
im.save('p0.png'); t={'t':'¡NO ENTRES!','x':.5,'y':.885,'tam':.105,'giro':3}; z=letras(im,t); im=(z or im).convert('RGB')
b=im.resize((W//4,H//4)).point(lambda v:max(0,v-178)*3).filter(ImageFilter.GaussianBlur(9)).resize((W,H),Image.BICUBIC); v=np.asarray(im,np.float32)/255; v=1-(1-v)*(1-np.asarray(b,np.float32)/255*.2); v=v+.14*(v*v*(3-2*v)-v); Image.fromarray((v.clip(0,1)*255).astype('uint8')).save('portada.jpg',quality=95)
