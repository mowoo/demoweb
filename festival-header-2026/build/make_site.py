# -*- coding: utf-8 -*-
"""由工程版 index.html 產生客戶版 site.html（頭圖＋客新聞首頁內容）。
改了 index.html 之後重跑本檔即可；index.html 本身不會被動到。
新聞內容抄自 hakkanews.tw 2026-12-03 首頁，圖片直接連官網圖床（不下載、不入庫）。"""
import json, re, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
G = 'https://gcs.hakkanews.tw/'
W = 'https://hakkanews.tw/wp-content/'

LEAD = [
 ('來銅鑼吃「銅鑼燒」！客庄杭菊變身甜點、牛奶冰淇淋', '2026/12/2026-12-03-file-1796271183.webp'),
 ('Pokémon GO Tour明年重返高雄　異色毒貝比初登場', '2026/12/2026-12-03-2026pokemon-go-tour2-1.webp'),
 ('芎林農會玩客語諧音！推「食檬柑夏」等2款冰棒　週末開逛農產市集', '2026/12/2026-12-03-1.webp'),
]
SECTIONS = [
 ('話題', 'fa tiˇ', [
  ('Pokémon GO Tour明年重返高雄　異色毒貝比初登場', '2026/12/2026-12-03-2026pokemon-go-tour2-1.webp', '2026/12/03'),
  ('桃園跨年移師A16站！U:NUS、蕭煌奇、蘇慧倫嗨唱　機捷41HR不打烊', '2026/12/2026-12-02-a16-1.webp', '2026/12/02'),
  ('張惠妹新歌〈不情之請〉曝光　明年唱進台積電', '2026/11/2026-11-27-1-3.webp', '2026/11/27')]),
 ('要聞', 'ieu vunˇ', [
  ('客語通行語上路8年　古秀妃：檢討達標率並研議鼓勵措施', '2026/11/2026-11-30-8.webp', '2026/11/30'),
  ('立院肯定伯公照護站擴至都會　古秀妃：與社團合作落實客家照顧', '2026/11/2026-11-30-2026-1.webp', '2026/11/30'),
  ('選後內閣小改組？張惇涵：任命權在總統、行政團隊不因此怠慢', '2026/03/2026-03-13-596ff2e4-cba1-4148-b67f-7850799f773d0.webp', '2026/11/30')]),
 ('生活', 'senˊ fad', [
  ('泡湯美食搬上火車！台鐵「溫泉尋味便當」金沙豆腐、魷魚螺肉蒜入菜', '2026/12/2026-12-03-496484-1-e1796265748393.webp', '2026/12/03'),
  ('高鐵「自由座閘門管制」有效！未來超尖峰時段視人潮啟動', '2026/12/2026-12-03-2026-1.webp', '2026/12/03'),
  ('【誤導】網傳洛杉磯強風和暴雨如世界末日畫面？非真實災情紀錄！影片實為AI生成', '2026/12/social-cover-1796206483340.webp', '2026/12/03')]),
 ('客庄', 'hagˋ zongˊ', [
  ('來銅鑼吃「銅鑼燒」！客庄杭菊變身甜點、牛奶冰淇淋', '2026/12/2026-12-03-file-1796271183.webp', '2026/12/03'),
  ('芎林農會玩客語諧音！推「食檬柑夏」等2款冰棒　週末開逛農產市集', '2026/12/2026-12-03-1.webp', '2026/12/03'),
  ('花蓮全民運動館啟用　溫水泳池、健身房收費一次看', '2026/12/2026-12-02-12.webp', '2026/12/02')]),
 ('美食旅遊', 'miˊ siid liˊ iuˇ', [
  ('酒釀龍蝦、柿餅鵝湯上桌！煙波滿月樓頂級客家菜 12/1 開吃', '2026/11/2026-11-26-2026-12-1-1-0.webp', '2026/11/26'),
  ('跟著愛豆吃！6間BTS高雄美食地圖：老江紅茶牛奶、銘邦港園、方師傅都上榜', '2026/11/2026-11-23-2026-6bts.webp', '2026/11/23'),
  ('旅展客家館藏小農故事　南投青農靠「人工授粉」種出奇特木鱉果', '2026/11/2026-11-06-0.webp', '2026/11/06')]),
]
HOT = [
 '桃園富岡鐵道藝術生活節　百年伯公廟中廟、楊梅仙草花田一日遊',
 '竹縣敬老愛心卡再擴大156據點　涵蓋農會、藥局及醫療院所',
 '竹縣東興圳光藝節12/5登場　9光影藝術裝置水光交織',
 '佩佩豬聯名！桃園仙草嘉年華12/5開跑　亮點及交通一次看',
 '圓山飯店變身未來旅宿　機器狗、無人車、5G無人機陸空亮相',
 '桃園準公托116年元旦起調高1000元　市府全額補助',
 '客語通行語上路8年　古秀妃：檢討達標率並研議鼓勵措施',
 '116年度客語認證12/1開放報名　全年多梯次應試、未滿19歲免費',
 '徐彩雲／當AI懂客語之後：聲音主權與文化現場',
 '立院大亂鬥！沈伯洋被推墜地緊急送醫　500群眾包圍立院怒吼「拒絕黑箱」',
]
ADS = [
 (W + 'uploads/2024/12/hakkanews.tw-2024-12-25_15-05-18_343562.webp', '講客廣播電臺'),
 (G + '2026/06/2026-06-08-2025-12-12-0.webp', '徵才'),
]

