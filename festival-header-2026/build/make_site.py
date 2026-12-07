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
.stage{max-width:none;position:relative;overflow:hidden}
.stage>.hd{z-index:1}
#side{position:absolute;inset:0;width:100%;height:100%}
#sidefx{position:absolute;left:0;top:0;width:100%;height:calc(var(--H)*1px);z-index:2;pointer-events:none;display:none}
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
/* 聖誕兩案：整頁底色變淡冰藍，整頁飄雪（客戶 12-07：「想讓網站底色像去年一樣能飄雪」） */
body{transition:background-color .6s}
body.xmas{background:#e6eef2}
#snowbg{position:fixed;inset:0;width:100%;height:100%;z-index:0;pointer-events:none;opacity:0;transition:opacity .6s}
body.xmas #snowbg{opacity:1}
.stage,.site,footer{position:relative;z-index:1}
/* 四案切換：頁面最上方 */
.sw{position:sticky;top:0;z-index:30;background:#fff;border-bottom:1px solid #d6dbe1;padding:10px 16px;display:flex;justify-content:center}
.sw .tabs{flex-wrap:nowrap;white-space:nowrap}
@media (max-width:900px){.site{grid-template-columns:minmax(0,1fr);gap:20px}.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.lead{grid-template-columns:1fr}.minis{grid-template-rows:none;grid-template-columns:1fr 1fr}.sw .tab span,.sw .tab b{display:none}}
"""

JS = """
/* 版面：高度鎖定。加寬稿（聖誕 B）讓右側 1541 對齊內文，左邊延伸段向外長，窄螢幕裁左段 */
/* 兩側：聖誕 B 接著畫飄雪與地面小白樹；其他三案把底圖最外緣的直條延伸出去 */
(()=>{
  const st=document.querySelector('.stage'),c=document.createElement('canvas'),bg=document.getElementById('bg'),hd=document.getElementById('hd');
  c.id='side';st.prepend(c);const g=c.getContext('2d');
  const H=+getComputedStyle(document.documentElement).getPropertyValue('--H')||170;
  const layout=()=>{const sw=st.clientWidth,s=Math.min(H,sw*218.5/1541)/218.5,w=DW*s,ext=(DW-1541)*s;
    let left=(sw-1541*s)/2-ext; if(sw>=w)left=Math.max(0,Math.min(left,sw-w));
    hd.style.width=w+'px';hd.style.marginLeft=left+'px'};
  const fl=Array.from({length:900},()=>{const big=Math.random()<.12;return{u:Math.random(),y:Math.random()*170,r:big?2.8+Math.random()*1.8:.9+Math.random()*1.4,v:big?26+Math.random()*14:10+Math.random()*18,w:.4+Math.random(),p:Math.random()*6.28}});
  const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
  let raf=0,last=0,t0=performance.now();
  const size=()=>{const r=devicePixelRatio||1,W=Math.round(st.clientWidth*r),h=Math.round(hd.clientHeight*r);if(c.width!==W||c.height!==h){c.width=W;c.height=h}return r};
  /* 每一列取邊緣 80px 的中位數色：光點、流星線不會被拉成橫條 */
  let strip=null,stripSrc='';
  const mkStrip=()=>{const W=bg.naturalWidth,h=bg.naturalHeight;
    const t=document.createElement('canvas');t.width=80;t.height=h;const tg=t.getContext('2d',{willReadFrequently:true});
    return [0,W-80].map(sx=>{const o=document.createElement('canvas');o.width=1;o.height=h;const og=o.getContext('2d'),out=og.createImageData(1,h);tg.clearRect(0,0,80,h);tg.drawImage(bg,sx,0,80,h,0,0,80,h);const d=tg.getImageData(0,0,80,h).data;
      for(let y=0;y<h;y++){for(let ch=0;ch<3;ch++){const v=[];for(let x=0;x<80;x++)v.push(d[(y*80+x)*4+ch]);v.sort((a,b)=>a-b);out.data[y*4+ch]=v[40]}out.data[y*4+3]=255}
      og.putImageData(out,0,0);return o})};
  const edges=()=>{if(!bg.naturalWidth)return;size();g.setTransform(1,0,0,1,0,0);
    if(stripSrc!==bg.src){strip=mkStrip();stripSrc=bg.src}
    const r=devicePixelRatio||1,L=Math.ceil(hd.offsetLeft*r)+1,R=Math.floor((hd.offsetLeft+hd.offsetWidth)*r)-1;
    if(L>1)g.drawImage(strip[0],0,0,L,c.height);if(c.width-R>1)g.drawImage(strip[1],R,0,c.width-R,c.height)};
  const winter=now=>{
    if(!hd.clientWidth)return;   // 手機版時桌機頭圖是藏起來的
    const r=size(),dt=Math.min(.05,(now-(last||now))/1000);last=now;const t=(now-t0)/1000;
    const u=hd.clientWidth/DW,x0=-hd.offsetLeft/u,x1=x0+st.clientWidth/u;
    g.setTransform(1,0,0,1,0,0);g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);
    g.setTransform(r*u,0,0,r*u,hd.offsetLeft*r,0);
    g.fillStyle='#91aab0';g.fillRect(x0-2,-2,x1-x0+4,170.6);
    const w=vget('xmas-B','wtree');if(w)groundTrees(g,w,sideTreeXs(x0-40,x1+40),t);
    g.fillStyle='#fff';
    const span=x1-x0;
    for(const f of fl){f.y+=f.v*dt;if(f.y>170){f.y=-4;f.u=Math.random()}
      const x=x0+f.u*span+Math.sin(t*f.w+f.p)*10;if(x>8&&x<DW-8)continue;
      if(f.y<166){g.globalAlpha=.6+.35*Math.min(1,f.r/3.4);g.beginPath();g.arc(x,f.y,f.r,0,7);g.fill()}}
    g.globalAlpha=1;
  };
  const loop=now=>{winter(now);raf=requestAnimationFrame(loop)};
  /* 跨年 A：兩側空白處也放慢動作煙火（畫在頭圖上方的透明畫布，加亮混合，跨進頭圖的部分會和原本的煙火疊在一起） */
  const fc=document.createElement('canvas');fc.id='sidefx';st.appendChild(fc);const fg=fc.getContext('2d');
  let fraf=0,flast=0,field=null;
  const zones=()=>{const u=hd.clientWidth/DW,x0=-hd.offsetLeft/u,x1=x0+st.clientWidth/u,z=[];
    if(x0<-30)z.push([x0+15,Math.min(40,x0+460),8,165]);
    if(x1>DW+30)z.push([Math.max(DW-40,x1-460),x1-15,8,165]);return z};
  /* 頭圖邊緣的接縫：把兩側底色直條在頭圖內側 90 單位內淡出，蓋掉明暗落差（Charles 12-07：「這裡還是有切斷感」） */
  let seam=null,seamKey='';
  const mkSeam=(r,u)=>{const key=[fc.width,fc.height,hd.offsetLeft,hd.clientWidth,stripSrc].join();if(key===seamKey)return;seamKey=key;seam=null;
    if(!strip||stripSrc!==bg.src)return;
    const sw=Math.round(90*u*r),h=fc.height,L=Math.round(hd.offsetLeft*r),R=Math.round((hd.offsetLeft+hd.clientWidth)*r);
    const one=(img,left)=>{const o=document.createElement('canvas');o.width=sw;o.height=h;const q=o.getContext('2d');q.drawImage(img,0,0,sw,h);
      const gr=q.createLinearGradient(0,0,sw,0);gr.addColorStop(left?0:1,'rgba(0,0,0,.9)');gr.addColorStop(left?1:0,'rgba(0,0,0,0)');
      q.globalCompositeOperation='destination-in';q.fillStyle=gr;q.fillRect(0,0,sw,h);return o};
    seam=[];if(L>1)seam.push([one(strip[0],true),L]);if(fc.width-R>1)seam.push([one(strip[1],false),R-sw])};
  const fxLoop=now=>{const dt=Math.min(.05,(now-(flast||now))/1000);flast=now;
    const r=devicePixelRatio||1,u=hd.clientWidth/DW;
    if(fc.width!==Math.round(st.clientWidth*r)||fc.height!==Math.round(hd.clientHeight*r)){fc.width=Math.round(st.clientWidth*r);fc.height=Math.round(hd.clientHeight*r)}
    fg.setTransform(1,0,0,1,0,0);fg.clearRect(0,0,fc.width,fc.height);
    mkSeam(r,u);if(seam)for(const [o,x] of seam)fg.drawImage(o,x,0);
    fg.setTransform(r*u,0,0,r*u,hd.offsetLeft*r,0);
    field(dt);fraf=requestAnimationFrame(fxLoop)};
  const refresh=()=>{cancelAnimationFrame(raf);cancelAnimationFrame(fraf);flast=0;layout();
    const ny=hd.dataset.k==='ny-A';fc.style.display=ny?'block':'none';
    if(ny&&!field)field=makeFwField(fg,zones);
    if(hd.dataset.k==='xmas-B'){winter(performance.now());if(!calm)raf=requestAnimationFrame(loop)}else if(bg.complete)edges();
    if(ny&&!calm)fraf=requestAnimationFrame(fxLoop)};
  addEventListener('hdchange',refresh);addEventListener('resize',refresh);bg.addEventListener('load',refresh);
  new ResizeObserver(refresh).observe(hd);
})();
/* 整頁飄雪（聖誕案才開；省電：切走就停） */
(()=>{
  const c=document.createElement('canvas');c.id='snowbg';document.body.prepend(c);const g=c.getContext('2d');
  const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
  let fl=[],raf=0,last=0,w=0,h=0,r=1;
  const make=()=>{const n=Math.min(170,Math.round(innerWidth*innerHeight/9000));
    fl=Array.from({length:n},()=>{const z=Math.random();return{x:Math.random()*w,y:Math.random()*h,z,r:1.2+z*z*4.2,v:14+z*46,s:.35+Math.random()*1.1,p:Math.random()*6.28}})};
  const size=()=>{r=devicePixelRatio||1;w=innerWidth;h=innerHeight;c.width=Math.round(w*r);c.height=Math.round(h*r);make()};
  const draw=(t,dt)=>{g.setTransform(r,0,0,r,0,0);g.clearRect(0,0,w,h);
    for(const f of fl){f.y+=f.v*dt;if(f.y>h+8){f.y=-8;f.x=Math.random()*w}
      const x=f.x+Math.sin(t*f.s+f.p)*(8+f.z*16);
      g.globalAlpha=.55+.4*f.z;g.fillStyle='#fff';g.shadowColor='rgba(120,150,170,.55)';g.shadowBlur=f.z>.6?5:2;
      g.beginPath();g.arc(x,f.y,f.r,0,7);g.fill()}
    g.shadowBlur=0;g.globalAlpha=1};
  const loop=now=>{const dt=Math.min(.05,(now-(last||now))/1000);last=now;draw(now/1000,dt);raf=requestAnimationFrame(loop)};
  const refresh=()=>{const on=/^xmas/.test(document.getElementById('hd').dataset.k||'');
    document.body.classList.toggle('xmas',on);cancelAnimationFrame(raf);last=0;
    if(!on)return;size();draw(0,0);if(!calm)raf=requestAnimationFrame(loop)};
  addEventListener('hdchange',refresh);addEventListener('resize',()=>{if(document.body.classList.contains('xmas'))refresh()});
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
