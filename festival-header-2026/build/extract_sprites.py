"""聖誕 A：把「Merry Christmas 字」「中間禮物／吊球」「右上吊飾」從乾淨底圖拆成透明 sprite，並產生挖空後的 plate。
輸入 out/xmas-A_clean.png（2 倍圖）；輸出 out/xmas-A_plate.png、out/sprites/*.png、out/sprites/xmasA.json（座標已換回 1541 寬）。"""
import cv2, numpy as np, json, os
S=2
img=cv2.imread('out/xmas-A_clean.png')            # BGR
H,W=img.shape[:2]
os.makedirs('out/sprites',exist_ok=True)
rgb=cv2.cvtColor(img,cv2.COLOR_BGR2RGB).astype(np.int32)

# 紅底色（取頂部一條平坦區）；綠帶頂端（掃描 x=1500*S 附近第一個綠色列）
bg=np.median(rgb[4*S:10*S,900*S:1100*S].reshape(-1,3),axis=0)
col=rgb[:,1500*S]
band_top=next(y for y in range(100*S,H) if col[y][1]>col[y][0]+10)
print('bg',bg,'band_top',band_top/S)

# 背景連通區：與紅底近色、且從邊界／綠帶可達
near=(np.abs(rgb-bg).max(axis=2)<=16).astype(np.uint8)
near[band_top:,:]=0
ff=near.copy()*255
mask_bg=np.zeros((H+2,W+2),np.uint8)
seeds=[(5*S,5*S),(W-5*S,5*S),(1000*S,8*S)]
fl=np.zeros((H,W),np.uint8)
n=near.copy()
for sx,sy in seeds:
    if n[sy,sx]:
        cv2.floodFill(n,mask_bg,(sx,sy),2,flags=4)
bgreach=(n==2)
obj_all=(~bgreach); obj_all[band_top:,:]=False       # 非背景＝物件（含內部被圍住的紅色）

def box(x0,y0,x1,y1):
    return [int(v*S) for v in (x0,y0,x1,y1)]
sprites=[]
def add(name,b,mask,pivot,kind,color=None):
    x0,y0,x1,y1=b
    m=mask[y0:y1,x0:x1]
    ys,xs=np.where(m)
    if len(xs)<30: print('skip',name);return
    cx0,cx1,cy0,cy1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    m=m[cy0:cy1,cx0:cx1]; sub=img[y0+cy0:y0+cy1,x0+cx0:x0+cx1]
    if color is None:
        a=(cv2.GaussianBlur(m.astype(np.float32),(3,3),0)*255).astype(np.uint8)
        rgba=np.dstack([sub,a])
    else:
        g=rgb[y0+cy0:y0+cy1,x0+cx0:x0+cx1,1]
        a=(np.clip((g-95)/55.0,0,1)*m*255).astype(np.uint8)
        rgba=np.dstack([np.full_like(sub,0)+np.array(color[::-1],np.uint8),a])
    fn=f'out/sprites/xmasA_{name}.png';cv2.imwrite(fn,rgba)
    X=(x0+cx0)/S;Y=(y0+cy0)/S;w=(cx1-cx0)/S;h=(cy1-cy0)/S
    sprites.append(dict(name=name,kind=kind,src='out/sprites/'+os.path.basename(fn),x=X,y=Y,w=w,h=h,px=pivot[0] if pivot else None,py=pivot[1] if pivot else None))
    return m,(x0+cx0,y0+cy0)

cut=np.zeros((H,W),bool)
def take(name,b,kind,pivot_mode):
    x0,y0,x1,y1=b
    m=np.zeros((H,W),bool); m[y0:y1,x0:x1]=obj_all[y0:y1,x0:x1]
    # 去掉小雜點
    k=m.astype(np.uint8); nlab,lab,st,_=cv2.connectedComponentsWithStats(k,connectivity=8)
    keep=np.zeros_like(m)
    for i in range(1,nlab):
        if st[i,4]>=25: keep|=(lab==i)
    m=keep
    ys,xs=np.where(m[y0:y1,x0:x1]);
    if len(xs)==0:print('empty',name);return
    cx0,cx1,cy0,cy1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    X=(x0+cx0)/S;Y=(y0+cy0)/S;w=(cx1-cx0)/S;h=(cy1-cy0)/S
    if pivot_mode=='bottom': piv=(w/2,h)
    elif pivot_mode=='top': piv=(w/2,0)
    else: piv=(w/2,h/2)
    add(name,b,m,piv,kind); cut[m]=True

# 中間禮物／吊球（依 x 切欄）
for nm,(x0,x1) in dict(bauble1=(412,545),gift1=(545,642),gift2=(642,780),bauble2=(795,870),ball=(870,930),gift3=(1020,1155)).items():
    y0g={'bauble1':95,'gift3':120}.get(nm,58)
    take(nm,box(x0,y0g,x1,band_top/S),'gift','bottom')
# 右上吊飾（含繩）
for nm,(x0,x1,sw) in dict(orn1=(1286,1340,1),orn2=(1342,1362,1),orn3=(1362,1412,1),orn4=(1408,1428,1),orn5=(1428,1472,1),orn6=(1470,1500,1)).items():
    take(nm,box(x0,0,x1,108),'orn','top')

# 文字（兩行）：用桃色鍵出
g=rgb[:,:,1];r=rgb[:,:,0];b_=rgb[:,:,2]
txt=((g>110)&(r>185)&(r-b_>35)&(g-b_>15));
tm=np.zeros_like(txt); tb=box(20,55,250,148); tm[tb[1]:tb[3],tb[0]:tb[2]]=txt[tb[1]:tb[3],tb[0]:tb[2]]
tm=cv2.morphologyEx(tm.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)).astype(bool)
tcol=np.median(rgb[tm].reshape(-1,3),axis=0).astype(int)
print('text color',tcol)
# 逐字：每行依欄投影切
for ln,(y0,y1) in dict(merry=(55*S,100*S),christmas=(100*S,148*S)).items():
    sub=tm[y0:y1]; colp=sub.any(axis=0); xs=np.where(colp)[0]
    # 找出空欄分段
    segs=[];start=None
    for x in range(tb[0],tb[2]):
        if colp[x] and start is None:start=x
        if (not colp[x]) and start is not None:
            segs.append((start,x));start=None
    if start is not None:segs.append((start,tb[2]))
    # 合併過窄／過近的片段（i 的點等已在同欄；僅合併間距<2px）
    merged=[]
    for s in segs:
        if merged and s[0]-merged[-1][1]<3*S/2: merged[-1]=(merged[-1][0],s[1])
        else: merged.append(s)
    print(ln,len(merged),'letters')
    for i,(a,b2) in enumerate(merged):
        m=np.zeros((H,W),bool); m[y0:y1,a:b2]=sub[:,a:b2]
        add(f'{ln}{i}',(a,y0,b2,y1),m,None,'letter',color=tcol)
        sprites[-1]['line']=ln
cut|=cv2.dilate(tm.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)

# plate：物件挖掉。紅底處填紅；文字處（樹）用 inpaint
plate=img.copy()
cutd=cv2.dilate(cut.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
txtd=cv2.dilate(tm.astype(np.uint8),np.ones((7,7),np.uint8))
objonly=cutd&~(txtd.astype(bool))
bgbgr=np.array(bg[::-1],np.uint8)
plate[objonly]=bgbgr
plate=cv2.inpaint(plate,txtd*255,5,cv2.INPAINT_TELEA)
cv2.imwrite('out/xmas-A_plate.png',plate)
json.dump(sprites,open('out/sprites/xmasA.json','w'),indent=0)
print(len(sprites),'sprites')
