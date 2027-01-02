import os,sys,numpy as np,cv2,onnxruntime as ort,time
W=os.environ.get('FOTO',os.getcwd()); so=ort.SessionOptions(); so.intra_op_num_threads=2; so.enable_cpu_mem_arena=False
s=ort.InferenceSession(os.path.expanduser('~/.cache/historias3d/vision/sam_enc.onnx'),so)
for f in sorted(os.listdir(W+'/img')):
    f=f[:-4]; o=f'{W}/emb/{f}.npy'
    if os.path.exists(o): continue
    im=cv2.imread(f'{W}/img/{f}.png')[:,:,::-1]; im=np.rot90(im) if im.shape[0]>im.shape[1] else im; h,w=im.shape[:2]; k=1024/max(h,w); q=np.zeros((684,1024,3),np.float32)+[123.675,116.28,103.53]; t=time.time()
    np.save(o,(q.__setitem__((slice(0,round(h*k)),),cv2.resize(im,(1024,round(h*k)),interpolation=cv2.INTER_AREA)),s.run(None,{'input_image':q.astype(np.float32)})[0])[1]); print(f,round(time.time()-t,1),flush=True)
