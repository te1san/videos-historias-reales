import os,sys,json,numpy as np,cv2,onnxruntime as ort
W=os.environ.get('FOTO',os.getcwd()); R=json.load(open(W+'/recortes.json')); so=ort.SessionOptions(); so.intra_op_num_threads=2
s=ort.InferenceSession(os.path.expanduser('~/.cache/historias3d/vision/sam_dec.onnx'),so); K=[(0,255,80),(255,90,0),(0,160,255),(255,0,220),(0,255,255)]; que=sys.argv[1:] or list(R); H=[]
for f in que:
    im=cv2.imread(f'{W}/img/{f}.png'); h,w=im.shape[:2]; k=1024/max(h,w); E=np.load(f'{W}/emb/{f}.npy'); v=im.astype(float)*.45
    for (n,P),c in zip(R[f].items(),K):
        U=np.zeros((h,w),np.float32)-30
        for b,p,q in P:
            c_=np.array(p+q+[b[:2],b[2:]],np.float32); V=h>w; c_=np.stack([c_[:,1],w-1-c_[:,0]],1) if V else c_; n_=len(c_); c_[n_-2:]=np.stack([c_[n_-2:].min(0),c_[n_-2:].max(0)]); c_=c_.astype(np.float32)*k; l=np.array([1]*len(p)+[0]*len(q)+[2,3],np.float32); m=np.zeros((1,1,256,256),np.float32); hm=np.zeros(1,np.float32)
            for _ in range(3): a,i,lo=s.run(None,dict(image_embeddings=E,point_coords=c_[None],point_labels=l[None],mask_input=m,has_mask_input=hm,orig_im_size=np.array([round(684/k),h] if V else [h,w],np.float32))); m=lo[:,:1]; hm=np.ones(1,np.float32)
            U=np.maximum(U,np.rot90(a[0,0][:w],-1) if V else a[0,0])
        np.save(f'{W}/capa/{f}-{n}.npy',U.astype(np.float16)); M=U>0; v[M]=im[M]*.6+np.array(c)*.4; ct,_=cv2.findContours(M.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(v,ct,-1,c,4)
    v=v.clip(0,255).astype(np.uint8); cv2.putText(v,f,(20,70),0,2.2,(255,255,255),5); H.append(cv2.resize(v,(int(w*600/h),600),interpolation=cv2.INTER_AREA)); print(f)
cv2.imwrite(W+'/recortes.jpg',np.hstack([cv2.resize(x,(x.shape[1]*600//x.shape[0],600)) for x in H]))
