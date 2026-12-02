import pymupdf, sys, numpy as np, cv2
SRC=sys.argv[1]; OUT=sys.argv[2]
# (x0,y0,x1,y1, mode)  座標＝AI 畫板 1541 寬座標；mode: h=左右內插 v=上下內插 hv=兩者平均
R={0:('xmas-A',[(335,175,1440,206,'h'),(695,42,1092,73,'hv'),(1165,112,1506,151,'hv')]),
   1:('xmas-B',[(400,180,1512,209,'h'),(765,108,1172,138,'hv'),(1180,20,1532,62,'w')]),
   2:('ny-B',[(370,178,1482,212,'w'),(828,76,1398,132,'w'),(1195,6,1532,48,'w')]),
   3:('ny-A',[(415,170,1526,206,'w'),(905,28,1062,56,'m'),(782,68,1162,132,'g'),(1195,22,1535,62,'w')])}
S=2; G=6
def fill(img,x0,y0,x1,y1,mode):
    x0,y0,x1,y1=[int(v*S) for v in (x0,y0,x1,y1)]
    if mode in ('w','m','g'):
        box=img[y0:y1,x0:x1]
        if mode=='w': m=(box.min(axis=2)>150)
        elif mode=='g': m=((box[:,:,0]>110)&(box[:,:,2]<150)&(box[:,:,0]>box[:,:,2]+30))|(box.min(axis=2)>150)
        else:
            bg=cv2.medianBlur(box,61); m=(np.abs(box.astype(int)-bg.astype(int)).max(axis=2)>28)
        m=cv2.dilate(m.astype(np.uint8)*255,np.ones((11,11),np.uint8))
        img[y0:y1,x0:x1]=cv2.inpaint(box,m,7,cv2.INPAINT_TELEA); return
    f=img.astype(np.float32)
    L=np.median(f[y0:y1,x0-G:x0],axis=1); Rr=np.median(f[y0:y1,x1:x1+G],axis=1)
    T=np.median(f[y0-G:y0,x0:x1],axis=0);  B=np.median(f[y1:y1+G,x0:x1],axis=0)
    w=x1-x0;h=y1-y0
    tx=np.linspace(0,1,w)[None,:,None]; ty=np.linspace(0,1,h)[:,None,None]
    H=L[:,None,:]*(1-tx)+Rr[:,None,:]*tx
    V=T[None,:,:]*(1-ty)+B[None,:,:]*ty
    out={'h':H,'v':V,'hv':(H+V)/2}[mode]
    img[y0:y1,x0:x1]=np.clip(out,0,255).astype(np.uint8)
for i,(name,rs) in R.items():
    d=pymupdf.open(SRC); pm=d[i].get_pixmap(matrix=pymupdf.Matrix(S,S),alpha=False)
    img=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,3).copy()
    for r in rs: fill(img,*r)
    cv2.imwrite(f"{OUT}/{name}_clean.png",cv2.cvtColor(img,cv2.COLOR_RGB2BGR)); print(name,img.shape)
