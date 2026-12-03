"""用「原子」把一頁 AI 拆成：挖空後的底圖（plate）＋各物件透明 PNG（向量重繪、3 倍）。
用法：python -I build/scene_build.py xmas-A   （k = xmas-A / xmas-B / ny-B / ny-A）
輸出：out/vec/<k>_plate.png（2 倍）、out/vec/<k>_<物件>.png（3 倍）、out/vec/<k>.json（位置＝1541 寬座標）"""
import sys, json, os, numpy as np, cv2, pymupdf
sys.path.insert(0,'build')
import atoms

OUT='out/vec'; os.makedirs(OUT,exist_ok=True)
PAGE={'xmas-A':0,'xmas-B':1,'ny-B':2,'ny-A':3}

def cin(a,b):  # 原子外框中心在 box 內
    cx=(a['x0']+a['x1'])/2;cy=(a['y0']+a['y1'])/2
    return b[0]<=cx<=b[2] and b[1]<=cy<=b[3]
def bin_(a,b): # 原子外框完全在 box 內
    return a['x0']>=b[0] and a['y0']>=b[1] and a['x1']<=b[2] and a['y1']<=b[3]

def R(box,mode='c',idx=None,f=None,big=None):
    return dict(box=box,mode=mode,idx=idx,f=f,big=big)

def match(a,r):
    if r['idx'] and not (r['idx'][0]<=a['i']<=r['idx'][1]): return False
    ok=cin(a,r['box']) if r['mode']=='c' else bin_(a,r['box'])
    if not ok: return False
    if a['area']>(r['big'] if r['big'] is not None else 9000): return False
    if r['f'] and not r['f'](a): return False
    return True

