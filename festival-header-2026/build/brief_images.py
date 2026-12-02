"""產生給設計師的標註圖：在乾淨底圖上用編號紅框標出「要單獨拆成圖層的物件」。座標＝1541 寬。"""
import cv2, os
S=2
os.makedirs('out/brief',exist_ok=True)
B={
 'ny-A':[(242,60,278,212),(404,129,482,209),(772,60,1166,146)],
 'ny-B':[(138,12,198,218),(81,93,240,218),(0,147,114,212)],
}
for k,boxes in B.items():
    im=cv2.imread(f'out/{k}_clean.png')
    for i,(x0,y0,x1,y1) in enumerate(boxes,1):
        p0=(int(x0*S),int(y0*S));p1=(int(x1*S),int(y1*S))
        # 黑外框＋黃內框：紅、藍、白底都看得清楚
        cv2.rectangle(im,p0,p1,(0,0,0),8)
        cv2.rectangle(im,p0,p1,(0,235,255),3)
        cv2.rectangle(im,(p0[0]-4,p0[1]-4),(p0[0]+44,p0[1]+38),(0,0,0),-1)
        cv2.rectangle(im,(p0[0]-1,p0[1]-1),(p0[0]+41,p0[1]+35),(0,235,255),-1)
        cv2.putText(im,str(i),(p0[0]+4 if i<10 else p0[0]+0,p0[1]+28),cv2.FONT_HERSHEY_SIMPLEX,0.95,(0,0,0),3,cv2.LINE_AA)
    cv2.imwrite(f'out/brief/{k}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,88])
    print(k,len(boxes))
