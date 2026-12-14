!function(){
var IMG="https://rougeb2car.vtexassets.com/assets/vtex.file-manager-graphql/images/",URL="https://www.perfumeriasrouge.com/";
/* Las fotos originales pesan 0,5-2,4 MB: el CDN de VTEX las devuelve achicadas (y en webp si el navegador lo acepta) */
var SIZE="?width=600&aspect=true",INTERVAL=3000;
/* key = clase para ajustes de CSS; desc = bajada de la card abierta; tint = luz detrás del producto */
var DATA=[
{key:"dg",name:"Dolce & Gabbana",desc:"El lujo y la pasión de Italia.",url:URL+"page-dolce-gabbana",tint:"rgba(230,195,130,.55)",img:"c60cc63b-7fdb-4171-9d50-87ecb28506ba___e0ff181c1ee4c9ed8477b99dc9682928.png"},
{key:"versace",name:"Versace",desc:"Fragancias audaces de inspiración mítica.",url:URL+"versace",tint:"rgba(225,120,60,.55)",img:"10fc8a98-8b16-481e-b5d2-4911a3933e3b___fda8257d66a908cab9174dcb71bd0e26.png"},
/* Mugler va acá: falta su imagen y link */
{key:"zadig",name:"Zadig & Voltaire",desc:"Espíritu rock con elegancia parisina.",url:URL+"zadig-voltaire-page",tint:"rgba(235,170,130,.55)",img:"b687136f-740a-447d-ab30-07e4b0051455___dd54c770b749679ff59d9bb99c3ef5eb.png"},
{key:"hermes",name:"Hermès",desc:"Fragancias con la elegancia de la maison.",url:URL+"hermes?_q=hermes&map=ft",tint:"rgba(250,165,105,.55)",img:"cb91bd40-0a8f-45b7-99e8-8bb49517b255___b18392fe9852a60b6a887cc22286fbe3.png"},
{key:"tommy",name:"Tommy Hilfiger",desc:"Clásicos americanos, siempre frescos.",url:URL+"tommy-hilfiger",tint:"rgba(230,90,90,.5)",img:"1d283bd8-1b06-4caa-b1b7-d6ed666f4fbc___aa634fe37308806a29f705ef0ccc4f16.png"},
{key:"issey",name:"Issey Miyake",desc:"Fragancias puras, inspiradas en el agua.",url:URL+"issey-miyake-page",tint:"rgba(245,175,195,.55)",img:"82a517c7-f5d6-4e35-b3b2-cb55f049d726___70562ec07ca1243bd3e2b7c854d6f4bb.png"},
{key:"azzaro",name:"Azzaro",desc:"Fragancias masculinas con carácter.",url:URL+"azzaro",tint:"rgba(235,185,70,.55)",img:"90e9905b-239f-4cd1-9367-ff34890caaf2___a00903b68b7de6a72615a3769bbc2439.png"},
{key:"drunk",name:"Drunk Elephant",desc:"Skincare con activos que se notan.",url:URL+"drunk-elephant?order=OrderByReleaseDateDESC",tint:"rgba(245,210,90,.55)",img:"147ec0b4-f537-492b-9639-ea981d2a9dbe___a3c98cfcbc7cf9bec47ec6c60bbad36b.png"},
{key:"pupa",name:"Pupa",desc:"Maquillaje de Milán con estilo propio.",url:URL+"pupa",tint:"rgba(240,150,170,.55)",img:"a619d736-6ca1-4e95-8437-215193d7245e___5665dd5ed0d7458bf508195d061673c9.png"},
{key:"filorga",name:"Filorga",desc:"Tratamientos antiedad de laboratorio francés.",url:URL+"filorga",tint:"rgba(170,195,225,.6)",img:"523c331e-c3ac-4fc3-80ea-d3251d978c30___4e159b35569bc431eb22dcc8a3965e43.png"},
{key:"naj",name:"Naj Oleari",desc:"Color italiano para todos los días.",url:URL+"naj-oleari",tint:"rgba(215,160,190,.55)",img:"ff8011f4-0ee7-4265-82ca-338c8688c3a3___4704db53a430f67484ad356d67c32546.png"}
];
function $(id){return document.getElementById(id)}
var shelf=$("cc-shelf"),dotsEl=$("cc-dots");
var N=DATA.length,active=0,hover=false,timer=null,cells=[],dots=[],target=-1,scrollRaf=null,touchT=null;
var reduce=false;try{reduce=window.matchMedia("(prefers-reduced-motion: reduce)").matches}catch(e){}
function go(u){try{window.top.location.href=u}catch(e){window.location.href=u}}
function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;")}
function mob(){return window.matchMedia("(max-width:768px)").matches}
/* Celdas: producto en el estante; la activa se despliega como card */
DATA.forEach(function(d,i){
var b=document.createElement("button");b.type="button";b.className="cc-cell cc-"+d.key;b.style.setProperty("--tint",d.tint);
b.setAttribute("aria-label",d.name+": ver la marca");
b.innerHTML='<span class="cc-card" aria-hidden="true"><span class="cc-ring"></span><span class="cc-bar"></span></span>'+
'<img class="cc-img" src="'+IMG+d.img+SIZE+'" alt="" loading="lazy">'+
'<span class="cc-meta" aria-hidden="true"><span class="cc-label">'+esc(d.name)+'</span></span>'+
'<span class="cc-info" aria-hidden="true"><span class="cc-head"><span class="cc-name">'+esc(d.name)+'</span><span class="cc-desc">'+esc(d.desc)+'</span></span>'+
'<span class="cc-go">VER MARCA <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span></span>';
b.addEventListener("mouseenter",function(){if(window.matchMedia("(hover:hover)").matches)set(i)});
b.addEventListener("focus",function(){set(i)});
b.addEventListener("click",function(){if(i===active||mob())go(d.url);else set(i)});
shelf.appendChild(b);cells.push(b);
if(dotsEl){var s=document.createElement("span");dotsEl.appendChild(s);dots.push(s)}});
shelf.addEventListener("mouseenter",function(){hover=true;bar();schedule()});
shelf.addEventListener("mouseleave",function(){hover=false;bar();schedule()});
/* Mobile: carrusel con swipe */
function step(){return cells.length>1?cells[1].offsetLeft-cells[0].offsetLeft:1}
shelf.addEventListener("scroll",function(){if(!mob()||scrollRaf)return;if(target>=0){if(Math.abs(shelf.scrollLeft-target)<3)target=-1;return}
scrollRaf=requestAnimationFrame(function(){scrollRaf=null;var k=Math.max(0,Math.min(N-1,Math.round(shelf.scrollLeft/step())));if(k!==active)set(k,false,true)})},{passive:true});
shelf.addEventListener("wheel",function(){target=-1},{passive:true});
shelf.addEventListener("touchstart",function(){target=-1;clearTimeout(touchT);hover=true;bar();schedule()},{passive:true});
shelf.addEventListener("touchend",function(){clearTimeout(touchT);touchT=setTimeout(function(){hover=false;bar();schedule()},2500)},{passive:true});
function auto(){return!reduce&&!hover}
function bar(){cells.forEach(function(c,i){c.querySelector(".cc-bar").innerHTML=(i===active&&auto())?'<span class="cc-prog" style="animation-duration:'+INTERVAL+'ms"></span>':""})}
function schedule(){clearTimeout(timer);if(auto())timer=setTimeout(function(){set(active+1,true)},INTERVAL)}
function set(i,fromAuto,noScroll){var n=(i+N)%N;if(n===active&&!fromAuto&&cells[n].classList.contains("on"))return;active=n;
cells.forEach(function(c,k){c.classList.toggle("on",k===active);c.setAttribute("aria-expanded",k===active?"true":"false")});
dots.forEach(function(s,k){s.classList.toggle("on",k===active)});
if(mob()&&!noScroll){var L=cells[active].offsetLeft-cells[0].offsetLeft;target=Math.abs(shelf.scrollLeft-L)<3?-1:L;shelf.scrollTo({left:L,behavior:reduce?"auto":"smooth"})}
bar();schedule()}
set(0,true);
}();
