/* 手機版頭圖（螢幕寬 ≤700）。12-03 Charles：「先做聖誕B就好」；12-07：「做手機版」→ 其餘三案補上。
   座標單位＝390 寬；頭圖 150 高＋橫滑導覽 40。物件沿用桌機版拆好的原子（out/vec/），用到 index.html 的全域 VECS、NAV、HEADLINES、IC、D、T_NEW、makeFwField。 */
(()=>{
  const W=390, H=150;
  const mq=matchMedia('(max-width:700px)'), calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
  const stage=document.querySelector('.stage'), hd=document.getElementById('hd');
  const css=document.createElement('style');
  css.textContent=`
  .mh{display:none;position:relative;--m:1px;width:100%}
  .stage.mob>.hd,.stage.mob>#side,.stage.mob>#sidefx{display:none}
  .stage.mob>.mh{display:block}
  .mh .art{position:relative;width:100%;aspect-ratio:${W}/${H};overflow:hidden}
  .mh canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
  .mh .ic{position:absolute;right:calc(var(--m)*12);top:calc(var(--m)*10);display:flex;gap:calc(var(--m)*11);color:#fff}
  .mh .ic svg{width:calc(var(--m)*19);height:calc(var(--m)*19);display:block}
  .mh .ic.s{right:calc(var(--m)*10);top:calc(var(--m)*9);gap:calc(var(--m)*7)}
  .mh .ic.s svg{width:calc(var(--m)*16);height:calc(var(--m)*16)}
  .mh .mqm{position:absolute;left:calc(var(--m)*222);width:calc(var(--m)*156);top:calc(var(--m)*81);height:calc(var(--m)*24);overflow:hidden;white-space:nowrap;font-weight:700;font-size:calc(var(--m)*13);line-height:calc(var(--m)*24);color:#0a9bd1}
  .mh .mqm.a{left:calc(var(--m)*176);width:calc(var(--m)*204);top:calc(var(--m)*62);height:calc(var(--m)*22);line-height:calc(var(--m)*22);color:#fff;font-size:calc(var(--m)*13)}
  .mh .mqm div{display:inline-block;padding-left:100%;animation:mq 40s linear infinite;animation-delay:-10s}
  .mh .cdm{position:absolute;color:#fff;white-space:nowrap;display:flex;align-items:baseline;justify-content:center;font-weight:500}
  .mh .cdm b{font-weight:900;font-variant-numeric:tabular-nums}
  .mh .cdm.A{left:calc(var(--m)*12);top:calc(var(--m)*104);width:calc(var(--m)*366);height:calc(var(--m)*36);align-items:center;border-radius:calc(var(--m)*10);border:1px solid #d9b25a;background:rgba(7,15,46,.82);box-shadow:0 0 calc(var(--m)*10) rgba(255,196,70,.35),inset 0 0 calc(var(--m)*10) rgba(255,196,70,.12);font-size:calc(var(--m)*12)}
  .mh .cdm.A b{font-size:calc(var(--m)*24);margin:0 calc(var(--m)*2) 0 calc(var(--m)*8)}
  .mh .cdm.A span:first-child{margin-right:calc(var(--m)*2)}
  .mh .cdm.B{left:calc(var(--m)*180);top:calc(var(--m)*76);width:calc(var(--m)*204);flex-wrap:wrap;font-size:calc(var(--m)*11)}
  .mh .cdm.B em{flex:0 0 100%;font-style:normal;text-align:center;font-size:calc(var(--m)*12);margin-bottom:calc(var(--m)*1)}
  .mh .cdm.B b{font-size:calc(var(--m)*27);margin:0 calc(var(--m)*1) 0 calc(var(--m)*5)}
  .mh nav{display:flex;overflow-x:auto;scrollbar-width:none;background:#fff;height:calc(var(--m)*40);align-items:center;white-space:nowrap}
  .mh nav::-webkit-scrollbar{display:none}
  .mh nav a{flex:none;padding:0 calc(var(--m)*14);font-size:calc(var(--m)*16);font-weight:500;color:#e5311b;text-decoration:none;border-left:1px solid #d3d7dc;line-height:calc(var(--m)*18)}
  .mh nav a:first-child{border-left:0}
  @media (prefers-reduced-motion:reduce){.mh .mqm div{animation:none;padding-left:0}}`;
  document.head.appendChild(css);

  const box=document.createElement('div'); box.className='mh';
  const icons=cls=>`<div class="ic ${cls||''}">${['fb','ig','th','yt','sr'].map(k=>`<svg viewBox="0 0 24 24" aria-hidden="true">${IC[k]}</svg>`).join('')}</div>`;
  const marq=cls=>`<div class="mqm ${cls||''}"><div>${HEADLINES.join('　●　')}　●　</div></div>`;
  const cdUnits=['D','H','N','S'];
  const cdA=()=>`<div class="cdm A"><span>距離2027還有</span>${cdUnits.map((k,j)=>`<b data-cd="${k}">00</b><span>${'日時分秒'[j]}</span>`).join('')}</div>`;
  const cdB=()=>`<div class="cdm B"><em>距離2027還有</em>${cdUnits.map((k,j)=>`<b data-cd="${k}">00</b><span>${'日時分秒'[j]}</span>`).join('')}</div>`;
  const UI={
    'xmas-B':()=>icons()+marq(),
    'xmas-A':()=>icons('s')+marq('a'),
    'ny-A':()=>icons()+cdA(),
    'ny-B':()=>icons()+cdB()
  };
  box.innerHTML=`<div class="art"><canvas></canvas><div class="ov"></div></div><nav>${NAV.map(t=>`<a href="#" onclick="return false">${t}</a>`).join('')}</nav>`;
  stage.appendChild(box);
  const cv=box.querySelector('canvas'), g=cv.getContext('2d'), ov=box.querySelector('.ov');
  const art=box.querySelector('.art');

  const tickCd=()=>{const diff=T_NEW-new Date();const day=86400e3;
    const v={D:Math.floor(diff/day),H:Math.floor(diff%day/3600e3),N:Math.floor(diff%3600e3/60e3),S:Math.floor(diff%60e3/1e3)};
    box.querySelectorAll('[data-cd]').forEach(e=>{const x=String(Math.max(0,diff>0?v[e.dataset.cd]:0)).padStart(2,'0');if(e.textContent!==x)e.textContent=x})};
  setInterval(tickCd,1000);

  const plates={};
  const plate=k=>{if(!plates[k]){const im=new Image(),d=D.find(d=>d.k===k);im.src=d.img;im.addEventListener('load',()=>{if(cur()===k)refresh()});plates[k]=im}return plates[k]};
  const cur=()=>hd.dataset.k;
  let words=null;   // xmas-B 底圖上的字：把白色雪丘和灰藍天色去掉，只留字和綠點
  const cut=()=>{const p=plate('xmas-B');const c=document.createElement('canvas');c.width=192*2;c.height=128*2;const x=c.getContext('2d',{willReadFrequently:true});
    x.drawImage(p,449*2,52*2,192*2,128*2,0,0,c.width,c.height);const im=x.getImageData(0,0,c.width,c.height),d=im.data;
    for(let i=0;i<d.length;i+=4){if(Math.min(d[i],d[i+1],d[i+2])>236||Math.abs(d[i]-145)+Math.abs(d[i+1]-170)+Math.abs(d[i+2]-176)<24)d[i+3]=0}
    x.putImageData(im,0,0);words=c};

  const v=(n,k)=>(VECS[k]||[]).find(s=>s.name===n&&s.img);
  const kind=(kd,k)=>(VECS[k]||[]).filter(s=>s.kind===kd&&s.img);
  const spr=s=>s&&g.drawImage(s.img,s.x,s.y,s.w,s.h);
  const rotAt=(s,px,py,r)=>{if(!s)return;g.save();g.translate(px,py);g.rotate(r);g.drawImage(s.img,s.x-px,s.y-py,s.w,s.h);g.restore()};
  /* 把設計稿座標 (ox,oy) 放到手機座標 (x,y)、縮 k 倍後畫 */
  const at=(x,y,k,ox,oy,fn)=>{g.save();g.translate(x,y);g.scale(k,k);g.translate(-ox,-oy);fn();g.restore()};
  /* 煙火小圖：以中心 (cx,cy)、直徑 d 畫，慢慢旋轉＋呼吸 */
  const burst=(s,cx,cy,d,t,ph)=>{if(!s)return;const k=d/Math.max(s.w,s.h)*(1+.07*Math.sin(t*1.6+ph));
    g.save();g.translate(cx,cy);g.rotate(t*.12*(ph%2?1:-1));g.globalAlpha=.75+.25*Math.sin(t*2.2+ph);g.scale(k,k);g.drawImage(s.img,-s.w/2,-s.h/2,s.w,s.h);g.restore();g.globalAlpha=1};
  /* 與桌機版相同的慢動作煙火場（座標用設計稿單位，縮到 .3 倍） */
  let field=null;
  const fireworks=(dt,zone)=>{if(!field||field.z!==zone){field=makeFwField(g,()=>[zone]);field.z=zone}
    g.save();g.scale(.3,.3);field(dt);g.restore()};
  const stars=(t,list)=>{g.save();g.globalCompositeOperation='lighter';
    for(const [x,y,r,p,f] of list){const a=Math.max(0,Math.sin(t*f+p));g.globalAlpha=a*.9;g.fillStyle='#ffe9a8';g.beginPath();
      for(let i=0;i<8;i++){const rr=i%2?r*.22*(.5+.7*a):r*(.5+.7*a),an=i*Math.PI/4-Math.PI/2;g.lineTo(x+Math.cos(an)*rr,y+Math.sin(an)*rr)}g.closePath();g.fill()}
    g.restore();g.globalAlpha=1};
  const snowFlakes=n=>Array.from({length:n},()=>{const big=Math.random()<.12;return{x:Math.random()*W,y:Math.random()*H,r:big?1.8+Math.random()*1:.6+Math.random()*1,v:big?20+Math.random()*10:8+Math.random()*14,w:.4+Math.random(),p:Math.random()*6.28}});
  const snow=(list,t,dt,limit)=>{g.fillStyle='#fff';
    for(const f of list){f.y+=f.v*dt;if(f.y>limit+4){f.y=-3;f.x=Math.random()*W}
      g.globalAlpha=.6+.35*Math.min(1,f.r/2.2);g.beginPath();g.arc(f.x+Math.sin(t*f.w+f.p)*6,f.y,f.r,0,7);g.fill()}
    g.globalAlpha=1};
  /* 手機版小煙火：慢動作，金色，畫在指定範圍內（單位＝390 寬畫布） */
  let fb=[],fbNext=0,fbT=0;
  const fbPal=[['#ffd76a','#ffb830','#fff1b8'],['#ffffff','#cfe8ff','#9ec9ff'],['#ffb36a','#ffd76a','#ffe0a0']];
  function fwBursts(t,dt,z){
    fbT+=dt*.55;
    if(fbT>=fbNext&&dt>0){const type=Math.floor(Math.random()*3),n=44+Math.floor(Math.random()*20),pal=fbPal[Math.floor(Math.random()*3)];
      fb.push({x:z[0]+Math.random()*(z[1]-z[0]),y:z[2]+Math.random()*(z[3]-z[2]),t:fbT,ps:Array.from({length:n},(_,i)=>({a:i/n*Math.PI*2+(type===2?(Math.random()-.5)*.3:0),v:(type===1?(i%2?24:42):type===2?18+Math.random()*30:42)*(.9+Math.random()*.2),g:type===2?26:7,L:2.6+Math.random()*.9,c:pal[i%3]}))});
      fbNext=fbT+.2+Math.random()*.25}
    fb=fb.filter(b=>fbT-b.t<3.6);
    g.save();g.globalCompositeOperation='lighter';
    for(const b of fb){const tau=fbT-b.t;
      for(const p of b.ps){if(tau>p.L)continue;
        const d=p.v*(1-Math.exp(-1.1*tau))/1.1*1.6,x=b.x+Math.cos(p.a)*d,y=b.y+Math.sin(p.a)*d+p.g*tau*tau*.5,f=1-tau/p.L;
        g.globalAlpha=Math.max(0,f)*.95;g.fillStyle=p.c;g.beginPath();g.arc(x,y,1.1*f+.35,0,7);g.fill()}}
    g.restore();g.globalAlpha=1}
  const logo=(x,y,k)=>{const lg=v('logo','ny-A'); if(lg)at(x,y,k,lg.x,lg.y,()=>spr(lg))};
  const stretch=k=>{const p=plate(k);if(p.complete&&p.naturalWidth)g.drawImage(p,0,0,p.naturalWidth,p.naturalHeight,0,0,W,H)};
  const glw=(x,y,r,col,a)=>{const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,col.replace('A',a));q.addColorStop(1,col.replace('A',0));g.fillStyle=q;g.fillRect(x-r,y-r,r*2,r*2)};
  let cityPts=null,wSp=.45,wRot=0;const PM={x:-999,y:-999,in:false};
  {const pm=e=>{const r=art.getBoundingClientRect();PM.x=(e.clientX-r.left)/r.width*W;PM.y=(e.clientY-r.top)/r.height*H;PM.in=true};
   art.addEventListener('pointermove',pm);art.addEventListener('pointerdown',pm);
   ['pointerleave','pointerup','pointercancel'].forEach(n=>art.addEventListener(n,()=>{PM.in=false}))}
  const _oc=document.createElement('canvas'),_ox=_oc.getContext('2d');
  const shimmerM=(q,t,period,alpha)=>{const SW=Math.ceil(q.w*3),SH=Math.ceil(q.h*3);if(_oc.width!==SW||_oc.height!==SH){_oc.width=SW;_oc.height=SH}
    _ox.globalCompositeOperation='source-over';_ox.clearRect(0,0,SW,SH);_ox.drawImage(q.img,0,0,SW,SH);
    const p=(t/period)%1.6-.3,x=p*SW*1.3-SW*.15,gr=_ox.createLinearGradient(x-SW*.12,0,x+SW*.12,SH*.4);
    gr.addColorStop(0,'rgba(255,255,255,0)');gr.addColorStop(.5,`rgba(255,250,225,${alpha})`);gr.addColorStop(1,'rgba(255,255,255,0)');
    _ox.globalCompositeOperation='source-atop';_ox.fillStyle=gr;_ox.fillRect(0,0,SW,SH);g.drawImage(_oc,q.x,q.y,q.w,q.h)};
  const flakesB=snowFlakes(80), flakesA=snowFlakes(60);

  /* ===== 聖誕 B ===== */
  const GROUND=137;
  function sceneXB(t,dt){
    g.fillStyle='#91aab0';g.fillRect(0,0,W,H);
    g.fillStyle='#fff';
    g.beginPath();g.arc(68,150,92,0,7);g.fill();
    g.beginPath();g.arc(180,143,17,0,7);g.fill();
    const w=v('wtree','xmas-B'); if(w){for(let x=188,i=0;x<W+10;x+=21,i++){const k=.62*(1+.14*Math.sin(t*3.1-i*.55));g.drawImage(w.img,x,GROUND+2-w.h*k,w.w*.62,w.h*k)}}
    g.fillStyle='#fff'; g.fillRect(0,GROUND,W,H-GROUND);
    if(words)g.drawImage(words,8,72,103,68.7);
    at(108,18,.68,654,15,()=>{rotAt(v('tree_big','xmas-B'),713.5,194,Math.sin(t*1.15)*.05);rotAt(v('tree_small','xmas-B'),773.5,198,Math.sin(t*1.15)*.05)});
    const lb=v('ls_body','xmas-B');
    if(lb)at(115,81,.46,lb.x,lb.y,()=>{
      const bx=lb.x+lb.w/2,by=lb.y+lb.h*.9,look=Math.sin(t*.9+1.7)*2,bp=(t+1.9)%4.3,blink=bp>4.05?Math.sin((bp-4.05)/.25*Math.PI):0;
      g.save();g.translate(bx,by);g.rotate(Math.sin(t*1.4)*.035);g.translate(-bx,-by);
      spr(lb);
      const f=v('ls_face','xmas-B');if(f)g.drawImage(f.img,f.x+look,f.y,f.w,f.h);
      const e=v('ls_eyes','xmas-B');if(e){const cy=e.y+e.h*.5;g.save();g.translate(look*1.15,cy);g.scale(1,Math.max(.08,1-blink*.92));g.translate(0,-cy);spr(e);g.restore()}
      const sc=v('ls_scarf','xmas-B');if(sc)rotAt(sc,sc.x+sc.w*.4,sc.y+sc.h*.2,Math.sin(t*3.1)*.07);
      const h=v('ls_hat','xmas-B');if(h)rotAt(h,h.x+h.w*.65,h.y+h.h*.85,Math.sin(t*2.1)*.07);
      g.restore();
    });
    at(219,47,.47,1250,20,()=>{kind('house','xmas-B').forEach((s,i)=>{
      const k=1+.09*Math.sin(t*3-i*.62)+.035*Math.sin(t*5.3-i*1.1),sx=1-(k-1)*.45;
      g.save();g.translate(s.x+s.w/2,s.y+s.h);g.scale(sx,k);g.drawImage(s.img,-s.w/2,-s.h,s.w,s.h);g.restore()})});
    g.fillStyle='#fff'; g.beginPath(); g.roundRect(215,81,170,24,12); g.fill();
    logo(12,7,.52);
    snow(flakesB,t,dt,GROUND);
  }

  /* ===== 聖誕 A：紅底綠地，左 Merry Christmas＋樹，右禮物一排，上面一條跑馬燈 ===== */
  function sceneXA(t,dt){
    g.fillStyle='#d40000';g.fillRect(0,0,W,H);
    const gr=g.createLinearGradient(0,0,W,0);gr.addColorStop(0,'#033a28');gr.addColorStop(.5,'#27503f');gr.addColorStop(1,'#033a28');
    /* 左：樹＋字（字逐字輕輕起伏） */
    at(4,30,.66,16,9,()=>{
      for(const s of kind('tree','xmas-A'))rotAt(s,s.x+s.w/2,s.y+s.h,Math.sin(t*1.1+s.x*.01)*.012);
      (VECS['xmas-A']||[]).filter(s=>/^lt_/.test(s.name)&&s.img).forEach((s,i)=>{const dy=Math.sin(t*2.4-i*.5)*1.6;g.drawImage(s.img,s.x,s.y+dy,s.w,s.h)});
      const st=v('star','xmas-A');if(st){const a=.7+.3*Math.sin(t*2.6);g.globalAlpha=a;spr(st);g.globalAlpha=1}
    });
    /* 右：禮物一排（依序 Q 彈，底部貼地） */
    at(172,106,.27,411,60,()=>{
      ['bauble1','gift1','gift2','bauble2','ball','gift3'].forEach((n,i)=>{const s=v(n,'xmas-A');if(!s)return;
        const k=1+.05*Math.max(0,Math.sin(t*2.6-i*.9)),sx=1-(k-1)*.5;
        g.save();g.translate(s.x+s.w/2,165);g.scale(sx,k);g.translate(-(s.x+s.w/2),-165);spr(s);g.restore()})});
    g.fillStyle=gr;g.fillRect(0,134,W,H-134);
    logo(170,8,.44);
    stars(t,[[158,14,6,0,1.7],[262,52,4,2,2.1],[330,52,5,4,1.4],[14,26,5,1,2.3],[122,96,4,3,1.9]]);
    /* 吊球（右上，只放兩顆在跑馬燈下方會擠，略） */
    snow(flakesA,t,dt,134);
  }

  /* ===== 跨年 A：金藍煙火＋金字，倒數在底下一條金框 ===== */
  function sceneNA(t,dt){
    stretch('ny-A');
    /* 右側底色改藍色夜空，剪影才看得清楚 */
    if(!window.__skyNA){const c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');
      const vg=x.createLinearGradient(0,0,0,108);vg.addColorStop(0,'#0c3a80');vg.addColorStop(.55,'#1857a8');vg.addColorStop(1,'#2f78c8');
      x.fillStyle=vg;x.fillRect(0,0,W,108);x.globalCompositeOperation='destination-in';
      const hg=x.createLinearGradient(80,0,230,0);hg.addColorStop(0,'rgba(0,0,0,0)');hg.addColorStop(1,'rgba(0,0,0,1)');
      x.fillStyle=hg;x.fillRect(0,0,W,H);window.__skyNA=c}
    g.drawImage(window.__skyNA,0,0);
    /* 右下：跟桌機一樣的剪影組（客庄＋101＋摩天輪），右下角對齊倒數框上緣 */
    const city=v('l_city','ny-A'),w=v('l_wheel','ny-A'),wb=v('l_wheelbase','ny-A'),t1=v('l_101','ny-A');
    const hx=(PM.x-410)/.5+491,hy=(PM.y-106)/.5+220;
    at(410,106,.5,491,220,()=>{
      if(city){spr(city);
        if(!cityPts){const c=document.createElement('canvas');c.width=city.img.width;c.height=city.img.height;const x=c.getContext('2d');x.drawImage(city.img,0,0);const d=x.getImageData(0,0,c.width,c.height).data;
          cityPts=[];for(let n=0;n<4000&&cityPts.length<46;n++){const u=Math.random(),vv=.42+Math.random()*.5;if(d[((vv*c.height|0)*c.width+(u*c.width|0))*4+3]>170)cityPts.push([city.x+u*city.w,city.y+vv*city.h,Math.random()*6.28,.6+Math.random()*1.8])}}
        g.fillStyle='#ffd978';cityPts.forEach(p=>{const a=Math.max(0,Math.sin(t*p[3]+p[2]));g.globalAlpha=a*a*.9;g.fillRect(p[0]-.8,p[1]-1,1.8,2.2)});g.globalAlpha=1}
      if(w){const hit=PM.in&&Math.hypot(hx-w.cx,hy-w.cy)<w.w/2;
        wSp=wSp+((hit?2.6:.45)-wSp)*Math.min(1,dt*2.5);wRot+=wSp*dt;
        g.save();g.translate(w.cx,w.cy);g.rotate(wRot);g.translate(-w.cx,-w.cy);spr(w);g.restore();
        const R=w.w*.455;g.globalCompositeOperation='lighter';
        for(let n=0;n<w.n;n++){const a=wRot+n/w.n*Math.PI*2+.13,on=Math.max(0,Math.sin(n*Math.PI*2/w.n*3-t*(hit?9:4)));
          glw(w.cx+Math.cos(a)*R,w.cy+Math.sin(a)*R,2.5+3*on,'rgba(255,214,110,A)',.25+.7*on)}
        glw(w.cx,w.cy,6,'rgba(255,226,150,A)',.6+.3*Math.sin(t*3));g.globalCompositeOperation='source-over'}
      if(wb)spr(wb);
      if(t1){spr(t1);
        const hit=PM.in&&hx>t1.x-3&&hx<t1.x+t1.w+3&&hy>t1.y-3&&hy<t1.y+t1.h+3,mid=t1.x+t1.w/2,top=t1.y+t1.h*.17,step=t1.h*.0715,head=(t*(hit?9:3.2))%12;
        g.globalCompositeOperation='lighter';
        for(let n=0;n<8;n++){const y=top+n*step+step*.5,d=head-(7-n),on=hit?.75+.25*Math.sin(t*12+n):(d>=0?Math.max(0,1-d/3.5):0);
          if(on>.02){const hw=t1.w*.31;g.globalAlpha=on*.85;g.fillStyle='#ffd36a';for(let q=-2;q<=2;q++)g.fillRect(mid+q*hw*.4-.7,y-1.4,1.4,2.8);g.globalAlpha=1;glw(mid,y,t1.w*.55,'rgba(255,200,90,A)',on*.28)}}
        glw(mid,t1.y+2,7,'rgba(255,90,90,A)',Math.max(0,Math.sin(t*3.4))*.95);
        g.globalCompositeOperation='source-over';g.globalAlpha=1}
    });
    fwBursts(t,dt,[60,384,6,98]);
    const fw=n=>v(n,'ny-A');
    burst(fw('fw1'),226,22,46,t,0); burst(fw('fw4'),352,62,50,t,1); burst(fw('fw2'),150,16,36,t,2); burst(fw('fw3'),300,34,38,t,3);
    at(-13,50,.46,245,36,()=>{
      const y27=v('t_2027','ny-A'),hp=v('t_happy','ny-A'),nw=v('t_new','ny-A');
      if(y27){spr(y27);shimmerM(y27,t,4.5,.9)}
      [hp,nw].forEach((q,i)=>{if(!q)return;spr(q);g.globalCompositeOperation='lighter';g.globalAlpha=i?.18+.18*Math.sin(t*1.8+.8):.15+.15*Math.sin(t*1.7);spr(q);g.globalCompositeOperation='source-over';g.globalAlpha=1})});
    logo(12,7,.52);
  }
  /* ===== 跨年 B：霓虹 101＋粉紅字，右邊藍區放 Logo 和倒數 ===== */
  function sceneNB(t,dt){
    stretch('ny-B');
    const k='ny-B',s=n=>v(n,k);
    at(0,0,.253,0,0,()=>{spr(s('bg_wave_top'));spr(s('bg_wave_right'))});
    at(6,14,.42,30,7,()=>{
      const br=.5+.5*Math.sin(t*1.6);
      g.globalAlpha=.7+.3*br;spr(s('l_ring'));g.globalAlpha=1;spr(s('l_sun'));spr(s('l_101'));g.save();g.beginPath();g.rect(0,0,(186-6)/.42+30,400);g.clip();spr(s('l_ribbon'));g.restore()});
    g.save();g.beginPath();g.rect(0,0,186,H);g.clip();at(0,88,.42,0,184,()=>spr(s('l_band')));g.restore();
    burst(s('fw_tl'),24,40,30,t,0); burst(s('fw_top'),70,22,24,t,1); burst(s('fw_mid'),182,34,28,t,2);
    at(6,14,.42,30,7,()=>{spr(s('t_happy'));spr(s('t_new'));spr(s('t_2027'))});
    const lg=s('logo');if(lg)at(210,22,.5,lg.x,lg.y,()=>spr(lg));
    g.save();g.globalCompositeOperation='lighter';
    for(const [y,ph] of [[70,0],[122,.45]]){const p=(t*.33+ph)%1.15;if(p<1){const x=182+p*200;const gg=g.createLinearGradient(x-34,0,x+4,0);gg.addColorStop(0,'rgba(255,220,130,0)');gg.addColorStop(1,'rgba(255,236,170,.95)');g.fillStyle=gg;g.fillRect(x-34,y-.7,38,1.4)}}
    g.restore();
    at(180,0,.5,0,0,()=>{});
    const gt=s('gold_top'),gb=s('gold_bot');
    if(gt)at(182,68,.5,gt.x,gt.y,()=>spr(gt));
    if(gb)at(182,124,.5,gb.x,gb.y,()=>spr(gb));
  }

  const SCENES={'xmas-B':sceneXB,'xmas-A':sceneXA,'ny-A':sceneNA,'ny-B':sceneNB};

  function draw(t,dt){
    const k=cur(),fn=SCENES[k];if(!fn)return;
    const m=box.clientWidth/W, r=(devicePixelRatio||1)*m;
    g.setTransform(1,0,0,1,0,0); g.fillStyle='#000'; g.fillRect(0,0,cv.width,cv.height); g.setTransform(r,0,0,r,0,0);
    fn(t,dt);
  }

  let raf=0,last=0;const t0=performance.now();
  function frame(now){const dt=Math.min(.05,(now-(last||now))/1000);last=now;draw((now-t0)/1000,dt);raf=requestAnimationFrame(frame)}
  let uiKey='';
  function refresh(){try{refresh0()}catch(e){console.error('mobile',e.message,e.stack)}}
  function refresh0(){
    cancelAnimationFrame(raf);last=0;
    const k=cur(),on=mq.matches&&!!SCENES[k]; stage.classList.toggle('mob',on); if(!on)return;
    plate(k); if(k==='xmas-B'&&!words&&plates['xmas-B'].complete&&plates['xmas-B'].naturalWidth)cut();
    if(uiKey!==k){ov.innerHTML=UI[k]();uiKey=k;tickCd()}
    const m=box.clientWidth/W,r=devicePixelRatio||1; box.style.setProperty('--m',m+'px');
    cv.width=Math.round(box.clientWidth*r); cv.height=Math.round(box.clientWidth*H/W*r);
    field=null;
    draw(0,0); if(!calm)raf=requestAnimationFrame(frame);
  }
  addEventListener('hdchange',refresh); addEventListener('resize',refresh);
  ['xmas-B','ny-A','ny-B','xmas-A'].forEach(k=>plate(k).addEventListener('load',()=>{if(k==='xmas-B')cut();refresh()}));
})();
