# Arma las capas: fondo rellenado + cada personaje suelto (x2, con transparencia), su profundidad y su cara limpia con los rasgos aparte
import os,sys,json,time,numpy as np,cv2,torch,onnxruntime as ort
from PIL import Image
from scipy.ndimage import binary_fill_holes
from pymatting import estimate_alpha_cf, estimate_foreground_ml
W=os.environ.get('FOTO',os.getcwd()); M=os.path.expanduser('~/.cache/historias3d/vision'); torch.set_num_threads(2); so=ort.SessionOptions(); so.intra_op_num_threads=2
lama=torch.jit.load(M+'/lama.pt',map_location='cpu').eval(); dep=ort.InferenceSession(M+'/depth.onnx',so)
# de atrás hacia adelante: nombre -> recortes que junta | 'casco' rellena lo tapado | 'quad' cuatro esquinas | 'resta' le quita otras
_=json.load(open(W+'/capas.json')); S,C=_['capas'],_['rasgos']; os.makedirs(W+'/out',exist_ok=True)
def pinta(im,ma): # im 0..1 RGB, ma bool: rellena lo que había detrás
    h,w=ma.shape; H,Q=(h+7)//8*8,(w+7)//8*8; a=np.pad(im,((0,H-h),(0,Q-w),(0,0)),'edge'); b=np.pad(ma,((0,H-h),(0,Q-w)),'edge').astype(np.float32)
    with torch.inference_mode(): o=lama(torch.from_numpy(a).permute(2,0,1)[None].float(),torch.from_numpy(b)[None,None])[0].permute(1,2,0).numpy()
    return np.where(ma[...,None],o[:h,:w].clip(0,1),im).astype(np.float32)
def prof(im):
    x=((cv2.resize(im,(518,518),interpolation=cv2.INTER_AREA)-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32); return cv2.resize(np.squeeze(dep.run(None,{dep.get_inputs()[0].name:x})[0]),im.shape[1::-1],interpolation=cv2.INTER_CUBIC)
def mate(im,U):
    m=U>0; m=binary_fill_holes(m); n,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8)); big=max(st[1:,4]) if n>1 else 0
    for i in range(1,n):
        if st[i,4]<.012*big: m[l==i]=0
    k=cv2.getStructuringElement(2,(11,11)); k2=cv2.getStructuringElement(2,(15,15)); m8=m.astype(np.uint8); den=cv2.erode(m8,k,borderValue=1); fu=cv2.dilate(m8,k2); T=np.where(den>0,1.,np.where(fu>0,.5,0.)); ys,xs=np.where(fu>0); p=12; y0,y1,x0,x1=max(0,ys.min()-p),ys.max()+p,max(0,xs.min()-p),xs.max()+p
    try: a=estimate_alpha_cf(im[y0:y1,x0:x1].astype(np.float64),T[y0:y1,x0:x1],laplacian_kwargs={'epsilon':1e-5},cg_kwargs={'maxiter':220,'rtol':1e-5})
    except Exception as e: a=cv2.GaussianBlur(m8.astype(np.float64),(0,0),1.2)[y0:y1,x0:x1]
    s=cv2.GaussianBlur(m8.astype(np.float64),(0,0),1.3)[y0:y1,x0:x1]; A=np.zeros(m.shape); A[y0:y1,x0:x1]=np.clip(.75*a+.25*s,0,1); A=np.clip((A-.06)/.88,0,1); return A,m
def guarda(f,rgb,a=None,q=93):
    x=(np.clip(rgb,0,1)*255).round().astype(np.uint8)
    if a is not None: x=np.dstack([x,(np.clip(a,0,1)*255).round().astype(np.uint8)])
    Image.fromarray(x).save(f'{W}/out/{f}.webp',quality=q,method=2,exact=True)
def tapa(d): # quita los huecos de fondo que se cuelan entre mechones
    q=cv2.morphologyEx(d.astype(np.float32),cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(131,131))) if min(d.shape)>260 else cv2.morphologyEx(d.astype(np.float32),cv2.MORPH_CLOSE,np.ones((int(min(d.shape)*.45)|1,)*2)); q=np.maximum(q,np.percentile(q,6)); return cv2.GaussianBlur(q,(0,0),7)
