/* 給設計師的調整清單：頁面下方空白處，隨上方切換的方案顯示 */
const BRIEF_ALL={
 shared:[
  '導覽、倒數數字、跑馬燈、社群圖示、搜尋框是用網頁字做的，請提供字型名稱與色碼。',
  '手機版：請確認是另出一版，還是沿用桌機縮小。'
 ],
 'ny-A':{title:'跨年 A・金藍煙火',items:[],extra:['台北 101、摩天輪、城市剪影、倒數計時框：拆層已收到並換上，目前沒有待處理項目。']},
 'ny-B':{title:'跨年 B・101 霓虹',items:[],extra:['台北 101、夕陽光環、兩款流動彩帶：拆層已收到並換上，目前沒有待處理項目。']},
 'xmas-A':{title:'聖誕 A・紅綠禮盒',items:[],extra:['Merry Christmas 逐字、三棵樹、6 個禮物與吊球、右上 6 顆吊飾：全部由我從 AI 檔拆出，不需設計師處理。']},
 'xmas-B':{title:'聖誕 B・雪景小鎮',items:[],extra:['兩棵樹、20 間房子、雪人（身體、眼睛、五官）、小白樹：全部由我從 AI 檔拆出，不需設計師處理。']}
};
function renderBrief(k){
  const el=document.getElementById('brief'); if(!el)return;
  const b=BRIEF_ALL[k];
  el.innerHTML=
   `<h2>給設計師的調整清單<span>${b.title}</span></h2>`+(b.items.length?`<p class="lg">圖上黃框＝<b>請設計師處理的物件</b>；每項前面的藍色標籤＝<b>要做的動作</b>（拆層／補完整／提供乾淨版）。</p>`:'')+
   (b.items.length?`<img src="out/brief/${k}.jpg" alt="${b.title} 標註圖">`:'')+
   (b.items.length?`<ol class="bl">`+b.items.map((it,i)=>`<li><b>${i+1}</b><em class="act">${it[2]}</em><span>${it[0]}</span><i class="${it[1]==='必要'?'must':'opt'}">${it[1]}</i></li>`).join('')+`</ol>`:'')+
   (b.extra.length?`<ul class="bx">${b.extra.map(t=>`<li>${t}</li>`).join('')}</ul>`:'')+
   `<h3>四案共通</h3><ul class="bx">${BRIEF_ALL.shared.map(t=>`<li>${t}</li>`).join('')}</ul>`;
}
