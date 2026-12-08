const $=id=>document.getElementById(id), reduced=matchMedia('(prefers-reduced-motion: reduce)').matches
const film=$('film')
if(!reduced)film.play().catch(()=>{})
let resume=false
function watch(el,fn){new IntersectionObserver(items=>fn(items[0].isIntersecting)).observe(el)}
watch(film,seen=>{if(!seen&&!film.paused){resume=true;film.pause()}else if(seen&&resume){resume=false;film.play().catch(()=>{})}})
const groups={'Generation':[14,15,13,16,17,18,8],'Editing':[10,11,12],'Segmentation':[3,2,1,0],'Geometry':[5,4],'Motion':[6]}
const titles={0:'Semantic · Color by object class',1:'Instance · Separate individual objects',2:'Referring · Find the small giraffe',3:'Reasoning · What distinguishes a male lion?',4:'Depth · Nearer surfaces are brighter',5:'Normals · Color by surface orientation',6:'Optical flow · Predict motion from t to t + 1',10:'Turn the arrow to the left',11:'Remove the swan',12:'Remove the painting'}
const prompts={8:'A cozy living room with a corgi painting above the couch and flowers on the coffee table.',13:'A snowy mountain and trees reflected in a lake.',14:'A stained glass window depicting a calm Tyrannosaurus rex.',15:'An oil painting of a giant robot made of sushi, holding chopsticks.',16:'A close-up of a blue dragonfly on a daffodil.',17:'Graffiti of a rocket ship on a brick wall.',18:'A pop art portrait of a man in sunglasses and a business suit.'}
const fmt=n=>n.toLocaleString('en-US')
function img(key,alt=''){const a=new Image();a.src='media/'+key;a.alt=alt;return a}
function assets(id){return {strip:img(id+'.webp'),final:img(id+'.png')}}
function draw(el,id,frames,k){
 const {w,h}=data[id],final=k===59&&frames.final.naturalWidth
 const a=final?frames.final:frames.strip
 if(!a.naturalWidth)return
 const W=final?a.naturalWidth:w,H=final?a.naturalHeight:h
 if(el.width!==W||el.height!==H){el.width=W;el.height=H}
 el.getContext('2d').drawImage(a,final?0:k%10*w,final?0:Math.floor(k/10)*h,W,H,0,0,W,H)
}
let id,frames,pos=0,rate=1,running=false,visible=false,ready=false,version=0
function paint(){
 const k=Math.round(pos),steps=data[id].steps
 draw($('paint'),id,frames,k)
 $('seek').value=k;$('count').textContent=fmt(steps[k])+' / '+fmt(steps[59])+' strokes'
 $('play').textContent=running?'Pause':k===59?'Replay':'Play'
}
function mark(root,key){for(const b of $(root).children)b.setAttribute('aria-pressed',String(b.dataset.key==key))}
async function choose(n){
 const tag=++version;id=n;mark('choices',n);ready=false;pos=reduced?59:0;running=!reduced
 $('caseName').textContent=titles[n]||'Text to image'
 $('who').textContent=data[n].model+'  /  '+(n<6?'Interactive':'Base')
 $('flowNote').hidden=n!==6;const src=$('source');src.replaceChildren();src.classList.toggle('double',n===6)
 if(prompts[n]){const p=document.createElement('p');p.className='prompt';p.textContent='“'+prompts[n]+'”';src.append(p)}
 else{src.append(img(n+'-input.png',n===6?'First frame':'Input image'));if(n===6)src.append(img('6-next.png','Second frame'))}
 frames=assets(n);$('paint').width=480;$('count').textContent='Loading replay…'
 try{await Promise.all([frames.strip.decode(),frames.final.decode()]);if(tag!==version)return;ready=true;paint()}
 catch{if(tag===version){$('count').textContent='Select again to retry';running=false}}
}
function button(root,key,fn){let b=document.createElement('button');b.dataset.key=key;b.onclick=fn;$(root).append(b);return b}
function group(key){
 mark('groups',key);$('choices').replaceChildren();$('choices').scrollLeft=0
 for(const n of groups[key]){const b=button('choices',n,()=>choose(n));b.title=titles[n]||prompts[n];b.append(img(n+'-thumb.webp',b.title))}
 choose(groups[key][0])
}
for(const key of Object.keys(groups))button('groups',key,()=>group(key)).textContent=key
group('Generation');watch($('paint'),v=>visible=v)
$('play').onclick=()=>{if(pos>=58.5)pos=0;running=!running;paint()}
$('seek').oninput=e=>{pos=+e.target.value;running=false;paint()}
$('speed').onclick=()=>{rate=rate===1?2:rate===2?.5:1;$('speed').textContent=rate+'×'}
const snippet=program.split('\n').filter(s=>/^\s*(nx =|ny =|paint_pixel\(nx|canvas.stroke)/.test(s)).map(s=>s.trim())
const sample=snippet.slice(1).join('\n')+'\n\n# Inside paint_pixel\n'+snippet[0].replace(', c, width',',\n              c, width')
const signframes=assets(10);let procVisible=false,elapsed=reduced?9:0,procReady=false,procRun=!reduced
function sequence(){
 const k=Math.min(59,Math.max(0,Math.floor((elapsed-3)*14)))
 const stage=elapsed<.65?0:elapsed<3?1:2
 document.querySelectorAll('.process h4').forEach((el,i)=>el.classList.toggle('active',i===stage))
 $('excerpt').textContent=sample.slice(0,Math.max(0,Math.floor((elapsed-.65)*sample.length/2.35)))
 draw($('sign'),10,signframes,k)
 $('phase').textContent=k===59?'3,762 strokes':k===0?'Source canvas':data[10].steps[k]<=1881?'Restoring the background':'Drawing the rotated arrow'
 $('restart').textContent=procRun?'Pause sequence':elapsed>=8?'Replay sequence':'Resume sequence'
}
Promise.all([signframes.strip.decode(),signframes.final.decode()]).then(()=>{procReady=true;sequence()})
watch(document.querySelector('.code'),v=>procVisible=v)
watch($('sign'),v=>signVisible=v)
let signVisible=false
$('restart').onclick=()=>{if(elapsed>=8)elapsed=0;procRun=!procRun;sequence()}
let last=performance.now()
function tick(now){
 const dt=Math.min(.05,(now-last)/1000);last=now
 if(!$('modal').open&&!document.hidden){
 if(ready&&running&&visible){const old=Math.round(pos);pos=Math.min(59,pos+dt*10*rate);if(pos===59)running=false;if(old!==Math.round(pos)||!running)paint()}
 if(procReady&&procRun&&(procVisible||signVisible)){elapsed+=dt;if(elapsed>=8)procRun=false;sequence()}
 }
 requestAnimationFrame(tick)
}
requestAnimationFrame(tick)
function show(title,node){$('modalTitle').textContent=title;$('content').replaceChildren(node);$('modal').showModal();$('content').scrollTo(0,0)}
$('large').onclick=()=>show(data[id].model+' · Final output',img(id+'.png',titles[id]||prompts[id]))
$('fullcode').onclick=()=>{const p=document.createElement('pre');p.textContent=program;show('GPT-6 Astra · Road sign',p)}
$('close').onclick=()=>$('modal').close()
$('modal').onclick=e=>{if(e.target===$('modal'))$('modal').close()}