x2=lambda a,i=cv2.INTER_CUBIC: cv2.resize(a.astype(np.float32),None,fx=2,fy=2,interpolation=i)
def gris(f,d): # profundidad 16 bits en dos canales
    v=(np.clip(d,0,1)*65535).round().astype(np.uint16); Image.fromarray(np.dstack([(v>>8).astype(np.uint8),(v&255).astype(np.uint8),np.zeros_like(v,np.uint8)])).save(f'{W}/out/{f}.png',compress_level=3)
for f in sys.argv[1:] or S:
    t=time.time(); im=cv2.imread(f'{W}/img/{f}.png')[:,:,::-1].astype(np.float32)/255; g=cv2.imread(f'{W}/g/{f}.png')[:,:,::-1].astype(np.float32)/255; h,w=im.shape[:2]; D0=prof(im); lo,hi=np.percentile(D0,.3),np.percentile(D0,99.9); D0=np.clip((D0-lo)/(hi-lo),0,1)
    L=S[f]; al=[]; ma=[]
    for n,o in L:
        if 'quad' in o:
            m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.array(o['quad'],np.int32)],1); A=cv2.GaussianBlur(m.astype(np.float64),(0,0),1.); m=m>0
        else:
            U=np.load(f'{W}/capa/{f}-{n}.npy').astype(np.float32)
            for q in o.get('mas',[]): U=np.maximum(U,np.load(f'{W}/capa/{f}-{q}.npy').astype(np.float32))
            if 'recorta' in o: c=np.zeros((h,w),np.uint8); cv2.fillPoly(c,[np.array(o['recorta'],np.int32)],1); U[c==0]=-30
            if o.get('casco'): cs,_=cv2.findContours((U>0).astype(np.uint8),0,1); hu=cv2.convexHull(max(cs,key=cv2.contourArea)); m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[hu],1); A=cv2.GaussianBlur(m.astype(np.float64),(0,0),1.1); m=m>0
            else: A,m=mate(im,U)
        al.append(A); ma.append(m)
    info={'w':w,'h':h,'capas':[]}; ker=cv2.getStructuringElement(2,(25,25)); gordo=lambda ms: cv2.dilate(np.any(ms,0).astype(np.uint8),ker)>0
    if L: q=gordo(ma); B=pinta(im,q); qs=x2(cv2.GaussianBlur(q.astype(np.float32),(0,0),3))[...,None].clip(0,1); G=g*(1-qs)+x2(B).clip(0,1)*qs; G=np.where(x2(q,0)[...,None]>.5,x2(B).clip(0,1),G); db=prof(B)
    else: q=np.zeros((h,w),bool); G=g; db=prof(im)
    v=~q if (~q).sum()>5000 else np.ones_like(q); a_,b_=np.polyfit(db[v],D0[v],1); guarda(f'{f}-fondo',G,q=92); gris(f'{f}-fondo-z',db*a_+b_)
    for i,(n,o) in enumerate(L):
        de=[m for m in ma[i+1:] if (m&ma[i]).any()]; I,IG,dz=im,g,D0
        if de:
            z=gordo(de); I=pinta(im,z); zz=x2(z,0)[...,None]>.5; IG=np.where(zz,x2(I).clip(0,1),g); d1=prof(I); vv=ma[i]&~z
            if vv.sum()>2000: a_,b_=np.polyfit(d1[vv],D0[vv],1); dz=np.where(z,d1*a_+b_,D0)
        cara=C.get(f'{f}.{n}'); R=None
        if cara:
            br=cara.get('brilla'); F=np.zeros((h,w),bool); gr=cv2.cvtColor((I*255).astype(np.uint8),cv2.COLOR_RGB2LAB).astype(np.float32); cj={k:v for k,v in cara.items() if k!='brilla'}
            for k,(x0,y0,x1,y1) in cj.items():
                P=gr[y0:y1,x0:x1]
                if br: u=P[...,0]>70
                else: ref=np.median(P[P[...,0]>np.percentile(P[...,0],55)],0); dd=np.abs(P-ref); u=(dd[...,0]>34)|(dd[...,1]>16)|(dd[...,2]>26)
                F[y0:y1,x0:x1]|=cv2.dilate(u.astype(np.uint8),cv2.getStructuringElement(2,(25,25) if br else (9,9)))>0
            lim=pinta(I,F); ff=x2(cv2.GaussianBlur(cv2.dilate(F.astype(np.uint8),np.ones((3,3))).astype(np.float32),(0,0),1))[...,None].clip(0,1); LG=IG*(1-ff)+x2(lim).clip(0,1)*ff
            R={}
            for k,(x0,y0,x1,y1) in cj.items():
                o_,c_=IG[y0*2:y1*2,x0*2:x1*2],LG[y0*2:y1*2,x0*2:x1*2]; df=np.abs(o_-c_).max(2); a=np.clip((df-.05)/(.25 if not br else .5),0,1); ve=np.ones(a.shape,np.float32); e=8; r=np.minimum(np.arange(a.shape[0]),np.arange(a.shape[0])[::-1])[:,None]; s=np.minimum(np.arange(a.shape[1]),np.arange(a.shape[1])[::-1])[None]; a=a*np.clip(np.minimum(r,s)/e,0,1); col=np.clip((o_-c_*(1-a[...,None]))/np.maximum(a[...,None],.05),0,1); guarda(f'{f}-{n}-{k}',col,a,95); R[k]=[x0,y0,x1,y1]
            IG=LG; xs=[v[0] for v in cj.values()]+[v[2] for v in cj.values()]; ys=[v[1] for v in cj.values()]+[v[3] for v in cj.values()]; px,py=40,40; cx=[max(0,min(xs)-px),max(0,min(ys)-py),min(w,max(xs)+px),min(h,max(ys)+py)]
            # piel: por dónde se puede dibujar (el pelo tapa la cara)
            lb=cv2.cvtColor((LG*255).astype(np.uint8),cv2.COLOR_RGB2LAB).astype(np.float32)[cx[1]*2:cx[3]*2,cx[0]*2:cx[2]*2]; x0,y0,x1,y1=cara['boca'] if 'boca' in cara else cara['ojoI']; ref=np.median(cv2.cvtColor((LG[y0*2:y1*2,x0*2:x1*2]*255).astype(np.uint8),cv2.COLOR_RGB2LAB).reshape(-1,3).astype(np.float32),0); dd=np.abs(lb-ref); pi=np.ones(dd.shape[:2],np.float32) if br else ((dd[...,0]<75)&(dd[...,1]<26)&(lb[...,2]>ref[2]-34)).astype(np.float32); pi=cv2.morphologyEx(pi,cv2.MORPH_OPEN,np.ones((9,9))); pi=cv2.morphologyEx(pi,cv2.MORPH_CLOSE,np.ones((13,13))); pi=cv2.GaussianBlur(pi,(0,0),1.5); guarda(f'{f}-{n}-piel',np.ones((*pi.shape,3)),pi); R['caja']=cx
        A2=np.clip(x2(al[i]),0,1); ys,xs=np.where(A2>.004); p=6; x0,x1,y0,y1=max(0,xs.min()-p)//2*2,min(w*2,xs.max()+p)//2*2,max(0,ys.min()-p)//2*2,min(h*2,ys.max()+p)//2*2; IG=estimate_foreground_ml(IG[y0:y1,x0:x1].astype(np.float64),A2[y0:y1,x0:x1].astype(np.float64)) if 'quad' not in o else IG[y0:y1,x0:x1]
        guarda(f'{f}-{n}',IG,A2[y0:y1,x0:x1],93); m=ma[i]; er=cv2.erode(m.astype(np.uint8),np.ones((13,13)))>0; er=er if er.sum()>50 else m
        # la profundidad del borde se copia de adentro, así no se estira hacia el fondo
        dd,la=cv2.distanceTransformWithLabels((~er).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); yy,xx=np.where(er); tab=np.zeros(la.max()+1,np.float32); tab[la[yy,xx]]=dz[yy,xx]; gris(f'{f}-{n}-z',tapa(tab[la][y0//2:y1//2,x0//2:x1//2])); info['capas'].append(dict(n=n,caja=[x0/2,y0/2,x1/2,y1/2],cara=R))
    json.dump(info,open(f'{W}/out/{f}.json','w')); print(f,round(time.time()-t),'s',flush=True)
