/* 四案動效（第二版）：底圖與物件都從 AI 檔的向量原子重繪（out/vec/）。
   用到 index.html 內的全域：cx、PTR、spring/stepSpring、clamp、rnd、glow、star4、makeSnow、RM。 */
const VECS={};
function loadVec(){
  const ks=['xmas-A','xmas-B','ny-B','ny-A'];
  return Promise.all(ks.map(k=>fetch(`out/vec/${k}.json?v=9`).then(r=>r.json()).then(list=>Promise.all(list.map(s=>new Promise(ok=>{
    const im=new Image();im.onload=()=>{s.img=im;ok(s)};im.onerror=()=>ok(s);im.src=s.src+'?v=9'}))).then(l=>{VECS[k]=l})).catch(()=>{VECS[k]=[]})));
}
const vget=(k,n)=>(VECS[k]||[]).find(s=>s.name===n&&s.img);
const vkind=(k,kd)=>(VECS[k]||[]).filter(s=>s.kind===kd&&s.img);
const hitS=(s,pad=0)=>PTR.in&&PTR.x>s.x-pad&&PTR.x<s.x+s.w+pad&&PTR.y>s.y-pad&&PTR.y<s.y+s.h+pad;
function spr(s){cx.drawImage(s.img,s.x,s.y,s.w,s.h)}
function rotAt(s,px,py,rot,sx,sy){cx.save();cx.translate(px,py);cx.rotate(rot);cx.scale(sx||1,sy||1);cx.drawImage(s.img,s.x-px,s.y-py,s.w,s.h);cx.restore()}
function clipBand(y){cx.save();cx.beginPath();cx.rect(0,0,1541,y);cx.clip()}
/* 受游標撥動的彈簧：樹與吊飾用 */
function pushSpring(sp,s,dt,gain){
  if(hitS(s,6)){const top=1-clamp((PTR.y-s.y)/s.h,0,1);sp.v+=clamp(PTR.vx,-1200,1200)*gain*(.35+top)*(dt*60)}
}
/* 掃光：只落在物件不透明處（離螢幕畫布合成） */
const _oc=document.createElement('canvas'),_ox=_oc.getContext('2d');
function shimmer(s,t,period,alpha){
  const W=Math.ceil(s.w*3),H=Math.ceil(s.h*3);if(_oc.width!==W||_oc.height!==H){_oc.width=W;_oc.height=H}
  _ox.globalCompositeOperation='source-over';_ox.clearRect(0,0,W,H);_ox.drawImage(s.img,0,0,W,H);
  const p=(t/period)%1.6-.3, x=p*W*1.3-W*.15, g=_ox.createLinearGradient(x-W*.12,0,x+W*.12,H*.4);
  g.addColorStop(0,'rgba(255,255,255,0)');g.addColorStop(.5,`rgba(255,250,225,${alpha})`);g.addColorStop(1,'rgba(255,255,255,0)');
  _ox.globalCompositeOperation='source-atop';_ox.fillStyle=g;_ox.fillRect(0,0,W,H);
  cx.drawImage(_oc,s.x,s.y,s.w,s.h);
}

