"""把設計師給的拆層 PNG（src/layers/）對位、縮成 3 倍顯示尺寸，寫進 out/vec/<k>.json。
用法：python -I build/layers.py（要在 scene_build.py 之後跑；可重複執行）
對位數值由原稿剪影／點陣圖比對得出（座標＝1541 寬）。"""
import json,numpy as np,cv2
from PIL import Image
OUT='out/vec'
def load(p): return Image.open(p).convert('RGBA')
def save(k,name,im,x,y,s,crop=None,alpha=1.0):
    """im：原圖；x,y：原圖左上角在設計座標的位置；s：原圖 1px＝幾個設計單位"""
    a=np.array(im)
    ys,xs=np.where(a[:,:,3]>12)
    x0,y0,x1,y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1
    c=im.crop((x0,y0,x1,y1)); w,h=(x1-x0)*s,(y1-y0)*s
    c=c.resize((max(1,round(w*3)),max(1,round(h*3))),Image.LANCZOS)
    if alpha<1: c.putalpha(c.getchannel('A').point(lambda v:int(v*alpha)))
    fn=f'{OUT}/{k}_{name}.png';c.save(fn)
    return dict(name=name,kind='layer',src=fn,x=x+x0*s,y=y+y0*s,w=w,h=h)
def put(k,entries,drop=()):
    p=f'{OUT}/{k}.json';L=json.load(open(p,encoding='utf-8'))
    names={e['name'] for e in entries}|set(drop)
    L=[e for e in L if e['name'] not in names]+entries
    json.dump(L,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
    for e in entries: print(k,e['name'],round(e['x']),round(e['y']),round(e['w']),round(e['h']))

# ---------------- 跨年 A
A='src/layers/A/';SKY_Y=56
others=save('ny-A','l_city',load(A+'其他_客庄.png'),0,SKY_Y+60.3/3,.6775/3,alpha=.78)
t101=save('ny-A','l_101',load(A+'台北101透明剪影.png'),687.6/3,SKY_Y-4.2/3,.720/3,alpha=.8)
# 摩天輪：轉輪＝取最上方乾淨的一格，旋轉複製 26 份（腳架不跟著轉）；腳架＋底座另存
F=np.array(load(A+'摩天輪剪影.png'));H,W=F.shape[:2];HUB=(237,219);N=26;R=214
yy,xx=np.mgrid[0:H+40,0:W+40]
side=2*R+4;C=side//2
big=np.zeros((side,side,4),np.uint8)
pad=cv2.copyMakeBorder(F,side,side,side,side,cv2.BORDER_CONSTANT,value=0)
src=pad[HUB[1]+side-C:HUB[1]+side-C+side, HUB[0]+side-C:HUB[0]+side-C+side].copy()
gy,gx=np.mgrid[0:side,0:side];ang=np.degrees(np.arctan2(gy-C,gx-C));rad=np.hypot(gx-C,gy-C)
sector=(np.abs((ang+90+180)%360-180)<=360/N/2+.8)&(rad<=R)
sec=src.copy();sec[~sector]=0
for i in range(N):
    M=cv2.getRotationMatrix2D((C,C),i*360/N,1)
    r=cv2.warpAffine(sec,M,(side,side),flags=cv2.INTER_LINEAR)
    m=r[:,:,3]>big[:,:,3];big[m]=r[m]
hubr=22;hm=rad<=hubr;big[hm]=src[hm]
legs=np.zeros((H,W),np.uint8)
cv2.line(legs,HUB,(150,402),255,24);cv2.line(legs,HUB,(325,402),255,24);cv2.circle(legs,HUB,20,255,-1)
legs[376:,:]=255
base=F.copy();base[:,:,3]=np.where(legs>0,F[:,:,3],0)
FX,FY,FS=1191.9/3,SKY_Y+213.3/3,.570/3
wheel=save('ny-A','l_wheel',Image.fromarray(big),FX+(HUB[0]-C)*FS,FY+(HUB[1]-C)*FS,FS,alpha=.8)
wheel.update(cx=FX+HUB[0]*FS,cy=FY+HUB[1]*FS,n=N)
fbase=save('ny-A','l_wheelbase',Image.fromarray(base),FX,FY,FS,alpha=.8)
put('ny-A',[others,wheel,fbase,t101],drop=('skyline',))

# ---------------- 跨年 B
B='src/layers/B/'
sun=load(B+'霓虹粉橘同心光環-1.png')
# 圓盤與光圈分開：圓盤＝不透明區的最大圓；光圈＝其餘
a=np.array(sun);op=(a[:,:,3]>215).astype(np.uint8)
d=cv2.distanceTransform(op,cv2.DIST_L2,5);_,r,_,c=cv2.minMaxLoc(d)
gy,gx=np.mgrid[0:a.shape[0],0:a.shape[1]];dist=np.hypot(gx-c[0],gy-c[1])
disc=a.copy();disc[:,:,3]=np.where(dist<=r+1.5,a[:,:,3],0)
ring=a.copy();ring[:,:,3]=np.where(dist>r+1.5,a[:,:,3],0)
SX,SY,SS=-7.3,55.75,.224
e_ring=save('ny-B','l_ring',Image.fromarray(ring),SX,SY,SS)
e_disc=save('ny-B','l_sun',Image.fromarray(disc),SX,SY,SS)
for e in (e_ring,e_disc): e.update(cx=SX+c[0]*SS,cy=SY+c[1]*SS,r=r*SS)
e101=save('ny-B','l_101',load(B+'霓虹色台北101透明剪影-2.png'),124.65,-1.45,.119)
def tight(p,th=40):
    im=load(p);a=np.array(im);ys,xs=np.where(a[:,:,3]>th);return im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
rib=tight(B+'螢光粉橘紫流動彩帶.png');e_rib=save('ny-B','l_ribbon',rib,-30,128,430/rib.width)
band=tight(B+'透明背景彩色波浪絲帶-3.png');e_band=save('ny-B','l_band',band,0,184,900/band.width)
put('ny-B',[e_ring,e_sun if False else e_disc,e101,e_rib,e_band])

# 跨年 B 倒數藍色底：原稿是硬邊矩形，四周羽化成柔光帶（Charles 12/3：「很硬的框」）
a=np.array(load(f'{OUT}/ny-B_cd_panel.png')).astype(np.float32);H,W=a.shape[:2]
def ramp(n,f):
    t=np.clip(np.minimum(np.arange(n),np.arange(n)[::-1])/(n*f),0,1);return t*t*(3-2*t)
a[:,:,3]*=ramp(H,.34)[:,None]*ramp(W,.2)[None,:]
Image.fromarray(a.astype(np.uint8)).save(f'{OUT}/ny-B_cd_panel_soft.png')
p=f'{OUT}/ny-B.json';L=json.load(open(p,encoding='utf-8'))
for e in L:
    if e['name']=='cd_panel': e['src']=f'{OUT}/ny-B_cd_panel_soft.png'
json.dump(L,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=0)

# 跨年 A 倒數底（12-03 客戶新稿）：同樣是硬邊矩形，照跨年 B 的做法羽化（Charles 12/7：「我記得生硬框有修掉」）
a=np.array(load(f'{OUT}/ny-A_cd_panel.png')).astype(np.float32);H,W=a.shape[:2]
a[:,:,3]*=ramp(H,.3)[:,None]*ramp(W,.16)[None,:]
Image.fromarray(a.astype(np.uint8)).save(f'{OUT}/ny-A_cd_panel_soft.png')
p=f'{OUT}/ny-A.json';L=json.load(open(p,encoding='utf-8'))
for e in L:
    if e['name']=='cd_panel': e['src']=f'{OUT}/ny-A_cd_panel_soft.png'
json.dump(L,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