def img(u, alt=''):
    u = u if u.startswith('http') else G + u
    return f'<span class="ph"><img src="{u}" alt="{alt}" loading="lazy" referrerpolicy="no-referrer"></span>'

def main_html():
    slides = ''.join(f'<a href="#" class="sl{" on" if i == 0 else ""}">{img(u, t)}</a>' for i, (t, u) in enumerate(LEAD))
    dots = ''.join(f'<i class="{"on" if i == 0 else ""}"></i>' for i in range(len(LEAD)))
    side = ''.join(f'<a href="#" class="mini">{img(u, t)}</a>' for t, u in LEAD[1:])
    h = ['<main class="site"><div class="col">',
         '<div class="latest"><em>最新</em><div class="tk"><a href="#" id="tk"></a></div></div>',
         f'<div class="lead"><div class="slides">{slides}<div class="dots">{dots}</div></div><div class="minis">{side}</div></div>']
    for name, py, items in SECTIONS:
        cards = ''.join(f'<a href="#" class="card">{img(u, t)}<span class="tx"><h3>{t}</h3><time>{d}</time></span></a>' for t, u, d in items)
        h.append(f'<section><div class="sh"><h2>{name}</h2><u></u><small>{py}</small><hr><span>點我看更多</span></div><div class="grid">{cards}</div></section>')
    h.append('</div><aside>')
    h.append('<div class="hh"><h2>今日熱門新聞</h2><i></i></div>')
    h.append('<div class="tabs2"><b>總覽</b><span>客庄</span><span>生活</span><span>要聞</span><span>美食</span></div><ol>')
    h += [f'<li><a href="#"><b>{i}</b><span>{t}</span></a></li>' for i, t in enumerate(HOT, 1)]
    h.append('</ol>')
    h += [f'<a href="#" class="ad"><img src="{u}" alt="{a}" loading="lazy" referrerpolicy="no-referrer"></a>' for u, a in ADS]
    h.append('</aside></main><footer>客新聞 HakkaNews｜財團法人客家公共傳播基金會</footer>')
    return '\n'.join(h)