/* 由下往上的掃光（101 用） */
function shimmerUp(s,t,period,alpha){
  const W=Math.ceil(s.w*3),H=Math.ceil(s.h*3);if(_oc.width!==W||_oc.height!==H){_oc.width=W;_oc.height=H}
  _ox.globalCompositeOperation='source-over';_ox.clearRect(0,0,W,H);_ox.drawImage(s.img,0,0,W,H);
  const p=(t/period)%1.3-.15,y=H*(1-p),g=_ox.createLinearGradient(0,y-H*.09,0,y+H*.09);
  g.addColorStop(0,'rgba(255,255,255,0)');g.addColorStop(.5,`rgba(255,245,230,${alpha})`);g.addColorStop(1,'rgba(255,255,255,0)');
  _ox.globalCompositeOperation='source-atop';_ox.fillStyle=g;_ox.fillRect(0,0,W,H);
  cx.globalCompositeOperation='lighter';cx.drawImage(_oc,0,0,W,H,s.x,s.y,s.w,s.h);cx.globalCompositeOperation='source-over';
}
/* 底部波浪：鏡像接續成無縫長帶，向左流動，右端淡出 */
const _bc=document.createElement('canvas'),_bx=_bc.getContext('2d');
function flowBand(s,t){
  const W=Math.round(s.w*2),H=Math.round(s.h*2)+16;if(_bc.width!==W||_bc.height!==H){_bc.width=W;_bc.height=H}
  _bx.globalCompositeOperation='source-over';_bx.clearRect(0,0,W,H);
  [[34,1,0],[-19,.55,430]].forEach(([speed,al,off],layer)=>{
    const tile=W,period=tile*2;let x=-(((t*speed+off)*2%period)+period)%period;
    _bx.globalAlpha=al;
    for(let i=0;x<W;i++,x+=tile){const dy=8+Math.sin(t*1.6+layer*2)*4;_bx.save();
      if(i%2){_bx.translate(x+tile,dy);_bx.scale(-1,1)}else _bx.translate(x,dy);
      _bx.drawImage(s.img,0,0,tile+1,s.h*2);_bx.restore()}
  });
  _bx.globalAlpha=1;_bx.globalCompositeOperation='destination-in';
  const g=_bx.createLinearGradient(0,0,W,0);g.addColorStop(0,'#000');g.addColorStop(.55,'#000');g.addColorStop(1,'rgba(0,0,0,0)');_bx.fillStyle=g;_bx.fillRect(0,0,W,H);
  cx.drawImage(_bc,s.x,s.y-8,s.w,H/2);
}
/* 跨年 A 的天際線：城市（含零星亮窗）→ 摩天輪（轉動＋跑燈）→ 101（逐層點燈） */
const WIN_A=Array.from({length:46},()=>({u:Math.random(),v:Math.random(),p:Math.random()*6.28,f:.6+Math.random()*1.8}));
let _cityMask=null;
function cityA(t,dt){
  const k='ny-A',city=vget(k,'l_city'),wh=vget(k,'l_wheel'),base=vget(k,'l_wheelbase'),t1=vget(k,'l_101');
  if(city){spr(city);
    if(!_cityMask){const c=document.createElement('canvas');c.width=city.img.width;c.height=city.img.height;const x=c.getContext('2d');x.drawImage(city.img,0,0);_cityMask={d:x.getImageData(0,0,c.width,c.height).data,w:c.width,h:c.height,pts:null};
      const m=_cityMask;m.pts=[];for(let n=0;n<4000&&m.pts.length<46;n++){const u=Math.random(),v=.42+Math.random()*.5;if(m.d[((v*m.h|0)*m.w+(u*m.w|0))*4+3]>170)m.pts.push([city.x+u*city.w,city.y+v*city.h])}}
    cx.fillStyle='#ffd978';_cityMask.pts.forEach((p,i)=>{const w=WIN_A[i];const a=Math.max(0,Math.sin(t*w.f+w.p));cx.globalAlpha=a*a*.9;cx.fillRect(p[0]-.8,p[1]-1,1.8,2.2)});cx.globalAlpha=1}
  if(wh){
    const sp=spring('Awheel'),hit=PTR.in&&Math.hypot(PTR.x-wh.cx,PTR.y-wh.cy)<wh.w/2;
    sp.w=(sp.w||.45);sp.w+=((hit?2.6:.45)-sp.w)*Math.min(1,dt*2.5);sp.rot=(sp.rot||0)+sp.w*dt;
    rotAt(wh,wh.cx,wh.cy,sp.rot);
    const R=wh.w*.455;cx.globalCompositeOperation='lighter';
    for(let i=0;i<wh.n;i++){const a=sp.rot+i/wh.n*Math.PI*2+.13,on=Math.max(0,Math.sin(i*Math.PI*2/wh.n*3-t*(hit?9:4)));
      const x=wh.cx+Math.cos(a)*R,y=wh.cy+Math.sin(a)*R;cx.globalAlpha=1;glow(x,y,2.5+3*on,'rgba(255,214,110,A)',.25+.7*on)}
    cx.globalAlpha=1;glow(wh.cx,wh.cy,6,'rgba(255,226,150,A)',.6+.3*Math.sin(t*3));cx.globalCompositeOperation='source-over';cx.globalAlpha=1;
  }
  if(base)spr(base);
  if(t1){spr(t1);
    const hit=hitS(t1,3),mid=t1.x+t1.w/2,top=t1.y+t1.h*.17,step=t1.h*.0715,head=(t*(hit?9:3.2))%12;
    cx.globalCompositeOperation='lighter';
    for(let i=0;i<8;i++){const y=top+i*step+step*.5,d=head-(7-i),on=hit?.75+.25*Math.sin(t*12+i):(d>=0?Math.max(0,1-d/3.5):0);
      if(on>.02){const hw=t1.w*.31;cx.globalAlpha=on*.85;cx.fillStyle='#ffd36a';for(let j=-2;j<=2;j++)cx.fillRect(mid+j*hw*.4-.7,y-1.4,1.4,2.8);cx.globalAlpha=1;glow(mid,y,t1.w*.55,'rgba(255,200,90,A)',on*.28)}}
    cx.globalAlpha=1;glow(mid,t1.y+2,7,'rgba(255,90,90,A)',Math.max(0,Math.sin(t*3.4))*.95);
    cx.globalCompositeOperation='source-over';cx.globalAlpha=1;
  }
}

