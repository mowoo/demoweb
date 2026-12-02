import sys,json,cv2,numpy as np
k=sys.argv[1]
res=json.load(open(f'out/vec/{k}.json',encoding='utf-8'))
S=2
base=cv2.imread(f'out/vec/{k}_plate.png',cv2.IMREAD_UNCHANGED)
bg=np.full(base.shape[:2]+(3,),(150,150,150),np.float32)
canvas=base[:,:,:3].astype(np.float32).copy()
order=sys.argv[2:] if len(sys.argv)>2 else None
pri={'body':0}
for r in sorted(res,key=lambda r:pri.get(r['kind'],1)):
    im=cv2.imread(r['src'],cv2.IMREAD_UNCHANGED)
    im=cv2.resize(im,(int(round(r['w']*S)),int(round(r['h']*S))),interpolation=cv2.INTER_AREA)
    x=int(round(r['x']*S));y=int(round(r['y']*S));h,w=im.shape[:2]
    h=min(h,canvas.shape[0]-y);w=min(w,canvas.shape[1]-x)
    if r['kind']=='gift' and k=='xmas-A': h=min(h,int(165.5*S)-y)
    al=im[:h,:w,3:4]/255.
    canvas[y:y+h,x:x+w]=canvas[y:y+h,x:x+w]*(1-al)+im[:h,:w,:3]*al
cv2.imwrite(f'build/_comp_{k}.png',canvas.astype(np.uint8))