CSS = """
/* ===== 客戶版：客新聞內容 ===== */
body{background:#fff;color:#222}
/* 頭圖高度鎖定（Charles 12-03 定 170：寬度對齊內文 1200；官網原值 130） */
:root{--H:170}
.stage{max-width:none;position:relative}
.stage>.hd{width:min(100%,calc(var(--H)*1px*1541/218.5));margin:0 auto}
#side{position:absolute;inset:0;width:100%;height:100%}
.stage>.hd{z-index:1}
.site{max-width:1232px;margin:0 auto;padding:22px 16px 40px;display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:60px}
.site a{color:inherit;text-decoration:none}
.ph{display:block;overflow:hidden;border-radius:4px;background:#eceef0;aspect-ratio:16/9}
.ph img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .5s cubic-bezier(.2,.8,.2,1)}
.site a:hover .ph img{transform:scale(1.05)}
.latest{display:flex;align-items:center;gap:20px;margin-bottom:14px;font-size:19px;min-width:0}
.latest em{font-style:normal;font-weight:700;font-size:16px;background:#f7e14a;padding:5px 22px 5px 14px;clip-path:polygon(0 0,76% 0,100% 50%,76% 100%,0 100%)}
.tk{overflow:hidden;white-space:nowrap;text-overflow:ellipsis;min-width:0;flex:1}
.tk a{display:block;overflow:hidden;text-overflow:ellipsis}
.lead{display:grid;grid-template-columns:2.04fr 1fr;gap:20px;margin-bottom:40px}
.slides{position:relative;min-height:100%;aspect-ratio:4/3;border-radius:4px;overflow:hidden}
.sl{position:absolute;inset:0;opacity:0;pointer-events:none;transition:opacity .6s}
.sl.on{opacity:1;pointer-events:auto}
.sl .ph{height:100%;aspect-ratio:auto}
.dots{position:absolute;left:0;right:0;bottom:12px;display:flex;gap:8px;justify-content:center}
.dots i{width:9px;height:9px;border-radius:50%;background:#fff8}
.dots i.on{background:#35c3f0}
.minis{display:grid;grid-template-rows:1fr 1fr;gap:8px}
.mini .ph{height:100%;aspect-ratio:auto}
section{margin-bottom:34px}
.sh{display:flex;align-items:center;gap:10px;margin-bottom:22px;color:#6b6f74}
.sh h2{font-size:20px}
.sh u{width:0;height:0;border-left:14px solid #f7e14a;border-block:8px solid transparent}
.sh small{font-size:19px;font-weight:700;color:#333}
.sh hr{flex:1;border:0;border-top:1px solid #d5d8dc}
.sh span{font-size:14px;color:#1b8fd0}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:30px 20px}
.card .ph{aspect-ratio:4/3}
.card .tx{display:block;border-left:5px solid #f7e14a;padding-left:12px;margin-top:14px}
.card h3{font-size:20px;font-weight:500;line-height:1.55}
.card time{display:block;font-size:14px;color:#a3a8ae;margin-top:6px}
aside .hh{display:flex;align-items:center;gap:10px;padding:2px 0 14px;border-bottom:1px dashed #ccd}
aside .hh h2{font-size:20px;font-weight:500}
aside .hh i{flex:1;height:16px;background:#ecdcf8}
.tabs2{display:flex;gap:24px;padding:14px 0;color:#889;font-size:15px;border-bottom:1px dashed #ccd}
.tabs2 b{color:#333;border-bottom:3px solid #c48be8}
aside ol{list-style:none;padding:0;margin-bottom:26px}
aside li a{display:flex;gap:10px;padding:12px 0;border-bottom:1px dashed #ccd;font-size:15px;line-height:1.55}
aside li b{flex:none;width:28px;height:28px;border-radius:50%;background:#c48be8;color:#fff;display:grid;place-items:center;font-size:15px}
aside li a:hover span{color:#7d3fb0}
.ad{display:block;margin-bottom:22px}.ad img{width:100%;display:block}
footer{background:#6f8093;color:#fff;text-align:center;padding:34px 16px;font-size:14px}
/* 四案切換：頁面最上方 */
.sw{position:sticky;top:0;z-index:30;background:#fff;border-bottom:1px solid #d6dbe1;padding:10px 16px;display:flex;justify-content:center}
.sw .tabs{flex-wrap:nowrap;white-space:nowrap}
@media (max-width:900px){.site{grid-template-columns:minmax(0,1fr);gap:20px}.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.lead{grid-template-columns:1fr}.minis{grid-template-rows:none;grid-template-columns:1fr 1fr}.sw .tab span,.sw .tab b{display:none}}
"""

