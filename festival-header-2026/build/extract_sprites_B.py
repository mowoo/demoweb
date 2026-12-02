"""聖誕 B：拆「大小樹（搖曳）」「小白樹（波浪）」「房子（高矮 Q 彈）」「雪人五官（眨眼／轉頭）」。
輸入 out/xmas-B_clean.png；輸出 out/xmas-B_plate.png、out/sprites/xmasB_*.png、out/sprites/xmasB.json（座標＝1541 寬）。"""
import cv2, numpy as np, json, os
S=2
img=cv2.imread('out/xmas-B_clean.png'); H,W=img.shape[:2]
rgb=cv2.cvtColor(img,cv2.COLOR_BGR2RGB).astype(np.int32)
gray=np.median(rgb[4*S:12*S,820*S:1000*S].reshape(-1,3),axis=0)
print('gray',gray)
isG=(np.abs(rgb-gray).max(axis=2)<=16)
isW=(rgb.min(axis=2)>=238)
# 大面積白（白弧、導覽白帶、跑馬燈膠囊）＝背景
n,lab,st,_=cv2.connectedComponentsWithStats(isW.astype(np.uint8),connectivity=4)
bigW=np.zeros_like(isW)
for i in range(1,n):
    if st[i,4]>6000: bigW|=(lab==i)
nonbg=~(isG|bigW)
os.makedirs('out/sprites',exist_ok=True)
def B(x0,y0,x1,y1): return [int(v*S) for v in (x0,y0,x1,y1)]
sprites=[];cut=np.zeros((H,W),bool)

