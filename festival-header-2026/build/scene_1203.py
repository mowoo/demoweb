# -*- coding: utf-8 -*-
"""12-03 客戶修改稿（src/1203.ai）：第 0 頁＝聖誕 B 加寬版（1966）、第 1 頁＝跨年 A。
用法：python -I build/scene_1203.py   → 之後再跑 python -I build/layers.py"""
import sys, json
sys.path.insert(0,'build')
import atoms, scene_build as sb
from scene_build import R
atoms.SRC='src/1203.ai'

def get(idx):
    P=atoms.Page(idx); cache=f'build/_atoms/new{idx}.json'
    return P, json.load(open(cache))
atoms.get=get
sb.PAGE.update({'xmas-B':0,'ny-A':1})

rng=lambda a,b:list(range(a,b+1))
EVERY=(-50,-50,2050,300)
def rm(a,b): return R(EVERY,idx=(a,b),big=10**7)

def cfg_xb():
    def custom(info,live):
        by={a['i']:a for a in live}
        out=[('tree_big','tree',rng(307,329),None),('tree_small','tree',rng(330,352),None),('wtree','wtree',rng(197,201),None)]
        ids=rng(34,196)
        starts=[i for i in ids if abs(by[i]['col'][0]-30)<=9 and abs(by[i]['col'][1]-47)<=9 and abs(by[i]['col'][2]-49)<=9 and (by[i]['x1']-by[i]['x0'])<=9 and (by[i]['y1']-by[i]['y0'])>=12]
        for n,st in enumerate(starts):
            end=starts[n+1]-1 if n+1<len(starts) else 196
            out.append((f'house{n:02d}','house',rng(st,end),None))
        # 右雪人（零件順序與舊稿相同）
        out+=[('sm_eyes','eye',[397,398,402,403],None),('sm_face','face',[394,395,396,400,401,404,405],None),('sm_body','body',[393,399,406,407],None)]
        # 左雪人
        out+=[('ls_body','ls',[429,435,436,437],None),('ls_face','ls',[430,431,432],None),('ls_eyes','ls',[433,434],None),
              ('ls_scarf','ls',[438,439],None),('ls_hat','ls',rng(440,450),None)]
        # 杯子雪人
        out+=[('cup','cup',rng(409,415),None),('steam1','cup',[416],None),('steam2','cup',[417],None),
              ('cup_head','cup',rng(418,423),None),('cup_hat','cup',rng(424,428),None)]
        return out
    return dict(remove=[rm(5,33),rm(202,306),rm(379,392)],objects=[],custom=custom)

def cfg_a():
    def custom(info,live):
        text=rng(106,170)
        by={a['i']:a for a in live}
        def inbox(i,b):
            a=by[i];cx=(a['x0']+a['x1'])/2;cy=(a['y0']+a['y1'])/2
            return b[0]<=cx<=b[2] and b[1]<=cy<=b[3] and a['area']<=15000
        t27=[i for i in text if i in by and inbox(i,(299,50,472,120))]
        thp=[i for i in text if i in by and inbox(i,(484,44,736,132))]
        fw3=[i for i in text if i in by and inbox(i,(682,24,722,60))]
        return [('logo','logo',[491],None),('fw1','fw',rng(34,105),None),('fw2','fw',rng(171,318),None),('fw3','fw',fw3,None),
                ('t_2027','text',t27,None),('t_happy','text',thp,None),
                ('fw4','fw',rng(319,466),None),('cd_panel','panel',[467],None),('cd_lines','line',[488,489,490],None),
                ('fw5','fw',rng(492,563),None)]
    return dict(remove=[rm(1,1),rm(4,32),rm(468,487)],objects=[],custom=custom)

res=sb.run('xmas-B',cfg_xb())
# 小白樹的位置照設計稿 22 棵
info={a['i']:a for a in get(0)[1]}
xs=[min(info[i]['x0'] for i in range(s,s+5)) for s in range(197,307,5)]
w0=[d for d in res if d['name']=='wtree'][0]
off=w0['x']-xs[0]
for d in res:
    if d['name']=='wtree': d['xs']=sorted(x+off for x in xs)
json.dump(res,open('out/vec/xmas-B.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
sb.run('ny-A',cfg_a())

# 聖誕 B 底圖最右一行像素偏亮（頁緣反鋸齒），用隔壁那行蓋掉，兩側延伸才沒有縫
from PIL import Image
im=Image.open('out/vec/xmas-B_plate.png').convert('RGB'); W,H=im.size
im.paste(im.crop((W-2,0,W-1,H)),(W-1,0)); im.save('out/vec/xmas-B_plate.png')