JS = """
/* 兩側：把底圖最外緣的直條延伸出去 */
(()=>{
  const st=document.querySelector('.stage'),c=document.createElement('canvas'),bg=document.getElementById('bg'),hd=document.getElementById('hd');
  c.id='side';st.prepend(c);const g=c.getContext('2d');
  const paint=()=>{if(!bg.naturalWidth)return;c.width=st.clientWidth;c.height=hd.clientHeight;
    const L=Math.ceil(hd.offsetLeft)+1,W=bg.naturalWidth,H=bg.naturalHeight,k=Math.max(2,Math.round(W/770));
    if(L>1){g.drawImage(bg,0,0,k,H,0,0,L,c.height);g.drawImage(bg,W-k,0,k,H,c.width-L,0,L,c.height)}};
  bg.addEventListener('load',paint);addEventListener('resize',paint);new ResizeObserver(paint).observe(hd);paint();
})();
/* 最新跑條＋頭條輪播 */
(()=>{
  const list=__LIST__, tk=document.getElementById('tk'), sl=[...document.querySelectorAll('.sl')], dt=[...document.querySelectorAll('.dots i')];
  let i=0,j=0; tk.textContent=list[0];
  const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
  if(calm)return;
  setInterval(()=>{i=(i+1)%list.length;tk.textContent=list[i];tk.animate([{transform:'translateY(100%)',opacity:0},{transform:'none',opacity:1}],{duration:350,easing:'ease-out'})},3600);
  setInterval(()=>{if(document.querySelector('.slides:hover'))return;j=(j+1)%sl.length;sl.forEach((e,k)=>e.classList.toggle('on',k===j));dt.forEach((e,k)=>e.classList.toggle('on',k===j))},4800);
})();
document.querySelectorAll('.site a').forEach(a=>a.addEventListener('click',e=>e.preventDefault()));
"""

def must_sub(pat, repl, s):
    s, n = re.subn(pat, lambda m: repl, s, count=1, flags=re.S)
    if n != 1:
        raise SystemExit('index.html 結構改了，找不到：' + pat)
    return s

s = (root / 'index.html').read_text(encoding='utf-8')
s = must_sub(r'<head>', '<head>\n<script>document.documentElement.style.setProperty("--H",+new URLSearchParams(location.search).get("h")||170)</script>', s)
s = must_sub(r'<title>.*?</title>', '<title>客新聞 HakkaNews｜節慶頭圖</title>', s)
s = must_sub(r'</style>', CSS + '</style>', s)
s = must_sub(r'<div class="bar">.*?</div>\s*<div class="stage">', '<div class="sw"><div class="tabs" role="tablist" id="tabs"></div></div>\n<div class="stage">', s)
s = must_sub(r'\s*<p class="cap">.*?</p>', '', s)
s = must_sub(r'<section class="brief" id="brief"></section>', main_html(), s)
s = must_sub(r'<script src="brief\.js[^"]*"></script>', '<script>function renderBrief(){}</script>', s)
heads = [t for t, _ in LEAD] + HOT[:3]
s = must_sub(r'const HEADLINES=\[.*?\];', 'const HEADLINES=' + json.dumps(heads, ensure_ascii=False) + ';', s)
s = must_sub(r'</body>', '<script>' + JS.replace('__LIST__', json.dumps(heads, ensure_ascii=False)) + '</script>\n</body>', s)
(root / 'site.html').write_text(s, encoding='utf-8')
print('site.html', len(s))