def comps_in(box,minarea,mask=None):
    x0,y0,x1,y1=box
    m=(nonbg if mask is None else mask)[y0:y1,x0:x1].astype(np.uint8)
    # 連通（8 鄰接，先小幅膨脹把細線連起來）
    md=cv2.dilate(m,np.ones((3,3),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(md,connectivity=8)
    out=[]
    for i in range(1,n):
        if st[i,4]>=minarea:
            out.append((lab==i)&(m>0))
    return out

def save(name,kind,x0,y0,mask_local,pivot,extra=None,src=None):
    ys,xs=np.where(mask_local)
    if len(xs)==0:return
    a0,a1,b0,b1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    m=mask_local[b0:b1,a0:a1]
    sub=(img if src is None else src)[y0+b0:y0+b1,x0+a0:x0+a1]
    a=((m.astype(np.uint8)*255) if kind=='tree' else (cv2.GaussianBlur(m.astype(np.float32),(3,3),0)*255).astype(np.uint8))   # 樹用硬邊，內部接縫才不會有淡邊線
    cv2.imwrite(f'out/sprites/xmasB_{name}.png',np.dstack([sub,a]))
    w=(a1-a0)/S;h=(b1-b0)/S
    px,py={'bottom':(w/2,h),'top':(w/2,0),'center':(w/2,h/2),'none':(0,0)}[pivot]
    d=dict(name=name,kind=kind,src=f'out/sprites/xmasB_{name}.png',x=(x0+a0)/S,y=(y0+b0)/S,w=w,h=h,px=px,py=py)
    if extra:d.update(extra)
    sprites.append(d)
    full=np.zeros((H,W),bool);full[y0+b0:y0+b1,x0+a0:x0+a1]=m;cut[:]|=full

# 大小樹
tb=B(228,14,392,200)
cs=comps_in(tb,3000)
print('tree comps',len(cs))
x0,y0=tb[0],tb[1]
merged=np.zeros_like(cs[0])
for c in cs: merged|=c
ys,xs=np.where(merged)
# 小樹在前、大樹在後：用小樹外形多邊形切開（座標 1541 寬）
poly=np.array([(332,60),(362,60),(366,100),(372,112),(384,128),(390,142),(393,160),(394,184),(394,204),(334,204),(312,190),(309,182),(312,150),(316,130),(320,112),(326,100),(330,88)],np.float32)
pm=np.zeros((H,W),np.uint8);cv2.fillPoly(pm,[(poly*S).astype(np.int32)],1)
pm=pm.astype(bool)[y0:y0+merged.shape[0],x0:x0+merged.shape[1]]
sm=merged&pm
big=merged&~pm
# 小樹蓋住的那一塊大樹：補成橄欖綠，小樹晃開時才不會露空
fp=np.zeros((H,W),np.uint8);cv2.fillPoly(fp,[(np.array([(311,122),(326,138),(341,163),(339,178),(311,178)],np.float32)*S).astype(np.int32)],1)
fillreg=pm&fp.astype(bool)[y0:y0+pm.shape[0],x0:x0+pm.shape[1]]
olive=np.array([63,178,155],np.uint8)   # BGR（橄欖綠）
tmp=img.copy();ys_,xs_=np.where(fillreg);tmp[ys_+y0,xs_+x0]=olive
big|=fillreg
def hullfill(m):
    pts=cv2.findNonZero(m.astype(np.uint8))
    hm=np.zeros(m.shape,np.uint8);cv2.fillConvexPoly(hm,cv2.convexHull(pts),1)
    wl=(isW|nonbg)[y0:y0+m.shape[0],x0:x0+m.shape[1]]
    return m|((hm>0)&wl&~isG[y0:y0+m.shape[0],x0:x0+m.shape[1]])
big=(hullfill(big)&~pm)|fillreg
band=cv2.dilate((~pm).astype(np.uint8),np.ones((41,41),np.uint8)).astype(bool)&pm&merged   # 大樹往小樹底下多延伸 7px，擺動時接縫不露底
big|=band
sm=hullfill(sm)&pm
save('tree1','tree',x0,y0,big,'bottom',dict(ph=0),src=tmp)
save('tree2','tree',x0,y0,sm,'bottom',dict(ph=0))

# 房子：整排一張，執行時切條做高矮波
hb=B(782,25,1165,100)
cs=comps_in(hb,200)
m=np.zeros((hb[3]-hb[1],hb[2]-hb[0]),bool)
for c in cs:m|=c
save('houses','houses',hb[0],hb[1],m,'none')
hx=np.zeros((H,W),bool);hx[hb[1]:hb[3],hb[0]:hb[2]]=m
hx=cv2.dilate(hx.astype(np.uint8),np.ones((13,13),np.uint8)).astype(bool);hx[196:,:]=False;cut|=hx

# 小白樹：左右各 6 棵，逐棵
for side,(a,b) in dict(L=(614,728),R=(1198,1318)).items():
    bx=B(a,108,b,142)
    cs=comps_in(bx,150,mask=(nonbg|isW&~bigW))
    cs=sorted(cs,key=lambda c:np.where(c)[1].min())
    for i,c in enumerate(cs):
        save(f'wt{side}{i}','wtree',bx[0],bx[1],c,'bottom',dict(idx=i+(0 if side=='L' else 6)))

# 雪人：眼睛（小塊深色）單獨成層；其餘五官（鼻、嘴、腮紅、微笑）成一組「轉頭」
sb=B(1366,75,1452,170)
x0,y0,x1,y1=sb
box=img[y0:y1,x0:x1].astype(np.int32)
lum=box.mean(axis=2)
dark=((lum<80)).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(dark,connectivity=8)
eyem=np.zeros(dark.shape,bool)
for i in range(1,n):
    if 60<=st[i,4]<=800: eyem|=(lab==i)
eyed=cv2.dilate(eyem.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
feat=nonbg[y0:y1,x0:x1]&~eyed
feat&=~((lum>185)&((box.max(axis=2)-box.min(axis=2))<40))   # 頸線等淡色細線留在底圖（粉色腮紅要留在五官）
n2,lab2,st2,_=cv2.connectedComponentsWithStats(cv2.dilate(feat.astype(np.uint8),np.ones((3,3),np.uint8)),connectivity=8)
fm=np.zeros(feat.shape,bool)
for i in range(1,n2):
    if st2[i,4]>=30: fm|=((lab2==i)&feat)
# 眼睛逐顆
n3,lab3,st3,_=cv2.connectedComponentsWithStats(eyed.astype(np.uint8),connectivity=8)
for i in range(1,n3):
    save(f'eye{i}','eye',x0,y0,lab3==i,'center')
save('face','face',x0,y0,fm,'none')
print('eyes',n3-1)

# 把挖空區用「列內左右鄰色階梯」補（比 inpaint 乾淨，不會糊）
def row_fill(im,mask):
    out=im.copy()
    for y in range(mask.shape[0]):
        row=mask[y]
        if not row.any():continue
        xs=np.where(row)[0]
        # 分段
        starts=[xs[0]];ends=[]
        for a,b in zip(xs[:-1],xs[1:]):
            if b-a>1: ends.append(a);starts.append(b)
        ends.append(xs[-1])
        for a,b in zip(starts,ends):
            L=im[y,max(0,a-4):max(1,a-1)].mean(axis=0) if a>=2 else im[y,b+2]
            R=im[y,b+2:b+5].mean(axis=0) if b+5<=im.shape[1] else L
            mid=(a+b)//2
            if np.abs(L-R).max()<20: out[y,a:b+1]=(L+R)/2
            else:
                out[y,a:mid+1]=L;out[y,mid+1:b+1]=R
    return out

# plate：所有 sprite 位置挖空後 inpaint
cutd=cv2.dilate(cut.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
plate=row_fill(img.astype(np.float32),cutd).astype(np.uint8)
# 跑馬燈膠囊整個擦掉（改由程式畫出縮小版）
r0=B(722,96,1212,152)
reg=plate[r0[1]:r0[3],r0[0]:r0[2]]
white=(reg.min(axis=2)>=225)
gb=np.array(gray[::-1],np.uint8)
reg[white]=gb
reg[np.abs(reg.astype(int)-gb.astype(int)).max(axis=2)>8]=gb   # 連舊膠囊邊緣的淡邊一起清掉
# 底圖上烤死的雪花點：小白圓（面積小、不在 Logo 範圍）整顆擦掉，改由程式畫動態雪
Wp=(plate.min(axis=2)>=225).astype(np.uint8)
nW,labW,stW,_=cv2.connectedComponentsWithStats(Wp,connectivity=8)
logo=B(392,54,602,134)
removed=0
for i in range(1,nW):
    x,y,w,h,a=stW[i]
    if a<1800 and y+h<166*S and not (x<logo[2] and x+w>logo[0] and y<logo[3] and y+h>logo[1]) and w<60 and h<60:
        m=(labW==i)
        # 避開和大白弧／白帶相連的（它們面積大，本來就不會進來）
        plate[cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)]=np.array(gray[::-1],np.uint8)
        removed+=1
print('baked snow dots removed',removed)
# 設計稿左緣有 2.5px 灰縫（白弧沒貼到邊）：把縫補成白
for y in range(plate.shape[0]):
    if plate[y,8].min()>=250: plate[y,:8]=255
cv2.imwrite('out/xmas-B_plate.png',plate)
json.dump(sprites,open('out/sprites/xmasB.json','w'),indent=0)
print(len(sprites),'sprites')