/* 聖誕 B 的地面小白樹（上下波浪）；客戶版兩側延伸也用同一套，接起來不斷 */
function groundTrees(g,w,xs,t){for(const x of xs){const sy=1+.14*Math.sin(t*3.1-x/32*.55),h2=w.h*sy;g.drawImage(w.img,x,w.y+w.h-h2,w.w,h2)}}
/* 設計稿沒有樹的左右兩端：向外每 32.4 一棵 */
function sideTreeXs(from,to){const a=[];for(let x=108;x>from;x-=32.4)a.push(x);for(let x=1928;x<to;x+=32.4)a.push(x);return a}
const SCENES2={
 /* ───────── 聖誕 A ───────── */
 'xmas-A':()=>{
  const k='xmas-A', snow=makeSnow(320,1.25,1.5);
  const st=[[143,22,10],[484,22,8],[763,65,6],[1252,62,9],[1113,40,8],[700,25,7],[1000,22,7],[1045,72,6],[1195,100,7],[300,125,8],[1390,28,7]].map(a=>({x:a[0],y:a[1],r:a[2],p:rnd(0,6.28),f:rnd(1.2,2.4)}));
  const beads=Array.from({length:22},(_,i)=>{const u=i/21;return{x:780+u*240,y:158+Math.sin(u*Math.PI*2)*5}});
  const cols=['#ffe066','#ffffff','#ff8a7a'];
  return (t,dt)=>{
    dt=dt||1/60;
    // 樹（在字後面）：基礎輕搖＋游標撥動，繞底端；被導覽綠帶蓋住的部分裁掉
    clipBand(165.5);
    [['tree_red_l',0],['tree_red_r',1.3],['tree_green',.6]].forEach(([n,ph])=>{
      const s=vget(k,n);if(!s)return;
      const sp=spring('A_'+n);pushSpring(sp,s,dt,.00020);stepSpring(sp,90,4,dt);
      const rot=Math.sin(t*1.3+ph)*.085+clamp(sp.a,-.2,.2);   // 搖曳加大到約 ±5°
      rotAt(s,s.x+s.w/2,s.y+s.h,rot);
    });
    const star=vget(k,'star');if(star){const a=.5+.5*Math.sin(t*3.2);cx.save();cx.translate(star.x+star.w/2,star.y+star.h/2);cx.rotate(Math.sin(t*1.4)*.25);cx.scale(.75+.7*a,.75+.7*a);cx.drawImage(star.img,-star.w/2,-star.h/2,star.w,star.h);cx.restore()}
    cx.restore();
    // Merry Christmas：逐字起伏＋輪閃
    const L=vkind(k,'letter').sort((a,b)=>(a.line===b.line?a.x-b.x:(a.line==='merry'?-1:1)));
    L.forEach((s,i)=>{
      const ph=t*3.0-i*.6,dy=Math.sin(ph)*5.5,rot=Math.sin(ph+.8)*.07,sc=1+.07*Math.max(0,Math.sin(ph));   // 起伏約 ±5.5px，帶一點傾斜與放大
      cx.save();cx.translate(s.x+s.w/2,s.y+s.h+dy);cx.rotate(rot);cx.scale(sc,sc);cx.drawImage(s.img,-s.w/2,-s.h,s.w,s.h);
      const a=Math.max(0,Math.sin(ph-1.0))*.8;
      if(a>.01){cx.globalCompositeOperation='lighter';cx.globalAlpha=a;cx.drawImage(s.img,-s.w/2,-s.h,s.w,s.h);cx.globalCompositeOperation='source-over';cx.globalAlpha=1}
      cx.restore();
    });
    // 中間禮物與吊球：依序扭一下（繞底邊）；游標碰到也會彈
    clipBand(165.5);
    vkind(k,'gift').sort((a,b)=>a.x-b.x).forEach((s,i)=>{
      const sp=spring('Ag'+i),hit=hitS(s,0);if(hit&&!sp.in)sp.v+=8;sp.in=hit;stepSpring(sp,150,9,dt);
      const kk=((t%4.2)-i*.42)/1.0;let rot=0,sy=1,hop=0;if(kk>=0&&kk<=1){rot=Math.sin(kk*Math.PI*3)*(1-kk)*.15;sy=1+.11*Math.sin(kk*Math.PI);hop=-8*Math.sin(kk*Math.PI)}   // 扭動＋壓縮＋彈起 8px
      cx.save();cx.translate(0,hop+sp.a*-6);rotAt(s,s.x+s.w/2,s.y+s.h,rot,1,sy);cx.restore();
    });
    cx.restore();
    // 右上 6 顆吊飾：鐘擺，游標掃過會被撥動
    vkind(k,'orn').forEach((s,i)=>{
      const sp=spring('Ao'+i);pushSpring(sp,s,dt,.00030);stepSpring(sp,60,2.4,dt);
      const rot=Math.sin(t*1.7+i*.9)*(s.w<30?.22:.15)+clamp(sp.a,-.5,.5);   // 鐘擺加大到約 ±9～13°
      rotAt(s,s.x+s.w/2,0,rot);
    });
    cx.globalCompositeOperation='lighter';
    for(const s of st){const a=Math.max(0,Math.sin(t*s.f+s.p));star4(s.x,s.y,s.r*(.5+.7*a),a*.95,'#ffe9a8');cx.globalAlpha=1;glow(s.x,s.y,s.r*2.2,'rgba(255,225,150,A)',.28*a)}
    beads.forEach((b,i)=>{const a=((Math.floor(t*3.2)+i)%3===0)?1:.15;cx.globalAlpha=1;glow(b.x,b.y,9,'rgba(255,235,140,A)',.5*a);cx.globalAlpha=a;cx.fillStyle=cols[i%3];cx.beginPath();cx.arc(b.x,b.y,2.6,0,7);cx.fill()});
    cx.globalCompositeOperation='source-over';cx.globalAlpha=1;
    snow(t,dt);
  };
 },
 /* ───────── 聖誕 B（12-03 客戶修改稿，1966 寬） ───────── */
 'xmas-B':()=>{
  const k='xmas-B',snow=makeSnow(320);
  return (t,dt)=>{
    dt=dt||1/60;
    // 房子：Q 彈（一高一矮的波），游標碰到那間再彈一下；膠囊蓋住底部
    vkind(k,'house').forEach((s,i)=>{
      const sp=spring('Bh'+i),hit=hitS(s,0);if(hit&&!sp.in)sp.v+=9;sp.in=hit;stepSpring(sp,170,9,dt);
      const kk=1+.09*Math.sin(t*3.0-i*.62)+.035*Math.sin(t*5.3-i*1.1)+sp.a*.16,sx=1-(kk-1)*.45;
      cx.save();cx.translate(s.x+s.w/2,s.y+s.h);cx.scale(sx,kk);cx.drawImage(s.img,-s.w/2,-s.h,s.w,s.h);cx.restore();
    });
    cx.fillStyle='#fff';cx.beginPath();cx.roundRect(1202,84,429,45,22.5);cx.fill();
    // 兩棵樹：同相位搖曳＋游標撥動
    [['tree_big',713.5,194],['tree_small',773.5,198]].forEach(([n,px,py])=>{
      const s=vget(k,n);if(!s)return;const sp=spring('B_'+n);pushSpring(sp,s,dt,.00020);stepSpring(sp,90,4,dt);
      rotAt(s,px,py,Math.sin(t*1.15)*.05+clamp(sp.a,-.16,.16));
    });
    // 地面小白樹：設計稿的 22 棵＋左右補滿
    const w=vget(k,'wtree');if(w){groundTrees(cx,w,w.xs,t);groundTrees(cx,w,sideTreeXs(-200,DW+80),t)}
    // 左雪人：整隻輕晃、帽子點頭、圍巾飄、臉跟著游標、眨眼
    const lb=vget(k,'ls_body');
    if(lb){
      const base=[lb.x+lb.w/2,lb.y+lb.h*.9],rock=Math.sin(t*1.4)*.035;
      const ls=spring('Bls'),look=PTR.in?clamp((PTR.x-base[0])/110,-1,1)*3:Math.sin(t*.9+1.7)*2;ls.a+=(look-ls.a)*Math.min(1,dt*7);
      const hs=spring('Bhat'),hh=hitS(lb,0);if(hh&&!hs.in)hs.v+=5;hs.in=hh;stepSpring(hs,120,6,dt);
      const bp=(t+1.9)%4.3,blink=bp>4.05?Math.sin((bp-4.05)/.25*Math.PI):0;
      cx.save();cx.translate(base[0],base[1]);cx.rotate(rock);cx.translate(-base[0],-base[1]);
      spr(lb);
      const f=vget(k,'ls_face');if(f)cx.drawImage(f.img,f.x+ls.a,f.y,f.w,f.h);
      const e=vget(k,'ls_eyes');if(e){const cy=e.y+e.h*.5;cx.save();cx.translate(ls.a*1.15,cy);cx.scale(1,Math.max(.08,1-blink*.92));cx.translate(0,-cy);spr(e);cx.restore()}
      const sc=vget(k,'ls_scarf');if(sc)rotAt(sc,sc.x+sc.w*.4,sc.y+sc.h*.2,Math.sin(t*3.1)*.07);
      const h=vget(k,'ls_hat');if(h)rotAt(h,h.x+h.w*.65,h.y+h.h*.85,Math.sin(t*2.1)*.07-hs.a*.12);
      cx.restore();
    }
    // 杯子雪人：頭浮沉、帽子晃、熱氣往上飄
    const cup=vget(k,'cup');
    if(cup){
      spr(cup);
      ['steam1','steam2'].forEach((n,j)=>{const s=vget(k,n);if(!s)return;
        const N=14,sh=s.img.height/N,dh=s.h/N,ph=(t*.45+j*.5)%1,rise=(.5-ph)*9;
        cx.globalAlpha=Math.sin(ph*Math.PI);
        for(let i=0;i<N;i++)cx.drawImage(s.img,0,i*sh,s.img.width,sh+.6,s.x+Math.sin(i*.7-t*3.2+j)*2.6*(1-i/N*.6),s.y+i*dh+rise,s.w,dh+.4);
        cx.globalAlpha=1});
      const cs=spring('Bcup'),ch=hitS({x:cup.x,y:60,w:cup.w,h:120},0);if(ch&&!cs.in)cs.v+=6;cs.in=ch;stepSpring(cs,130,7,dt);
      const bob=Math.sin(t*1.9)*1.8-cs.a*7;
      cx.save();cx.translate(0,bob);
      const hd_=vget(k,'cup_head');if(hd_)spr(hd_);
      const ht=vget(k,'cup_hat');if(ht)rotAt(ht,ht.x+ht.w*.5,ht.y+ht.h*.9,Math.sin(t*1.9+.9)*.06+cs.a*.1);
      cx.restore();
    }
    // 右雪人：身體不動；五官轉向游標（或自動轉頭）；眼睛每 3.8 秒眨一次
    const body=vget(k,'sm_body'),face=vget(k,'sm_face'),eyes=vget(k,'sm_eyes');
    const tsp=spring('Bturn'),target=PTR.in&&body?clamp((PTR.x-body.x-body.w/2)/110,-1,1)*3.6:Math.sin(t*.9)*2.4;
    tsp.a+=(target-tsp.a)*Math.min(1,dt*7);const turn=tsp.a;
    const bp=t%3.8,blink=bp>3.55?Math.sin((bp-3.55)/.25*Math.PI):0;
    if(body)spr(body);
    if(face)cx.drawImage(face.img,face.x+turn,face.y,face.w,face.h);
    if(eyes){const cy=eyes.y+eyes.h*.5;cx.save();cx.translate(turn*1.15,0);cx.translate(0,cy);cx.scale(1,Math.max(.08,1-blink*.92));cx.translate(0,-cy);spr(eyes);cx.restore()}
    snow(t,dt);
  };
 },
 /* ───────── 跨年 B ───────── */
 'ny-B':()=>{
  const k='ny-B';
  /* 101 噴煙火：從塔尖與各節平台斜向射出火箭，抵達最高點爆開；塔尖另有持續噴泉火花。點擊塔身會一次射出一整排。 */
  // 發射點與方向（度；0=右、90=下、-90=上）：照 Charles 標的箭頭——從塔身兩側向外「放射」，
  // 左側由斜上到斜下、右側由斜上到斜下，塔尖與塔底不朝正上／正下噴
  const EM=[[152,58,-168,-132],[152,94,-178,-148],[148,130,165,195],[146,166,138,170],
            [184,58,-52,-22],[188,94,-34,-8],[192,130,-12,16],[194,166,10,42]];
  const PAL=['#ff58c8','#ff9a4a','#b36bff','#ffd76a','#ffffff','#ff4f6d'];
  const rk=[],pt=[],sp=[];let nextL=.3;
  const launch=(e)=>{
    const a=rnd(e[2],e[3])*Math.PI/180, v=rnd(150,250);
    rk.push({x:e[0],y:e[1],vx:Math.cos(a)*v,vy:Math.sin(a)*v,fuse:rnd(.6,1.1),c:PAL[Math.floor(rnd(0,PAL.length))]});
  };
  window.__nyBState=()=>({rk:rk.length,pt:pt.length,sp:sp.length});
  window.__nyBVolley=()=>{for(let i=0;i<8;i++)setTimeout(()=>launch(EM[Math.floor(rnd(0,EM.length))]),i*70)};
  const tower={x:130,y:10,w:80,h:210};
  const em=Array.from({length:34},()=>({x:rnd(60,250),y:rnd(60,218),v:rnd(10,26),s:rnd(.8,2.2),p:rnd(0,6),c:Math.random()<.5?'#ff58c8':'#ff9a4a'}));
  return (t,dt)=>{
    dt=dt||1/60;
    // ── 背景流動 ──
    // 大色帶：藍／洋紅兩種柔光帶緩緩橫移，疊加在底圖上
    cx.save();cx.globalCompositeOperation='lighter';
    for(let i=0;i<4;i++){
      const x=((t*26+i*470)%1900)-300, col=i%2?'255,70,190':'70,150,255', g=cx.createLinearGradient(x-260,0,x+260,0);
      g.addColorStop(0,`rgba(${col},0)`);g.addColorStop(.5,`rgba(${col},${i%2?.07:.11})`);g.addColorStop(1,`rgba(${col},0)`);
      cx.fillStyle=g;cx.save();cx.translate(x,109);cx.rotate(-.22);cx.translate(-x,-109);cx.fillRect(x-260,-120,520,460);cx.restore();
    }
    cx.restore();
    // 波浪：上方粉橘波浪沿水平方向漣漪起伏；右側藍色波浪沿垂直方向漣漪
    const wt=vget(k,'bg_wave_top');if(wt){const N=Math.round(wt.w/3),sw=wt.img.width/N,dw=wt.w/N;
      for(let i=0;i<N;i++){const dy=Math.sin(i*.07+t*1.3)*6+Math.sin(i*.19-t*2.1)*2.5;cx.drawImage(wt.img,i*sw,0,sw+.5,wt.img.height,wt.x+i*dw,wt.y+dy,dw+.4,wt.h)}}
    const wr=vget(k,'bg_wave_right');if(wr){const M=Math.round(wr.h/3),sh=wr.img.height/M,dh=wr.h/M;
      for(let j=0;j<M;j++){const dx=Math.sin(j*.09+t*1.1)*7+Math.sin(j*.23-t*1.9)*3;cx.drawImage(wr.img,0,j*sh,wr.img.width,sh+.5,wr.x+dx,wr.y+j*dh,wr.w,dh+.4)}}
    // ── 設計師拆層：光環 → 夕陽 → 101 → 彩帶 → 底部波浪（文字與煙火疊在上面） ──
    const ring=vget(k,'l_ring'),sun=vget(k,'l_sun'),t1=vget(k,'l_101'),rib=vget(k,'l_ribbon'),bd=vget(k,'l_band');
    const ov101=PTR.in&&PTR.x>tower.x&&PTR.x<tower.x+tower.w&&PTR.y>tower.y;
    if(ring){const c=ring.cx,d=ring.cy;
      for(let i=0;i<3;i++){const ph=(t*.32+i/3)%1,sc=1+ph*.42;cx.globalAlpha=(1-ph)*Math.min(1,ph*5)*.75;cx.save();cx.translate(c,d);cx.scale(sc,sc);cx.drawImage(ring.img,ring.x-c,ring.y-d,ring.w,ring.h);cx.restore()}
      cx.globalAlpha=1;rotAt(ring,c,d,0,1+.025*Math.sin(t*2.4),1+.025*Math.sin(t*2.4))}
    if(sun){const b=.5+.5*Math.sin(t*1.7);cx.globalCompositeOperation='lighter';glow(sun.cx,sun.cy,sun.r*1.5,'rgba(255,50,140,A)',.2+.22*b);cx.globalCompositeOperation='source-over';cx.globalAlpha=1;
      const sc=1+.022*Math.sin(t*1.7);rotAt(sun,sun.cx,sun.cy,0,sc,sc)}
    {const bx=91+(PTR.in?(PTR.x-770)*.012:0),by=78+Math.sin(t*1.8)*7,g=cx.createLinearGradient(bx-5,by-5,bx+5,by+5);g.addColorStop(0,'#ff3c8c');g.addColorStop(1,'#8a1ee0');cx.fillStyle=g;cx.beginPath();cx.arc(bx,by,4.6,0,7);cx.fill()}
    if(t1){spr(t1);
      const sp=spring('N101'),hit=!!ov101;if(hit&&!sp.in)sp.v+=6;sp.in=hit;stepSpring(sp,90,6,dt);
      cx.globalCompositeOperation='lighter';cx.globalAlpha=Math.min(1,.10+.16*(.5+.5*Math.sin(t*2.3))+(hit?.2:0)+Math.max(0,sp.a)*.4);spr(t1);cx.globalAlpha=1;cx.globalCompositeOperation='source-over';
      shimmerUp(t1,t,hit?1.1:2.6,.85)}
    if(rib){const N=110,sw=rib.img.width/N,dw=rib.w/N,mx=PTR.in?clamp(1-Math.abs(PTR.x-180)/260,0,1):0;
      for(let i=0;i<N;i++){const u=i/N,amp=(4+9*mx)*Math.sin(u*Math.PI)+2;const dy=Math.sin(u*9-t*2.6)*amp+Math.sin(u*4+t*1.4)*3;
        cx.drawImage(rib.img,i*sw,0,sw+.6,rib.img.height,rib.x+i*dw+Math.sin(t*.8)*8,rib.y+dy,dw+.5,rib.h)}}
    if(bd)flowBand(bd,t);
    cx.save();
    // 煙火：各自呼吸（縮放＋旋轉＋亮度），游標碰到會炸大一下
    vkind(k,'fw').forEach((s,i)=>{
      const sp=spring('Nf'+i),hit=hitS(s,4);if(hit&&!sp.in)sp.v+=7;sp.in=hit;stepSpring(sp,120,6,dt);
      const sc=1+.10*Math.sin(t*2.2+i*1.3)+sp.a*.35,rot=Math.sin(t*.7+i)*.12;
      cx.globalAlpha=.8+.2*Math.sin(t*3.1+i*2);
      cx.save();cx.translate(s.x+s.w/2,s.y+s.h/2);cx.rotate(rot);cx.scale(sc,sc);cx.drawImage(s.img,-s.w/2,-s.h/2,s.w,s.h);cx.restore();
    });
    cx.globalAlpha=1;
    // 文字：霓虹呼吸
    ['t_happy','t_new','t_2027'].forEach((n,i)=>{const s=vget(k,n);if(!s)return;spr(s);const a=.18+.18*Math.sin(t*1.8+i*.8);cx.globalCompositeOperation='lighter';cx.globalAlpha=a;spr(s);cx.globalCompositeOperation='source-over';cx.globalAlpha=1});
    const lg=vget(k,'logo');if(lg)spr(lg);
    const pn=vget(k,'cd_panel');if(pn)spr(pn);
    ['gold_top','gold_bot'].forEach(n=>{const s=vget(k,n);if(s)spr(s)});
    cx.restore();
    // ── 101 煙火 ──
    const over=PTR.in&&PTR.x>tower.x&&PTR.x<tower.x+tower.w&&PTR.y>tower.y&&PTR.y<tower.y+tower.h;
    nextL-=dt*(over?2.6:1);
    if(nextL<=0){launch(EM[Math.floor(rnd(0,EM.length))]);if(Math.random()<.5)launch(EM[Math.floor(rnd(0,EM.length))]);nextL=rnd(.2,.5)}
    for(let n=0;n<1;n++){const a=(-90+rnd(-55,55))*Math.PI/180,v=rnd(45,110);sp.push({x:168+rnd(-2,2),y:15,vx:Math.cos(a)*v,vy:Math.sin(a)*v,l:0,L:rnd(.35,.7),c:Math.random()<.6?'#ffd76a':'#ff9a4a'})}
    for(let i=rk.length-1;i>=0;i--){const r=rk[i];r.vy+=110*dt;r.x+=r.vx*dt;r.y+=r.vy*dt;r.fuse-=dt;
      sp.push({x:r.x,y:r.y,vx:rnd(-8,8),vy:rnd(-8,8),l:0,L:.3,c:'#ffe9b0'});
      if(r.fuse<=0||r.y<3||r.y>205||r.x<2||r.x>1538){const n=Math.floor(rnd(38,64)),big=Math.random()<.3?1.4:1;
        for(let j=0;j<n;j++){const a=j/n*Math.PI*2+rnd(-.05,.05),v=rnd(35,85)*big;pt.push({x:r.x,y:r.y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,l:0,L:rnd(1.0,1.6),c:Math.random()<.78?r.c:PAL[Math.floor(rnd(0,PAL.length))]})}
        pt.push({x:r.x,y:r.y,vx:0,vy:0,l:0,L:.35,c:'#ffffff',flash:1});rk.splice(i,1)}}
    cx.globalCompositeOperation='lighter';
    for(const q of [sp,pt]){for(let i=q.length-1;i>=0;i--){const p=q[i];p.l+=dt;if(p.l>=p.L){q.splice(i,1);continue}
      if(!p.flash){p.vy+=(q===pt?55:20)*dt;p.vx*=.992}p.x+=p.vx*dt;p.y+=p.vy*dt;
      const f=1-p.l/p.L;cx.globalAlpha=f;cx.fillStyle=p.c;
      if(p.flash){glow(p.x,p.y,34*(1-f)+10,'rgba(255,255,255,A)',.8*f)}else{cx.beginPath();cx.arc(p.x,p.y,(q===pt?1.7:1.2)*f+.5,0,7);cx.fill()}}}
    cx.globalAlpha=1;
    const br=.5+.5*Math.sin(t*1.6);
    glow(165,125,150,'rgba(255,60,200,A)',.10+.12*br);glow(210,128,95,'rgba(255,130,40,A)',.08+.08*br);
    for(const e of em){e.y-=e.v*dt;if(e.y<20){e.y=rnd(190,218);e.x=rnd(60,250)}
      cx.globalAlpha=Math.max(0,Math.min(1,(e.y-20)/70))*.8*(.5+.5*Math.sin(t*3+e.p));cx.fillStyle=e.c;cx.beginPath();cx.arc(e.x+Math.sin(t+e.p)*6,e.y,e.s,0,7);cx.fill()}
    [[840,72,1188],[1049,142,1422]].forEach((L,i)=>{const ph=((t*.33+i*.45)%1.15),x=L[0]+(L[2]-L[0])*ph;
      if(ph<1){const g=cx.createLinearGradient(x-70,0,x+8,0);g.addColorStop(0,'rgba(255,220,130,0)');g.addColorStop(1,'rgba(255,236,170,.95)');
        cx.globalAlpha=1;cx.fillStyle=g;cx.fillRect(x-70,L[1]-1.2,78,2.4);glow(x,L[1],16,'rgba(255,230,150,A)',.7)}});
    cx.globalCompositeOperation='source-over';cx.globalAlpha=1;
  };
 },
 /* ───────── 跨年 A ───────── */
 'ny-A':()=>{
  const k='ny-A';
  /* 誇張版煙火：數量多、炸得大、慢動作（0.55 倍速），帶拖尾；類型輪流：單圈／雙圈／牡丹／垂柳 */
  const PAL=[['#ffd76a','#ffb830','#fff1b8'],['#ffffff','#cfe8ff','#9ec9ff'],['#ffb36a','#ff7a5a','#ffe0a0'],['#ffd76a','#ff9ad0','#ffffff']];
  const ZONES=[[500,780,24,150],[1180,1520,24,170],[780,1160,8,40],[300,520,20,60],[1180,1520,100,175]];
  let bursts=[],nextAt=0,tt=0;
  const make=(x,y,pal)=>{
    const type=Math.floor(rnd(0,4)),n=Math.floor(rnd(90,150)),ps=[];
    for(let i=0;i<n;i++){
      let a=i/n*Math.PI*2,v=rnd(170,250),kk=1.1,g=26,life=rnd(2.6,3.6);
      if(type===0){v=rnd(210,240)}                              // 單圈
      if(type===1){v=(i%2?rnd(110,140):rnd(220,250))}           // 雙圈
      if(type===2){a+=rnd(-.2,.2);v=rnd(60,260)}                // 牡丹（散開）
      if(type===3){v=rnd(150,230);kk=.85;g=95;life=rnd(3.2,4.2)} // 垂柳（下垂）
      ps.push({a,v,k:kk,g,L:life,c:pal[i%pal.length],tw:rnd(0,6.28)});
    }
    return {x,y,t:tt,ps,flash:1};
  };
  window.__nyAFire=(x,y)=>bursts.push(make(x,y,PAL[Math.floor(rnd(0,PAL.length))]));
  return (t,dt)=>{
    dt=dt||1/60;tt+=dt*.55;                                       // 慢動作
    cityA(t,dt);
    const lg=vget(k,'logo');if(lg)spr(lg);
    // 5 組煙火圖層：放大呼吸、旋轉、亮度，游標碰到炸得更大
    vkind(k,'fw').forEach((s,i)=>{
      if(s.name==='fw5'){['cd_panel','cd_lines'].forEach(n=>{const q=vget(k,n);if(q){cx.globalAlpha=1;spr(q)}})}
      const sp=spring('Af'+i),hit=hitS(s,4);if(hit&&!sp.in)sp.v+=10;sp.in=hit;stepSpring(sp,100,5,dt);
      const sc=1.12+.28*Math.sin(t*1.6+i*1.1)+sp.a*.6,rot=Math.sin(t*.5+i*1.7)*.2;
      cx.globalAlpha=.8+.2*Math.sin(t*2.9+i*2.2);
      cx.save();cx.translate(s.x+s.w/2,s.y+s.h/2);cx.rotate(rot);cx.scale(sc,sc);cx.drawImage(s.img,-s.w/2,-s.h/2,s.w,s.h);cx.restore();
    });
    cx.globalAlpha=1;
    const y27=vget(k,'t_2027');if(y27){spr(y27);shimmer(y27,t,4.5,.9)}
    const hp=vget(k,'t_happy');if(hp){spr(hp);const a=.15+.15*Math.sin(t*1.7);cx.globalCompositeOperation='lighter';cx.globalAlpha=a;spr(hp);cx.globalCompositeOperation='source-over';cx.globalAlpha=1}
    // 發射：約每 0.5～0.9 秒一發（慢動作時間軸）
    if(tt>=nextAt){const z=ZONES[Math.floor(rnd(0,ZONES.length))];bursts.push(make(rnd(z[0],z[1]),rnd(z[2],z[3]),PAL[Math.floor(rnd(0,PAL.length))]));nextAt=tt+rnd(.5,.9)}
    bursts=bursts.filter(b=>tt-b.t<4.4);
    cx.globalCompositeOperation='lighter';
    for(const b of bursts){
      const tau=tt-b.t;
      if(tau<.5){const f=1-tau/.5;cx.globalAlpha=1;glow(b.x,b.y,90*(1-f)+30,'rgba(255,236,190,A)',.9*f)}
      for(const p of b.ps){
        if(tau>p.L)continue;
        const pos=(u)=>{const d=p.v*(1-Math.exp(-p.k*u))/p.k;return [b.x+Math.cos(p.a)*d,b.y+Math.sin(p.a)*d+p.g*u*u*.5]};
        const [x,y]=pos(tau),[x0,y0]=pos(Math.max(0,tau-.18));
        const f=1-tau/p.L,al=Math.max(0,f)*(.75+.25*Math.sin(tau*14+p.tw));
        cx.globalAlpha=al*.55;cx.strokeStyle=p.c;cx.lineWidth=1.6*f+.4;cx.beginPath();cx.moveTo(x0,y0);cx.lineTo(x,y);cx.stroke();   // 拖尾
        cx.globalAlpha=al;cx.fillStyle=p.c;cx.beginPath();cx.arc(x,y,2.4*f+.7,0,7);cx.fill();
        if(f<.4&&Math.random()<.05){cx.globalAlpha=al;glow(x,y,7,'rgba(255,240,200,A)',.9)}   // 尾端閃爍
      }
    }
    cx.globalAlpha=1;glow(972,104,230,'rgba(255,196,70,A)',.05+.05*(.5+.5*Math.sin(t*2.2)));
    cx.globalCompositeOperation='source-over';
  };
 }
};

