(()=>{
'use strict';
const themes=[
['club','Gentlemen’s Club','01-gentlemens-club','#b67c49','Welcome aboard.','Do come in. Draw up a chair in our little corner of the internet. Joy and Deepthot would be delighted to pour you something almost, but not completely unlike tea.'],
['lounge','Minimalist Lounge','02-minimalist-lounge-labeled-mug','#9abfcf','Welcome aboard.','Our little corner of the internet. Stay for something almost, but not completely unlike tea.'],
['vault','Brutalist Vault','03-brutalist-vault','#e7bb51','Welcome aboard.','This is our little corner of the internet. The machine is Deepthot.'],
['greenhouse','Organic Greenhouse','04-organic-greenhouse-labeled-mug','#889855','Welcome aboard.','Come wander around our little corner of the internet. Watch your head by the vines.'],
['terminal','Terminal Void',null,'#35ff62','Welcome aboard.','$ pwd → our little corner of the internet'],
['joy','Joy on Her Best Day','06-joy-on-her-best-day-v2','#4d9295','Hi, I’m Joy!','This is my friend Deepthot who needed something to do after giving their answer, so hangs out with me. Come over and get a nice hot mug of tea.']
];
const aestheticIcons=[
 '<path d="M5 12V8a3 3 0 0 1 3-3h8a3 3 0 0 1 3 3v4"/><path d="M5 12a2 2 0 0 0-4 0v6h22v-6a2 2 0 0 0-4 0v2H5zM4 18v3m16-3v3"/>',
 '<circle cx="12" cy="12" r="8"/>',
 '<path d="m8 3 8 0 5 9-5 9H8l-5-9z"/><circle cx="12" cy="12" r="3"/>',
 '<path d="M5 15h14l-2 7H7zM12 15V7m0 4c-5 0-7-3-7-7 4 0 7 2 7 7Zm0-3c0-4 3-6 7-6 0 4-3 6-7 6Z"/>',
 '<path d="m5 6 6 6-6 6m9 0h6"/>',
 '<circle cx="12" cy="12" r="9"/><path d="M8 10h.1m7.9 0h.1M8 16h8"/>'
];
function themeIcon(i){return '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.15" stroke-linecap="round" stroke-linejoin="round">'+aestheticIcons[i]+'</svg>'}
const config=window.deepthotConfig;
const allowed=themes.map(t=>t[0]);
let theme=new URL(location.href).searchParams.get("dt_theme");
if(!allowed.includes(theme)){try{theme=localStorage.getItem("deepthot-theme")}catch{}}
if(!allowed.includes(theme))theme=themes[Math.floor(Math.random()*themes.length)][0];
const element=(tag,attrs={},content="")=>{const el=document.createElement(tag);Object.entries(attrs).forEach(([k,v])=>el.setAttribute(k,v));el.textContent=content;return el};
function apply(){
 const t=themes.find(x=>x[0]===theme);
 document.documentElement.dataset.deepthotTheme=theme;
 try{localStorage.setItem("deepthot-theme",theme)}catch{}
 const h=document.getElementById("dt-hero");if(!h)return;
 h.querySelector("h1").textContent=config.view==="public"?t[4]:config.view==="admin"?"Administration":"Welcome home.";
 h.querySelector("p").textContent=config.view==="public"?t[5]:config.view==="admin"?"Infrastructure and application administration.":"Your everyday Deepthot applications.";
 const art=h.querySelector("#dt-art"),ascii=h.querySelector("#dt-ascii");
 art.hidden=!t[2];ascii.hidden=!!t[2];if(t[2]){art.src="/images/deepthot/"+t[2]+".webp";art.alt=t[1]+" — Joy and Deepthot";}
 h.querySelectorAll(".dt-selector").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.id===theme)));
}
function install(){
 if(!document.getElementById("dt-hero")){
  const container=document.getElementById("page_container")||document.querySelector("main")||document.getElementById("__next");
  if(!container)return;
  const h=element("section",{id:"dt-hero","aria-label":"Welcome to Deepthot"});
  const drive=element("div",{id:"dt-drive",role:"group","aria-label":"Infinite Improbability Drive"});
  themes.forEach((t,i)=>{const b=element("button",{type:"button",class:"dt-selector","aria-label":t[1],title:t[1],"data-id":t[0],style:"--lamp:"+t[3]});b.innerHTML=themeIcon(i);b.addEventListener("click",()=>{theme=t[0];apply()});drive.append(b)});
  const rnd=element("button",{type:"button",class:"dt-random","aria-label":"Don't Panic — random aesthetic",title:"Infinite Improbability Drive"},"DON’T PANIC");
  rnd.addEventListener("click",()=>{const opts=allowed.filter(x=>x!==theme);theme=opts[Math.floor(Math.random()*opts.length)];apply()});drive.append(rnd);
  const copy=element("div",{id:"dt-copy"});copy.append(element("h1"),element("p"));
  if(config.signin)copy.append(element("a",{id:"dt-signin",href:config.signin},"Sign in"));
  const art=element("img",{id:"dt-art",alt:""}),ascii=element("pre",{id:"dt-ascii",hidden:""},"DEEPTHOT SYSTEMS\n\n > 42_\n\n     [ TEA ]");
  h.append(drive,copy,art,ascii);container.prepend(h);apply();
 }
 for(const [id,tabs] of Object.entries(config.tabs)){
  const target=document.getElementById(id);
  if(!target||target.querySelector(".dt-tabs"))continue;
  // Attach as sibling when Homepage makes the entire entry a link; don't nest links.
  const host=target.matches("a")?target.parentElement:target;
  if(!host||host.querySelector(".dt-tabs"))continue;
  const row=element("div",{class:"dt-tabs","aria-label":"Related interfaces"});
  for(const t of tabs)row.append(element("a",{href:t.href},t.label));
  host.append(row);
 }
}
document.addEventListener("click",event=>{
 const a=event.target.closest("a[href]");if(!a)return;
 // Only explicitly verified themed-entry URLs get the harmless theme hint.
 const dest=new URL(a.href,location.href);
 const base=new URL(dest.href);base.searchParams.delete("dt_theme");
 if(!config.themedLinks.includes(base.href)&&base.href!==config.signin)return;
 dest.searchParams.set("dt_theme",theme);a.href=dest.href;
},true);
let pending=false;
const observer=new MutationObserver(()=>{if(!pending){pending=true;requestAnimationFrame(()=>{pending=false;install()})}});
observer.observe(document.documentElement,{childList:true,subtree:true});
install();
})();
