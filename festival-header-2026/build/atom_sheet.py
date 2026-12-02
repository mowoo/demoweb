import sys;sys.path.insert(0,'build')
import atoms,numpy as np,cv2
pg=int(sys.argv[1]);ids=[int(x) for x in sys.argv[2].split(',')]
P,info=atoms.get(pg)
tiles=[]
for i in ids:
    pm=P.render([i],1)
    a=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,4)
    al=a[:,:,3:4]/255.;c=np.full(a.shape[:2]+(3,),(128,128,128),np.float32)
    im=(c*(1-al)+a[:,:,:3]*al).astype(np.uint8)
    im=cv2.resize(im,None,fx=0.5,fy=0.5)
    cv2.putText(im,str(i),(4,14),cv2.FONT_HERSHEY_SIMPLEX,0.5,(255,255,0),1)
    tiles.append(cv2.copyMakeBorder(im,2,2,2,2,cv2.BORDER_CONSTANT,value=(0,0,0)))
rows=[np.hstack(tiles[k:k+3]) for k in range(0,len(tiles),3)]
w=max(r.shape[1] for r in rows)
rows=[cv2.copyMakeBorder(r,0,0,0,w-r.shape[1],cv2.BORDER_CONSTANT) for r in rows]
cv2.imwrite('build/_sheet.png',cv2.cvtColor(np.vstack(rows),cv2.COLOR_RGB2BGR))
