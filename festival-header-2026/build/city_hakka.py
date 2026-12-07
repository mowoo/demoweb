"""跨年 A 天際線：拿掉中正紀念堂，換成客庄的美濃東門樓＋敬字亭（客戶 12-07；設計師給的 PNG 在 src/layers/A/）。
輸出 src/layers/A/其他_客庄.png，layers.py 讀這張。"""
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
A='src/layers/A/'
im=np.array(Image.open(A+'其他.png').convert('RGBA'))
H,W=im.shape[:2]
reg=np.zeros((H,W),bool); reg[300:606,713:1100]=True
blue=im[:,:,2].astype(int)
kill=reg&(blue<56)&(im[:,:,3]>25)      # 紀念堂＝最深的藍（山比較淺）
keep=(im[:,:,3]>25)&~kill
lab,n=ndi.label(keep)
for l in range(1,n+1):                 # 紀念堂內部較亮的台階線、窗：山以外的小碎塊一併清掉
    m=lab==l;ys,xs=np.where(m)
    if xs.min()>=700 and xs.max()<=1105 and ys.max()<=607 and (ys.min()>=430 or m.sum()<400): kill|=m
out=im.copy(); out[kill,3]=0
def paste(img,path,cx,bottom,h):
    p=Image.open(path).convert('RGBA'); w=round(p.width*h/p.height); p=p.resize((w,h),Image.LANCZOS)
    c=Image.fromarray(img); c.alpha_composite(p,(round(cx-w/2),bottom-h)); return np.array(c)
out=paste(out,A+'東門樓.png',900,612,292)
out=paste(out,A+'敬字亭.png',1150,612,250)
Image.fromarray(out).save(A+'其他_客庄.png')
bg=Image.new('RGBA',(W,H),(40,90,170,255)); bg.alpha_composite(Image.fromarray(out)); bg.convert('RGB').save('build/_other_hakka.png')
