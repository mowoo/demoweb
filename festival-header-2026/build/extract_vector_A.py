"""從 AI 檔拆聖誕 A 的物件（在複製出來的 src/ 檔上做）：Merry Christmas 逐字、三棵聖誕樹、中間禮物與吊球、右上 6 顆吊飾。
AI 內的做法：字、樹、吊飾是「點陣圖＋透明遮罩」，禮物是向量；兩種都處理。
輸出 out/vector/xmasA_*.png（透明、4 倍）＋ xmasA_vector.json（位置＝1541 寬座標）。"""
import pymupdf, json, os
SRC='src/客2027網頁節慶_拆層作業.ai'
OUT='out/vector'; os.makedirs(OUT,exist_ok=True)
S=4
doc=pymupdf.open(SRC); page=doc[0]
draws=page.get_drawings()
infos=page.get_image_info(xrefs=True)

def pix_of(info):
    pm=pymupdf.Pixmap(doc,info['xref'])
    if pm.alpha==0 and info.get('smask',0):
        pm=pymupdf.Pixmap(pm,pymupdf.Pixmap(doc,info['smask']))
    elif pm.alpha==0:
        # 有些圖的遮罩藏在別處：直接用原圖
        pass
    return pm

def draw_vec(sh,x):
    for it in x['items']:
        k=it[0]
        if k=='l': sh.draw_line(it[1],it[2])
        elif k=='c': sh.draw_bezier(it[1],it[2],it[3],it[4])
        elif k=='re': sh.draw_rect(it[1])
        elif k=='qu': sh.draw_quad(it[1])
    sh.finish(fill=x.get('fill'),color=x.get('color'),width=x.get('width') or 1,dashes=x.get('dashes'),
              lineCap=1 if x.get('lineCap') else 0,lineJoin=1 if x.get('lineJoin') else 0,
              closePath=bool(x.get('closePath')),even_odd=bool(x.get('even_odd')),
              fill_opacity=x.get('fill_opacity') if x.get('fill_opacity') is not None else 1,
              stroke_opacity=x.get('stroke_opacity') if x.get('stroke_opacity') is not None else 1)

def inside(r,box,slack=1.5):
    r=pymupdf.Rect(r);return r.x0>=box.x0-slack and r.y0>=box.y0-slack and r.x1<=box.x1+slack and r.y1<=box.y1+slack

def render(name,box,use_img=True,use_vec=True,img_boxes=None,vec_filter=None):
    box=pymupdf.Rect(box)
    nd=pymupdf.open();pg=nd.new_page(width=page.rect.width,height=page.rect.height)
    n=0;used=None
    # 先畫點陣圖（依在檔內的順序），再畫向量（依 seqno）
    if use_img:
        for info in infos:
            if inside(info['bbox'],box) and (img_boxes is None or any(inside(info['bbox'],pymupdf.Rect(b),0.6) for b in img_boxes)):
                try:
                    pg.insert_image(pymupdf.Rect(info['bbox']),pixmap=pix_of(info));n+=1
                    used=pymupdf.Rect(info['bbox']) if used is None else used|pymupdf.Rect(info['bbox'])
                except Exception as e: print('img fail',name,e)
    vecs=[]
    if use_vec:
        vecs=[x for x in draws if x['type'] in('f','s','fs') and inside(x['rect'],box) and pymupdf.Rect(x['rect']).width<90 and (vec_filter is None or vec_filter(x))]
        sh=pg.new_shape()
        for x in vecs: draw_vec(sh,x)
        sh.commit()
        for x in vecs:
            rr=pymupdf.Rect(x['rect']);w=(x.get('width') or 0)/2
            rr=pymupdf.Rect(rr.x0-w,rr.y0-w,rr.x1+w,rr.y1+w);used=rr if used is None else used|rr
    if used is None: print('EMPTY',name);return None
    b=pymupdf.Rect(used.x0-1,used.y0-1,used.x1+1,used.y1+1)&pg.rect
    pix=pg.get_pixmap(matrix=pymupdf.Matrix(S,S),clip=b,alpha=True);pix.save(f'{OUT}/xmasA_{name}.png')
    return dict(name=name,x=b.x0,y=b.y0,w=b.width,h=b.height,src=f'out/vector/xmasA_{name}.png',n_img=n,n_vec=len(vecs))

res=[]
# 1) 逐字：每個字母一張圖
LET={'merry':[(71,57,108,93),(112,66,135,93),(140,66,153,93),(157,66,170,93),(172,67,196,104)],
     'christmas':[(27,105,54,142),(59,103,81,141),(87,115,101,141),(104,105,111,141),(115,115,132,142),(134,108,150,142),(154,115,191,141),(196,115,216,142),(221,115,238,142)]}
for ln,bs in LET.items():
    for i,b in enumerate(bs):
        r=render(f'{ln}{i}',(b[0]-1,b[1]-1,b[2]+1,b[3]+1),use_vec=False)
        if r: r['kind']='letter';r['line']=ln;res.append(r)
# 2) 三棵樹（左紅、右紅、中綠；中綠含頂端金星）
for nm,b in dict(tree_red_l=(16,60,102,172),tree_red_r=(164,40,265,169),tree_green=(72,17,214,208)).items():
    r=render(nm,b,use_vec=(nm=='tree_green'),vec_filter=lambda x:x['seqno']>=730)
    if r: r['kind']='tree';res.append(r)
# 3) 禮物／吊球（向量）
for nm,(x0,x1) in dict(bauble1=(412,545),gift1=(545,642),gift2=(642,780),bauble2=(795,870),ball=(870,930),gift3=(1020,1155)).items():
    r=render(nm,(x0,60,x1,166),use_img=False)
    if r: r['kind']='gift';res.append(r)
# 4) 右上 6 顆吊飾（含繩子）
ORN=dict(orn_big1=(1290,0,1336,101),orn_small1=(1335,0,1362,51),orn_big2=(1360,0,1405,95),orn_small2=(1401,0,1428,38),orn_big3=(1429,0,1474,107),orn_small3=(1470,0,1497,52))
for nm,b in ORN.items():
    r=render(nm,b)
    if r: r['kind']='orn';res.append(r)
json.dump(res,open(f'{OUT}/xmasA_vector.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(res),'objects')
for r in res:print(r['name'],round(r['x']),round(r['y']),round(r['w']),round(r['h']),'img',r['n_img'],'vec',r['n_vec'])