/* 點擊 101 塔身：跨年 B 一次噴一排煙火 */
(function(){
  const el=document.getElementById('hd');if(!el)return;
  el.addEventListener('pointerdown',e=>{
    const r=el.getBoundingClientRect(),u=1541/r.width,x=(e.clientX-r.left)*u,y=(e.clientY-r.top)*u;
    if(x>125&&x<215&&y<220&&window.__nyBVolley&&el.dataset.k==='ny-B')window.__nyBVolley();
  });
})();

(function(){
  const el=document.getElementById('hd');if(!el)return;
  el.addEventListener('pointerdown',e=>{
    if(el.dataset.k!=='ny-A'||!window.__nyAFire)return;
    const r=el.getBoundingClientRect(),u=1541/r.width;window.__nyAFire((e.clientX-r.left)*u,(e.clientY-r.top)*u);
  });
})();

/* 跨年 A 的煙火場：客戶版頭圖兩側的空白處也放（Charles 12-07：「動態煙火效果擴大」）。
   做法同頭圖裡的慢動作煙火（單圈／雙圈／牡丹／垂柳＋拖尾），在 g 上畫，座標＝設計稿單位；zones() 回傳 [[x0,x1,y0,y1],…]。 */
function makeFwField(g,zones){
  const PAL=[['#ffd76a','#ffb830','#fff1b8'],['#ffffff','#cfe8ff','#9ec9ff'],['#ffb36a','#ff7a5a','#ffe0a0'],['#ffd76a','#ff9ad0','#ffffff']];
  let bursts=[],nextAt=0,tt=0;
  const make=(x,y,pal)=>{
    const type=Math.floor(rnd(0,4)),n=Math.floor(rnd(90,150)),ps=[];
    for(let i=0;i<n;i++){
      let a=i/n*Math.PI*2,v=rnd(170,250),kk=1.1,gr=26,life=rnd(2.6,3.6);
      if(type===0)v=rnd(210,240);
      if(type===1)v=(i%2?rnd(110,140):rnd(220,250));
      if(type===2){a+=rnd(-.2,.2);v=rnd(60,260)}
      if(type===3){v=rnd(150,230);kk=.85;gr=95;life=rnd(3.2,4.2)}
      ps.push({a,v,k:kk,g:gr,L:life,c:pal[i%pal.length],tw:rnd(0,6.28)});
    }
    return {x,y,t:tt,ps};
  };
  return (dt,live)=>{
    tt+=dt*.55;
    const Z=zones();
    if(live!==false&&Z.length&&tt>=nextAt){const z=Z[Math.floor(rnd(0,Z.length))];bursts.push(make(rnd(z[0],z[1]),rnd(z[2],z[3]),PAL[Math.floor(rnd(0,PAL.length))]));nextAt=tt+rnd(.16,.34)/Math.max(1,Z.length/2)}
    bursts=bursts.filter(b=>tt-b.t<4.4);
    g.save();g.globalCompositeOperation='lighter';
    for(const b of bursts){
      const tau=tt-b.t;
      if(tau<.5){const f=1-tau/.5,R=90*(1-f)+30,gr=g.createRadialGradient(b.x,b.y,0,b.x,b.y,R);gr.addColorStop(0,`rgba(255,236,190,${.9*f})`);gr.addColorStop(1,'rgba(255,236,190,0)');g.globalAlpha=1;g.fillStyle=gr;g.fillRect(b.x-R,b.y-R,R*2,R*2)}
      for(const p of b.ps){
        if(tau>p.L)continue;
        const pos=u=>{const d=p.v*(1-Math.exp(-p.k*u))/p.k;return [b.x+Math.cos(p.a)*d,b.y+Math.sin(p.a)*d+p.g*u*u*.5]};
        const [x,y]=pos(tau),[x0,y0]=pos(Math.max(0,tau-.18));
        const f=1-tau/p.L,al=Math.max(0,f)*(.75+.25*Math.sin(tau*14+p.tw));
        g.globalAlpha=al*.55;g.strokeStyle=p.c;g.lineWidth=1.6*f+.4;g.beginPath();g.moveTo(x0,y0);g.lineTo(x,y);g.stroke();
        g.globalAlpha=al;g.fillStyle=p.c;g.beginPath();g.arc(x,y,2.4*f+.7,0,7);g.fill();
      }
    }
    g.restore();
  };
}
