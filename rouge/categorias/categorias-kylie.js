!function(){
var URL="https://www.perfumeriasrouge.com/",IMG="https://rougeb2car.vtexassets.com/assets/vtex.file-manager-graphql/images/";
/* Fotos del cliente subidas a VTEX (PNG 1254x1254 con margen transparente). El CDN las achica (SIZE) pero no recorta:
   crop = [x, y, ancho, alto] del producto, en fracciones de la foto; se dibuja en un canvas solo esa zona para que apoye en el piso. */
var SIZE="?width=700&aspect=true",INTERVAL=3000;
/* key = clase para ajustes de CSS; name = título del producto (sin descripción); tint = luz detrás del producto */
var DATA=[
{key:"skin",name:"Skin Tint Blurring Elixir",url:URL+"skin-tint-blurring-elixir-co0-188-019-200/p?skuId=33349",tint:"rgba(240,200,190,.6)",img:IMG+"ff37c21c-c71f-4e2a-ab6e-e582c1ab4cce___fa2e2174f2704dd180d66cb1df656da1.png",crop:[0.2624,0.0965,0.4753,0.8102]},
{key:"mascara",name:"Kylash Volume Mascara",url:URL+"kylash-volume-mascara-co0-188-012-112/p?skuId=33389",tint:"rgba(245,175,200,.55)",img:IMG+"71945cc4-ef5d-46d6-93ca-8619006fbdd2___e64c53ac402f78fd8b7e1a971039e3a9.png",crop:[0.4378,0.0797,0.1244,0.8397]},
{key:"matte",name:"Matte Lip Kit",url:URL+"matte-lip-kit-co0-188-013-700/p?skuId=33375",tint:"rgba(230,150,150,.55)",img:IMG+"4d553c57-8d9f-4666-8770-2537f32658e1___fb1f36d341edde1246628feabef1ee62.png",crop:[0.2137,0.0941,0.5694,0.8421]},
{key:"glossy",name:"Glossy Lip Kit",url:URL+"glossy-lip-kit-co0-188-005-828/p?skuId=33386",tint:"rgba(240,160,180,.55)",img:IMG+"aeaad5ed-3993-4ddc-9dcc-682a72285341___5e97c3027bf0e6405f6ea54a38de4a16.png",crop:[0.1986,0.0925,0.5997,0.8134]},
{key:"butter",name:"Lip Butter",url:URL+"lip-butter-co0-189-020-010/p?skuId=33370",tint:"rgba(245,200,170,.55)",img:IMG+"61c7e9bf-7252-4696-baac-3e7e5fd7f8ed___fc9e4c9a6428e2983fb98eb0f30e801d.png",crop:[0.3764,0.0542,0.248,0.9051]},
{key:"concealer",name:"Power Plush Longwear Concealer",url:URL+"power-plush-longwear-concealer-co0-188-002-251/p?skuId=33336",tint:"rgba(240,215,180,.6)",img:IMG+"adf0ea54-5956-4f8e-9095-6fccc6534603___1d56af4300477b5f624e90bdfafc6682.png",crop:[0.4219,0.0957,0.1555,0.8102]},
{key:"liner",name:"Kyliner Brush Tip Liquid Eyeliner Pen",url:URL+"kyliner-brush-tip-liquid-eyeliner-pen-co0-188-010-030/p?skuId=33390",tint:"rgba(245,175,200,.55)",img:IMG+"654cc072-18d7-47c9-af30-32e20947ff98___0c70553543590b369f08d2547c3cf8d3.png",crop:[0.3174,0.0957,0.4003,0.8086]},
{key:"blush",name:"Hybrid Blush",url:URL+"hybrid-blush-co0-188-000-354/p?skuId=33346",tint:"rgba(245,140,170,.5)",img:IMG+"0d23b372-fb6c-4293-bf11-3c264967ce89___e6d8e405785e84d602f2f4f2deb5d1e8.png",crop:[0.24,0.2257,0.5199,0.571]},
{key:"palette",name:"The Bronze Pressed Powder Palette",url:URL+"the-bronze-pressed-powder-palette-co0-188-014-016/p?skuId=33384",tint:"rgba(220,170,130,.55)",img:IMG+"1aec58aa-8e7a-41f5-b501-ebed19ab0446___4b58feba98039865b23a204e98177cfc.png",crop:[0.0917,0.2759,0.8158,0.4514]},
{key:"spray",name:"Setting Spray",url:URL+"setting-spray-co0-188-018-100/p?skuId=33348",tint:"rgba(245,190,205,.55)",img:IMG+"638b5951-fa2b-4e52-b70e-6b0da3165443___0bf5e415059f3cbe54bb7ad52828743a.png",crop:[0.39,0.0925,0.2169,0.8134]}
];
function $(id){return document.getElementById(id)}
var shelf=$("cc-shelf"),dotsEl=$("cc-dots");
var N=DATA.length,active=0,hover=false,timer=null,cells=[],dots=[],target=-1,scrollRaf=null,touchT=null;
var reduce=false;try{reduce=window.matchMedia("(prefers-reduced-motion: reduce)").matches}catch(e){}
function go(u){try{window.top.location.href=u}catch(e){window.location.href=u}}
function esc(s){return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;")}
function mob(){return window.matchMedia("(max-width:768px)").matches}
function crop(cv,src,c){var im=new Image();im.onload=function(){var W=im.naturalWidth,H=im.naturalHeight,x=Math.round(c[0]*W),y=Math.round(c[1]*H),w=Math.round(c[2]*W),h=Math.round(c[3]*H);cv.width=w;cv.height=h;cv.getContext("2d").drawImage(im,x,y,w,h,0,0,w,h)};im.src=src}
/* Celdas: producto en el estante; la activa se despliega como card */
DATA.forEach(function(d,i){
var b=document.createElement("button");b.type="button";b.className="cc-cell cc-"+d.key;b.style.setProperty("--tint",d.tint);
b.setAttribute("aria-label",d.name+": ver producto");
b.innerHTML='<span class="cc-card" aria-hidden="true"><span class="cc-ring"></span><span class="cc-bar"></span></span>'+
'<canvas class="cc-img" aria-hidden="true"></canvas>'+
'<span class="cc-meta" aria-hidden="true"><span class="cc-label">'+esc(d.name)+'</span></span>'+
'<span class="cc-info" aria-hidden="true"><span class="cc-head"><span class="cc-name">'+esc(d.name)+'</span></span>'+
'<span class="cc-go">VER PRODUCTO <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span></span>';
b.addEventListener("mouseenter",function(){if(window.matchMedia("(hover:hover)").matches)set(i)});
b.addEventListener("focus",function(){set(i)});
b.addEventListener("click",function(){if(i===active||mob())go(d.url);else set(i)});
crop(b.querySelector("canvas"),d.img+SIZE,d.crop);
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
