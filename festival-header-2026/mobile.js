/* 手機版頭圖（螢幕寬 ≤700）。12-03 Charles：「先做聖誕B就好」，其他三案手機上暫時仍是桌機版縮小。
   座標單位＝390 寬；頭圖 150 高＋橫滑導覽 40。物件沿用桌機版拆好的原子（out/vec/），用到 index.html 的全域 VECS、NAV、HEADLINES、IC。 */
(()=>{
  const K='xmas-B', W=390, H=150, GROUND=137;
  const mq=matchMedia('(max-width:700px)'), calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
  const stage=document.querySelector('.stage'), hd=document.getElementById('hd');
  const css=document.createElement('style');
  css.textContent=`
  .mh{display:none;position:relative;--m:1px;width:100%}
  .stage.mob>.hd,.stage.mob>#side{display:none}
  .stage.mob>.mh{display:block}
  .mh .art{position:relative;width:100%;aspect-ratio:${W}/${H};overflow:hidden}
  .mh canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
  .mh .ic{position:absolute;right:calc(var(--m)*12);top:calc(var(--m)*10);display:flex;gap:calc(var(--m)*11);color:#fff}
  .mh .ic svg{width:calc(var(--m)*19);height:calc(var(--m)*19);display:block}
  .mh .mqm{position:absolute;left:calc(var(--m)*222);width:calc(var(--m)*156);top:calc(var(--m)*81);height:calc(var(--m)*24);overflow:hidden;white-space:nowrap;font-weight:700;font-size:calc(var(--m)*13);line-height:calc(var(--m)*24);color:#0a9bd1}
  .mh .mqm div{display:inline-block;padding-left:100%;animation:mq 40s linear infinite;animation-delay:-10s}
  .mh nav{display:flex;overflow-x:auto;scrollbar-width:none;background:#fff;height:calc(var(--m)*40);align-items:center;white-space:nowrap}
  .mh nav::-webkit-scrollbar{display:none}
  .mh nav a{flex:none;padding:0 calc(var(--m)*14);font-size:calc(var(--m)*16);font-weight:500;color:#e5311b;text-decoration:none;border-left:1px solid #d3d7dc;line-height:calc(var(--m)*18)}
  .mh nav a:first-child{border-left:0}
  @media (prefers-reduced-motion:reduce){.mh .mqm div{animation:none;padding-left:0}}`;
  document.head.appendChild(css);

  const box=document.createElement('div'); box.className='mh';
  box.innerHTML=`<div class="art"><canvas></canvas><div class="ic">${['fb','ig','th','yt','sr'].map(k=>`<svg viewBox="0 0 24 24" aria-hidden="true">${IC[k]}</svg>`).join('')}</div>`+
    `<div class="mqm"><div>${HEADLINES.join('　●　')}　●　</div></div></div><nav>${NAV.map(t=>`<a href="#" onclick="return false">${t}</a>`).join('')}</nav>`;
  stage.appendChild(box);
  const cv=box.querySelector('canvas'), g=cv.getContext('2d');
  const plate=new Image(); plate.src=`out/vec/${K}_plate.png?v=6`;
  let words=null;   // 底圖上的字：把白色雪丘和灰藍天色去掉，只留字和綠點
  const cut=()=>{const c=document.createElement('canvas');c.width=192*2;c.height=128*2;const x=c.getContext('2d',{willReadFrequently:true});
    x.drawImage(plate,449*2,52*2,192*2,128*2,0,0,c.width,c.height);const im=x.getImageData(0,0,c.width,c.height),d=im.data;
    for(let i=0;i<d.length;i+=4){if(Math.min(d[i],d[i+1],d[i+2])>236||Math.abs(d[i]-145)+Math.abs(d[i+1]-170)+Math.abs(d[i+2]-176)<24)d[i+3]=0}
    x.putImageData(im,0,0);words=c};

  const v=(n,k)=>(VECS[k||K]||[]).find(s=>s.name===n&&s.img);
  const spr=s=>s&&g.drawImage(s.img,s.x,s.y,s.w,s.h);
  const rotAt=(s,px,py,r)=>{if(!s)return;g.save();g.translate(px,py);g.rotate(r);g.drawImage(s.img,s.x-px,s.y-py,s.w,s.h);g.restore()};
  /* 把設計稿座標 (ox,oy) 放到手機座標 (x,y)、縮 k 倍後畫 */
  const at=(x,y,k,ox,oy,fn)=>{g.save();g.translate(x,y);g.scale(k,k);g.translate(-ox,-oy);fn();g.restore()};
  const flakes=Array.from({length:80},()=>{const big=Math.random()<.12;return{x:Math.random()*W,y:Math.random()*GROUND,r:big?1.8+Math.random()*1:.6+Math.random()*1,v:big?20+Math.random()*10:8+Math.random()*14,w:.4+Math.random(),p:Math.random()*6.28}});

  function draw(t,dt){
    const m=box.clientWidth/W, r=(devicePixelRatio||1)*m;
    g.setTransform(1,0,0,1,0,0); g.fillStyle='#91aab0'; g.fillRect(0,0,cv.width,cv.height); g.setTransform(r,0,0,r,0,0);
    /* 雪丘（左側字的底） */
    g.fillStyle='#fff';
    g.beginPath();g.arc(68,150,92,0,7);g.fill();
    g.beginPath();g.arc(180,143,17,0,7);g.fill();
    /* 地面小白樹 */
    const w=v('wtree'); if(w){for(let x=188,i=0;x<W+10;x+=21,i++){const k=.62*(1+.14*Math.sin(t*3.1-i*.55));g.drawImage(w.img,x,GROUND+2-w.h*k,w.w*.62,w.h*k)}}
    /* 地面 */
    g.fillStyle='#fff'; g.fillRect(0,GROUND,W,H-GROUND);
    /* MERRY CHRISTMAS＋賀詞：直接取底圖那一塊（底圖是 2 倍） */
    if(words)g.drawImage(words,8,72,103,68.7);
    /* 兩棵大樹（雪丘右緣） */
    at(108,18,.68,654,15,()=>{rotAt(v('tree_big'),713.5,194,Math.sin(t*1.15)*.05);rotAt(v('tree_small'),773.5,198,Math.sin(t*1.15)*.05)});
    /* 雪人站在綠樹前面：輕晃、帽子點頭、圍巾飄、眨眼 */
    const lb=v('ls_body');
    if(lb)at(115,81,.46,lb.x,lb.y,()=>{
      const bx=lb.x+lb.w/2,by=lb.y+lb.h*.9,look=Math.sin(t*.9+1.7)*2,bp=(t+1.9)%4.3,blink=bp>4.05?Math.sin((bp-4.05)/.25*Math.PI):0;
      g.save();g.translate(bx,by);g.rotate(Math.sin(t*1.4)*.035);g.translate(-bx,-by);
      spr(lb);
      const f=v('ls_face');if(f)g.drawImage(f.img,f.x+look,f.y,f.w,f.h);
      const e=v('ls_eyes');if(e){const cy=e.y+e.h*.5;g.save();g.translate(look*1.15,cy);g.scale(1,Math.max(.08,1-blink*.92));g.translate(0,-cy);spr(e);g.restore()}
      const sc=v('ls_scarf');if(sc)rotAt(sc,sc.x+sc.w*.4,sc.y+sc.h*.2,Math.sin(t*3.1)*.07);
      const h=v('ls_hat');if(h)rotAt(h,h.x+h.w*.65,h.y+h.h*.85,Math.sin(t*2.1)*.07);
      g.restore();
    });
    /* 房子 Q 彈，站在跑馬燈膠囊上（底部被蓋一點）；膠囊不碰到小白樹 */
    at(219,47,.47,1250,20,()=>{(VECS[K]||[]).filter(s=>s.kind==='house'&&s.img).forEach((s,i)=>{
      const k=1+.09*Math.sin(t*3-i*.62)+.035*Math.sin(t*5.3-i*1.1),sx=1-(k-1)*.45;
      g.save();g.translate(s.x+s.w/2,s.y+s.h);g.scale(sx,k);g.drawImage(s.img,-s.w/2,-s.h,s.w,s.h);g.restore()})});
    g.fillStyle='#fff'; g.beginPath(); g.roundRect(215,81,170,24,12); g.fill();
    /* Logo（四案共用同一個白色向量） */
    const lg=v('logo','ny-A'); if(lg)at(12,7,.52,lg.x,lg.y,()=>spr(lg));
    /* 飄雪 */
    g.fillStyle='#fff';
    for(const f of flakes){f.y+=f.v*dt;if(f.y>GROUND+4){f.y=-3;f.x=Math.random()*W}
      g.globalAlpha=.6+.35*Math.min(1,f.r/2.2);g.beginPath();g.arc(f.x+Math.sin(t*f.w+f.p)*6,f.y,f.r,0,7);g.fill()}
    g.globalAlpha=1;
  }

  let raf=0,last=0;const t0=performance.now();
  function frame(now){const dt=Math.min(.05,(now-(last||now))/1000);last=now;draw((now-t0)/1000,dt);raf=requestAnimationFrame(frame)}
  function refresh(){
    cancelAnimationFrame(raf);last=0;
    const on=mq.matches&&hd.dataset.k===K; stage.classList.toggle('mob',on); if(!on)return;
    const m=box.clientWidth/W,r=devicePixelRatio||1; box.style.setProperty('--m',m+'px');
    cv.width=Math.round(box.clientWidth*r); cv.height=Math.round(box.clientWidth*H/W*r);
    draw(0,0); if(!calm)raf=requestAnimationFrame(frame);
  }
  addEventListener('hdchange',refresh); addEventListener('resize',refresh); plate.addEventListener('load',()=>{cut();refresh()});
})();
