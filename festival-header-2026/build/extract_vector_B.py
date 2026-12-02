"""從 AI 檔（PDF 相容向量）直接拆聖誕 B 的物件：大樹、小樹、每一間房子。
輸入是「複製出來的」src/客2027網頁節慶_拆層作業.ai（原檔不動）。
輸出：out/vector/xmasB_*.png（透明底，4 倍）、*.svg（向量）、xmasB_vector.json（位置＝1541 寬座標）。"""
import pymupdf, json, os, sys
SRC='src/客2027網頁節慶_拆層作業.ai'
OUT='out/vector'; os.makedirs(OUT,exist_ok=True)
S=4
doc=pymupdf.open(SRC); page=doc[1]
draws=page.get_drawings()
by={x['seqno']:x for x in draws}

def union(drs):
    r=None
    for x in drs:
        rr=pymupdf.Rect(x['rect'])
        w=(x.get('width') or 0)/2
        rr=pymupdf.Rect(rr.x0-w,rr.y0-w,rr.x1+w,rr.y1+w)
        r=rr if r is None else r|rr
    return r

def render(drs,name):
    nd=pymupdf.open(); pg=nd.new_page(width=page.rect.width,height=page.rect.height)
    sh=pg.new_shape()
    for x in drs:
        if x['type'] not in ('f','s','fs'): continue
        for it in x['items']:
            k=it[0]
            if k=='l': sh.draw_line(it[1],it[2])
            elif k=='c': sh.draw_bezier(it[1],it[2],it[3],it[4])
            elif k=='re': sh.draw_rect(it[1])
            elif k=='qu': sh.draw_quad(it[1])
        sh.finish(fill=x.get('fill'),color=x.get('color'),width=x.get('width') or 1,
                  dashes=x.get('dashes'),lineCap=1 if x.get('lineCap') else 0,lineJoin=1 if x.get('lineJoin') else 0,
                  closePath=bool(x.get('closePath')),even_odd=bool(x.get('even_odd')),
                  fill_opacity=x.get('fill_opacity') if x.get('fill_opacity') is not None else 1,
                  stroke_opacity=x.get('stroke_opacity') if x.get('stroke_opacity') is not None else 1)
    sh.commit()
    b=union(drs); b=pymupdf.Rect(b.x0-1,b.y0-1,b.x1+1,b.y1+1)&pg.rect
    pix=pg.get_pixmap(matrix=pymupdf.Matrix(S,S),clip=b,alpha=True)
    pix.save(f'{OUT}/xmasB_{name}.png')
    pg.set_cropbox(b)
    open(f'{OUT}/xmasB_{name}.svg','w',encoding='utf-8').write(pg.get_svg_image(text_as_path=True))
    return dict(name=name,x=b.x0,y=b.y0,w=b.width,h=b.height,src=f'out/vector/xmasB_{name}.png',n=len(drs))

res=[]
res.append(render([by[s] for s in range(567,590)],'tree_big'))
res.append(render([by[s] for s in range(590,613)],'tree_small'))

# 房子：從 seq 218 起，以「深色煙囪（0.15,0.23,0.24；8 個節點）」為每間的起點分組
box=pymupdf.Rect(780,25,1170,102)
cand=[x for x in draws if 218<=x['seqno']<567 and pymupdf.Rect(x['rect']).intersects(box)]
groups=[];cur=None
for x in cand:
    f=x.get('fill')
    start=bool(f) and tuple(round(v,2) for v in f)==(0.15,0.23,0.24) and len(x['items'])==8
    if start or cur is None:
        cur=[];groups.append(cur)
    cur.append(x)
print('houses',len(groups))
for i,g in enumerate(groups):
    res.append(render(g,f'house{i:02d}'))
json.dump(res,open(f'{OUT}/xmasB_vector.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print('done',len(res))
