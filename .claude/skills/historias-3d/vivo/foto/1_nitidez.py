# Nitidez x2 de cada imagen: img/*.png -> g/
import sys, os, numpy as np, torch, cv2, time, onnxruntime as ort
import torch.nn as nn, torch.nn.functional as F
W=os.environ.get('FOTO',os.getcwd()); M=os.path.expanduser('~/.cache/historias3d/vision'); torch.set_num_threads(2); [os.makedirs(f'{W}/{q}',exist_ok=True) for q in ('g','emb','capa','out')]
L=sorted(f[:-4] for f in os.listdir(W+'/img'))
if True:
    c=[nn.Conv2d(3,64,3,1,1),nn.PReLU(64)]
    for _ in range(32): c+=[nn.Conv2d(64,64,3,1,1),nn.PReLU(64)]
    c+=[nn.Conv2d(64,48,3,1,1)]
    class N(nn.Module):
        def __init__(s): super().__init__(); s.body=nn.ModuleList(c)
        def forward(s,x):
            o=x
            for m in s.body: o=m(o)
            return F.pixel_shuffle(o,4)+F.interpolate(x,scale_factor=4,mode='nearest')
    n=N(); n.load_state_dict(torch.load(M+'/realesr-general-x4v3.pth',weights_only=True,map_location='cpu')['params']); n.eval()
    for f in L:
        t=time.time(); im=cv2.imread(f'{W}/img/{f}.png')[:,:,::-1].astype(np.float32)/255; h,w,_=im.shape; out=np.zeros((h*2,w*2,3),np.float32); T=420; P=16
        with torch.inference_mode():
            for y in range(0,h,T):
                for x in range(0,w,T):
                    y0,x0=max(0,y-P),max(0,x-P); y1,x1=min(h,y+T+P),min(w,x+T+P)
                    r=n(torch.from_numpy(im[y0:y1,x0:x1].copy()).permute(2,0,1)[None]); r=F.avg_pool2d(r,2)[0].permute(1,2,0).numpy()
                    ye,xe=min(h,y+T),min(w,x+T); out[y*2:ye*2,x*2:xe*2]=r[(y-y0)*2:(ye-y0)*2,(x-x0)*2:(xe-x0)*2]
        # mezcla con la original para no perder la textura de la tela
        o=cv2.resize(im,(w*2,h*2),interpolation=cv2.INTER_LANCZOS4); out=np.clip(.65*out+.35*o,0,1)
        cv2.imwrite(f'{W}/g/{f}.png',(out[:,:,::-1]*255).round().astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,2]); print(f,round(time.time()-t,1),flush=True)