def run(k,CFG):
    P,info=atoms.get(PAGE[k])
    live=[a for a in info if not a.get('empty')]
    owner={}                # atom i -> ('remove',None) / ('obj',name)
    for rr in CFG['remove']:
        for a in live:
            if a['i'] not in owner and match(a,rr): owner[a['i']]=('remove',None)
    objs=[]
    for name,kind,ids,extra in CFG.get('custom',lambda info,live:[])(info,live):
        ids=[i for i in ids if i not in owner]
        for i in ids: owner[i]=('obj',name)
        objs.append((name,kind,sorted(ids),extra))
    for name,kind,rules,extra in CFG['objects']:
        ids=[]
        for a in live:
            if a['i'] in owner: continue
            if any(match(a,r) for r in rules): ids.append(a['i']);owner[a['i']]=('obj',name)
        objs.append((name,kind,sorted(ids),extra))
    res=[]
    for name,kind,ids,extra in objs:
        if not ids: print('EMPTY',name);continue
        ba=[info[i] for i in ids]
        x0=min(a['x0'] for a in ba)-2;y0=min(a['y0'] for a in ba)-2;x1=max(a['x1'] for a in ba)+2;y1=max(a['y1'] for a in ba)+2
        clip=(max(0,x0),max(0,y0),min(P.W,x1),min(P.H,y1))
        pm=P.render(ids,3,clip=clip);fn=f'{OUT}/{k}_{name}.png';pm.save(fn)
        d=dict(name=name,kind=kind,src=fn.replace('\\','/'),x=clip[0],y=clip[1],w=clip[2]-clip[0],h=clip[3]-clip[1],n=len(ids))
        d.update(extra or {});res.append(d)
    # 特殊：逐字（平色底字原子＋該字的漸層原子，裁到該字外框）
    for sp in CFG.get('letters',[]):
        reg=sp['box']
        cand=[a for a in live if a['i'] not in owner and cin(a,reg) and a['area']<sp.get('gmax',1000)]
        groups={}
        for a in cand:
            key=(round(a['x0']/2),round(a['y0']/2),round(a['x1']/2),round(a['y1']/2))
            groups.setdefault(key,[]).append(a)
        for g in groups.values():
            for a in g: owner[a['i']]=('obj','letter')
        gl=sorted(groups.values(),key=lambda g:(sp['lines'](g[0]),g[0]['x0']))
        cnt={}
        for g in gl:
            ln=sp['lines'](g[0]);cnt[ln]=cnt.get(ln,-1)+1
            x0=min(a['x0'] for a in g)-1;y0=min(a['y0'] for a in g)-1;x1=max(a['x1'] for a in g)+1;y1=max(a['y1'] for a in g)+1
            pm=P.render(sorted(a['i'] for a in g),3,clip=(x0,y0,x1,y1))
            nm=f"{sp['name']}_{ln}{cnt[ln]}";fn=f'{OUT}/{k}_{nm}.png';pm.save(fn)
            res.append(dict(name=nm,kind='letter',line=ln,src=fn.replace(chr(92),'/'),x=x0,y=y0,w=x1-x0,h=y1-y0,n=len(g)))
    # 底圖：其餘原子
    plate_ids=[a['i'] for a in live if a['i'] not in owner]
    pm=P.render(plate_ids,2,alpha=bool(CFG.get('bg')));pm.save(f'{OUT}/{k}_plate.png')
    if CFG.get('bg'):
        from PIL import Image
        fg=Image.open(f'{OUT}/{k}_plate.png').convert('RGBA')
        under=Image.new('RGBA',fg.size,CFG['bg']+(255,));under.alpha_composite(fg);under.convert('RGB').save(f'{OUT}/{k}_plate.png')
    json.dump(res,open(f'{OUT}/{k}.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
    print(k,'objects',len(res),'plate atoms',len(plate_ids),'removed',sum(1 for v in owner.values() if v[0]=='remove'))
    for d in res:print(' ',d['name'],d['kind'],round(d['x']),round(d['y']),round(d['w']),round(d['h']),'n',d['n'])
    return res

# ------------------------------------------------------------------ 聖誕 A
def cfg_xmasA():
    nav=R((320,168,1541,219),big=15000)
    soc=R((1160,105,1525,152),big=15000)
    mq=R((690,36,1095,75),big=15000)
    peach=lambda a:a['col'][0]>170 and a['col'][1]>110
    objs=[]
    objs.append(('star','deco',[R((125,8,160,40))],None))
    objs.append(('tree_green','tree',[R((72,22,214,208),f=lambda a:a['col'][1]>a['col'][0]-10 and a['area']>3000,big=30000)],None))
    objs.append(('tree_red_l','tree',[R((15,60,102,172),f=lambda a:a['col'][0]>60 and a['col'][1]<25 and a['area']>2000)],None))
    objs.append(('tree_red_r','tree',[R((165,40,264,168),f=lambda a:a['col'][0]>60 and a['col'][1]<25 and a['area']>2000)],None))
    for nm,(x0,x1,y0,y1) in dict(bauble1=(410,545,95,170),gift1=(545,642,58,170),gift2=(642,780,76,170),bauble2=(790,872,106,170),ball=(872,930,120,170),gift3=(1018,1155,122,170)).items():
        objs.append((nm,'gift',[R((x0,y0,x1,y1))],None))
    for nm,(x0,x1) in dict(orn1=(1290,1336),orn2=(1335,1362),orn3=(1360,1405),orn4=(1401,1428),orn5=(1429,1474),orn6=(1470,1497)).items():
        objs.append((nm,'orn',[R((x0,0,x1,110))],None))
    return dict(remove=[nav,soc,mq],objects=objs,
                letters=[dict(name='lt',box=(25,55,240,145),gmax=1000,lines=lambda a:'merry' if (a['y0']+a['y1'])/2<100 else 'christmas')])

# ------------------------------------------------------------------ 聖誕 B
def cfg_xmasB():
    gray=lambda a:abs(a['col'][0]-a['col'][1])<6 and abs(a['col'][1]-a['col'][2])<6
    rem=[R((385,170,1541,219),big=15000),R((1180,18,1535,62),big=15000),
         R((0,0,1541,300),idx=(553,565),big=30000),                       # 跑馬燈膠囊（程式另畫）
         R((0,0,1541,166),idx=(0,178),f=lambda a:a['area']<130 and gray(a)),   # 烤死的雪點
         R((0,0,1541,300),idx=(377,481),big=30000)]                      # 其餘小白樹（程式鋪滿）
    def custom(info,live):
        out=[]
        by={a['i']:a for a in live}
        out.append(('tree_big','tree',[i for i in range(482,505) if i in by],None))
        out.append(('tree_small','tree',[i for i in range(505,528) if i in by],None))
        out.append(('wtree','wtree',[i for i in range(372,377) if i in by],None))
        # 房子：以深色煙囪（約 38,59,61；小窄塊）為每間起點
        ids=[a['i'] for a in live if 209<=a['i']<=371]
        starts=[i for i in ids if abs(by[i]['col'][0]-30)<=9 and abs(by[i]['col'][1]-47)<=9 and abs(by[i]['col'][2]-49)<=9 and (by[i]['x1']-by[i]['x0'])<=9 and (by[i]['y1']-by[i]['y0'])>=12]
        for n,st in enumerate(starts):
            end=starts[n+1]-1 if n+1<len(starts) else 371
            out.append((f'house{n:02d}','house',[i for i in ids if st<=i<=end],None))
        out.append(('sm_eyes','eye',[571,572,576,577],None))
        out.append(('sm_face','face',[568,569,570,574,575,578,579],None))
        out.append(('sm_body','body',[567,573,580,581],None))
        return out
    return dict(remove=rem,objects=[],custom=custom)

# ------------------------------------------------------------------ 跨年 B
def cfg_nyB():
    rem=[R((-20,-20,1561,260),idx=(0,0),big=10**7),R((365,176,1490,214),big=15000),R((0,0,1541,60),idx=(4,4),big=15000),
         R((0,0,1541,219),idx=(144,163),big=15000)]                        # 倒數字（連同「距離2027還有」）
    def custom(info,live):
        by={a['i']:a for a in live}
        g=lambda lo,hi:[i for i in range(lo,hi+1) if i in by]
        return [('fw_tl','fw',g(112,142),None),('fw_top','fw',g(65,95),None),('fw_mid','fw',g(34,64),None),
                ('fw_cd','fw',g(164,194),None),('fw_r','fw',g(195,225),None),
                ('t_2027','text',g(96,99),None),('t_new','text',g(100,106),None),('t_happy','text',g(107,111),None),
                ('logo','logo',[229],None),('gold_top','line',[226],None),('gold_bot','line',[227],None),
                ('cd_panel','panel',[143],None),('bg_wave_top','bgwave',[5],None),('bg_wave_right','bgwave',[3],None)]
    return dict(remove=rem,objects=[],custom=custom,bg=(0,0,0))

# ------------------------------------------------------------------ 跨年 A
def cfg_nyA():
    rem=[R((410,168,1530,208),big=15000),R((0,0,1541,219),idx=(34,35),big=15000),R((0,0,1541,219),idx=(32,32),big=15000),
         R((-20,-20,1561,260),idx=(1,1),big=10**7),R((-20,-20,1561,260),idx=(33,33),big=10**7)]
    objs=[]
    objs.append(('logo','logo',[R((28,38,202,106),big=30000)],None))
    for nm,b in dict(fw1=(180,15,240,78),fw2=(104,120,160,172),fw3=(682,34,720,74),fw4=(1198,92,1270,162),fw5=(1286,62,1385,165)).items():
        objs.append((nm,'fw',[R(b)],None))
    objs.append(('t_2027','text',[R((299,50,472,120),big=15000)],None))
    objs.append(('t_happy','text',[R((484,44,736,132),big=15000)],None))

    return dict(remove=rem,objects=objs)

CFGS={'xmas-A':cfg_xmasA,'xmas-B':cfg_xmasB,'ny-B':cfg_nyB,'ny-A':cfg_nyA}
if __name__=='__main__':
    k=sys.argv[1]
    run(k,CFGS[k]())
