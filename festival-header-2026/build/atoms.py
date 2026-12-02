"""把 AI(PDF) 一頁的內容串流拆成「原子」（一個 q…Q 區塊＝一個形狀／一段漸層／一個筆畫），
每個原子單獨渲染得到：位置（1541 寬座標）、面積、平均色。之後任意挑一組原子即可重繪成透明 PNG。
這是為了處理 get_drawings 看不到的漸層（sh）與點陣圖：它們在串流裡一樣是原子。"""
import pymupdf, re, numpy as np, json, os, sys

SRC='src/客2027網頁節慶_拆層作業.ai'
HDR=b'/OC /MC0 BDC q /Perceptual ri /CS0 cs /CS0 CS '
FTR=b' Q EMC'

class Page:
    def __init__(self,idx):
        self.doc=pymupdf.open(SRC); self.idx=idx
        pg=self.doc[idx]; pg.clean_contents(sanitize=True)
        self.xref=pg.get_contents()[0]
        s=pg.read_contents(); self.s=s
        self.W,self.H=pg.rect.width,pg.rect.height
        self._parse()
    def _parse(self):
        s=self.s
        toks=[(m.start(),m.group()) for m in re.finditer(rb'(?<![\w/.\-])(q|Q)(?![\w])',s)]
        # 建立區塊樹
        root={'s':0,'e':len(s),'k':[]};stack=[root]
        for pos,t in toks:
            if t==b'q':
                n={'s':pos,'e':None,'k':[]};stack[-1]['k'].append(n);stack.append(n)
            else:
                n=stack.pop();n['e']=pos+1
        PAINT=re.compile(rb'(?<![\w/.\-])(f\*?|F|B\*?|b\*?|S|s|sh|Do)(?![\w])')
        W,H=self.W,self.H
        def is_page_clip(n):
            lead=s[n['s']:(n['k'][0]['s'] if n['k'] else n['e'])]
            m=re.search(rb'([\-\d. ]+) re W n',lead)
            if not m: return False
            nums=[float(x) for x in m.group(1).split()[-4:]] if len(m.group(1).split())>=4 else []
            return len(nums)==4 and abs(nums[2])>=W*0.9
        atoms=[]; pref=[]
        FILL=re.compile(rb'((?:/\w+\s+cs\s+)?(?:/\w+|(?:[-\d.]+\s+){1,4})\s*(?:scn|sc|rg|g|k))(?![\w])')
        STRK=re.compile(rb'((?:/\w+\s+CS\s+)?(?:/\w+|(?:[-\d.]+\s+){1,4})\s*(?:SCN|SC|RG|G|K))(?![\w])')
        GS=re.compile(rb'(/\w+\s+gs)')
        LW=re.compile(rb'([-\d.]+\s+w)(?![\w])')
        DASH=re.compile(rb'(\[[^\]]*\]\s*[-\d.]+\s+d)(?![\w])')
        CAP=re.compile(rb'(\d\s+J)(?![\w])')
        JOIN=re.compile(rb'(\d\s+j)(?![\w])')
        state={'f':b'','s':b'','g':b'','w':b'','d':b'','c':b'','j':b''}
        def upd(seg):
            for key,rx in (('f',FILL),('s',STRK),('g',GS),('w',LW),('d',DASH),('c',CAP),('j',JOIN)):
                m=rx.findall(seg)
                if m: state[key]=m[-1]
        def cur(): return b' '.join(v for v in state.values() if v)
        def add(seg): atoms.append(seg);pref.append(cur())
        def loose(a,b):
            seg=s[a:b].strip()
            if not seg: return
            upd(seg)
            if PAINT.search(seg): add(seg)
        def walk(n,flatten):
            pos=n['s']+1 if flatten else n['s']
            if flatten:
                for c in n['k']:
                    loose(pos,c['s'])
                    sub=is_page_clip(c) and len(c['k'])>3
                    if sub: walk(c,True)
                    else: add(s[c['s']:c['e']])
                    pos=c['e']
                loose(pos,n['e']-1)
        # 根層：頁面最外的內容
        pos=0
        for c in root['k']:
            loose(pos,c['s'])
            flat=len(c['k'])>3 and (is_page_clip(c) or any(is_page_clip(g) and len(g['k'])>3 for g in c['k']))
            if flat: walk(c,True)
            else: add(s[c['s']:c['e']])
            pos=c['e']
        loose(pos,len(s))
        self.atoms=atoms;self.pref=pref;self.base=[]
    def render(self,ids,scale=1,clip=None,with_base=False,alpha=True):
        body=b' '.join(b'q '+self.pref[i]+b' '+self.atoms[i]+b' Q' for i in ids)
        self.doc.update_stream(self.xref,HDR+body+FTR)
        pg=self.doc.load_page(self.idx)
        r=pymupdf.Rect(*clip) if clip else pg.rect
        pm=pg.get_pixmap(matrix=pymupdf.Matrix(scale,scale),clip=r,alpha=alpha)
        return pm
    def probe(self,cache):
        res=[]
        for i in range(len(self.atoms)):
            pm=self.render([i],1)
            a=np.frombuffer(pm.samples,np.uint8).reshape(pm.h,pm.w,4)
            m=a[:,:,3]>12
            if not m.any(): res.append(dict(i=i,empty=True));continue
            ys,xs=np.where(m)
            rgb=a[m][:,:3].astype(float);col=[int(v) for v in rgb.mean(axis=0)]
            res.append(dict(i=i,x0=int(xs.min()),y0=int(ys.min()),x1=int(xs.max())+1,y1=int(ys.max())+1,area=int(m.sum()),col=col))
        json.dump(res,open(cache,'w'))
        return res

def get(idx):
    os.makedirs('build/_atoms',exist_ok=True)
    P=Page(idx);cache=f'build/_atoms/page{idx}.json'
    info=json.load(open(cache)) if os.path.exists(cache) else P.probe(cache)
    return P,info

if __name__=='__main__':
    P,info=get(int(sys.argv[1]))
    print(len(P.atoms),'atoms; base segs',len(P.base),'; non-empty',sum(1 for x in info if not x.get('empty')))
