// Shared helpers for the HLB Food Insecurity dashboard
const LOGO = '<img class=\"dsa-mark\" src=\"dsa_initials.png\" alt=\"Data Science Alliance\">';
const COST_PER_MEAL = 3.84;

function header(active){
  const one=!!document.getElementById('insights');
  const links=[['insights','Insights'],['map','Map'],['methodology','HLB Methodology']];
  document.getElementById('hdr').innerHTML =
    `<header class="site-hdr"><a class="brand" href="${one?'#insights':'index.html'}">${LOGO}<span class="brand-div"></span><div><b>San Diego Food Insecurity Dashboard</b><img class="dsa-word" src="dsa_wordmark.svg" alt=""></div></a>
     <nav class="nav">${links.map(l=>`<a href="${one?'':'index.html'}#${l[0]}" data-sec="${l[0]}" class="${l[0]===active?'active':''}">${l[1]}</a>`).join('')}</nav></header>`;
  if(one) scrollSpy();
}
function scrollSpy(){
  const ids=['insights','map','methodology'], hdr=document.getElementById('hdr');
  const setH=()=>document.documentElement.style.setProperty('--hdr-h',hdr.offsetHeight+'px');
  setH(); window.addEventListener('resize',setH);
  const upd=()=>{
    const y=hdr.offsetHeight+Math.min(160,innerHeight*.35); let cur=ids[0];
    for(const id of ids){const el=document.getElementById(id); if(el&&el.getBoundingClientRect().top<=y) cur=id;}
    if(innerHeight+scrollY>=document.documentElement.scrollHeight-4) cur=ids[ids.length-1];
    document.querySelectorAll('.nav a[data-sec]').forEach(a=>a.classList.toggle('active',a.dataset.sec===cur));
  };
  window.addEventListener('scroll',upd,{passive:true}); window.addEventListener('resize',upd); upd();
  if(location.hash){const el=document.getElementById(location.hash.slice(1)); if(el) setTimeout(()=>el.scrollIntoView(),60);}
}
async function loadData(){ return (await fetch('data.json')).json(); }
const fmt = (n,d=0)=> n==null||isNaN(n) ? '—' : Number(n).toLocaleString('en-US',{maximumFractionDigits:d,minimumFractionDigits:d});
const fmtM = (n,d=1)=> n==null||isNaN(n)?'—':(n/1e6).toLocaleString('en-US',{maximumFractionDigits:d,minimumFractionDigits:d})+'M';
const pct = (n,d=0)=> n==null||isNaN(n)?'—':(n*100).toFixed(d)+'%';
const sum = a => a.reduce((s,x)=>s+x,0);
function aboveFpl150(z){ return z.fi-z.fi_lt150; }
function aboveFpl200(z){ return z.fi_200_300+z.fi_300_400+z.fi_400p; }
function totals(data){
  const Z=data.zips, S=k=>sum(Z.map(z=>z[k]||0));
  return {zips:Z.length, hh:S('hh'), people:S('people'), fi:S('fi'), fiHh:S('fi_hh'), severe:S('severe'), sevHh:S('sev_hh'), hhAbove150:S('fi_hh_above150'),
    lt150:S('fi_lt150'), b150:S('fi_150_200'), b200:S('fi_200_300'), b300:S('fi_300_400'), b400:S('fi_400p'),
    above200:S('fi_200_300')+S('fi_300_400')+S('fi_400p'), above150:S('fi')-S('fi_lt150'), short:S('short'), meals:S('meals')};
}
