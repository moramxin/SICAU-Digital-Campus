"""Create a portable, offline pairwise gallery from the two sets of matching stills."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os, shutil, subprocess, json, struct

ROOT=Path(__file__).resolve().parents[2]
OLD = Path(os.getenv("SICAU_V06_STILLS") or Path(__file__).resolve().parents[4] / "SICAU_Life" / "Stills").expanduser()
LIFE=Path(__file__).resolve().parents[3]
FRAME_NAMES=[(79,'校园全景'),(166,'东大门'),(309,'第一教学楼'),(380,'第二教学楼'),
             (443,'四教连廊'),(566,'图书馆'),(681,'西康楼'),(751,'田径场'),(817,'林荫大道')]
FF = os.getenv("SICAU_FFMPEG") or shutil.which("ffmpeg")
if not FF:
    raise FileNotFoundError("Install FFmpeg on PATH or set SICAU_FFMPEG to its executable.")
def dims(f):
    with f.open('rb') as src:
        h=src.read(24)
    if h[:8]!=b'\x89PNG\r\n\x1a\n':
        raise ValueError('PNG header: '+str(f))
    w,h=struct.unpack_from('>II',h,16)
    if 9*w!=16*h:
        raise ValueError('Expected 16:9: '+str(f))
    return w,h

def convert(job):
    f,d,width=job
    if d.is_file() and d.stat().st_size>500 and d.stat().st_mtime_ns>f.stat().st_mtime_ns:
        return
    tmp=d.with_suffix('.part.jpg')
    subprocess.run([FF,'-y','-hide_banner','-loglevel','error','-nostdin','-xerror','-threads','2','-i',str(f),
        '-vf',f'scale={width}:{width*9//16}:flags=lanczos:out_range=full,format=yuvj444p',
        '-frames:v','1','-threads','2','-c:v','mjpeg','-q:v','2' if width>=1280 else '4','-f','image2',str(tmp)],check=True)
    data=tmp.read_bytes()
    i=data.index(b'\xff\xc0')
    if not (data.endswith(b'\xff\xd9') and struct.unpack_from('>HH',data,i+5)==(width*9//16,width)):
        raise ValueError('JPEG: '+str(tmp))
    tmp.replace(d)

def gallery(source=LIFE/'Stills',output=LIFE/'Compare'):
    pairs=[];jobs=[]
    for frame,label in FRAME_NAMES:
        key=f'{frame:04d}'
        file=f'EEVEE_{key}.png'
        a,b=OLD/file,source/file
        width=min(3200,dims(a)[0],dims(b)[0])//16*16
        pairs.append([key,label,width])
        for m,f,size in [('a',a,width),('b',b,width),('t',b,320)]:
            jobs.append((f,output/'frames'/f'{m}{key}.jpg',size))
    (output/'frames').mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(convert,jobs))
    html=PAGE.replace('@@SHOTS@@',json.dumps(pairs,ensure_ascii=False))
    if shutil.which('node'):
        subprocess.run(['node','--check','-'],input=html.split('<script>')[1].split('</script>')[0].encode(),check=True)
    tmp=output/'index.part.html'
    tmp.write_text(html,encoding='utf-8')
    tmp.replace(output/'index.html')
    print(output/'index.html',len(pairs),'matched pairs',round(sum(d.stat().st_size for _,d,_ in jobs)/1e6,1),'MB',flush=True)

PAGE=r'''<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="color-scheme" content="dark"><title>温江雾晨 · 四川农业大学成都校区 | 同帧对照</title>
<style>
*{box-sizing:border-box}
:root{--cream:#f3f0e5;--gold:#eed293;--sub:#a0b0aa;--line:#35403e}
body{margin:0;color:var(--cream);background:#101715;font:14px/1.45 "Microsoft YaHei UI","PingFang SC",sans-serif}
main{margin:auto;width:min(95vw,2260px,max(830px,calc((100svh - 239px) * 1.77778)));padding:15px 0}
header,footer,.bar,.title,.tools,.brand,button,.smnav,.switch,.fsnav{display:flex;align-items:center}
header,footer{justify-content:space-between}header{margin-bottom:14px}
h1{margin:0;font:600 26px/1.2 "STSong","SimSun",serif;letter-spacing:.11em}
.brand>svg{height:45px;width:43px;color:var(--gold);margin-right:10px}
.brand span{display:block;font-size:11px;color:var(--sub);letter-spacing:.12em;margin-top:3px}
.title{gap:10px;margin-right:8px}
#location{font-size:16px;font-weight:600;letter-spacing:.05em}
#tag,#fstag,.num,.status{color:var(--gold);font:12px/1.4 Consolas,monospace;letter-spacing:.05em}
#tag{min-width:42px}.bar,.tools{gap:8px}
button{font:inherit;color:inherit;padding:0;background:none;border:0;cursor:pointer;justify-content:center;touch-action:manipulation}
button:focus-visible,#canvas:focus-visible{outline:2px solid var(--gold);outline-offset:3px}
button svg{width:18px;height:18px;fill:none;stroke-linecap:round;stroke-linejoin:round;stroke:currentColor;stroke-width:1.65}
.tools button,.fsnav button{font-size:12px;height:34px;min-width:34px;padding:0 8px;gap:6px;border:1px solid var(--line);border-radius:6px}
.tools button:hover,.fsnav button:hover{background:#314038}
.switch,.smnav{border:1px solid var(--line);border-radius:6px;padding:2px;gap:1px}
.switch button,.smnav button{border:none;height:28px;border-radius:4px}
.switch button{min-width:52px;color:#c8d2cb}.smnav button{min-width:28px;padding:0 6px}
.switch button[aria-pressed=true]{color:#132420;background:var(--gold)}
#view{display:grid;position:relative;place-items:center;background:#080f0d}
#canvas{position:relative;aspect-ratio:16/9;overflow:hidden;width:100%;touch-action:none;user-select:none;cursor:ew-resize;isolation:isolate;--p:50%}
#canvas img,#left,#right{width:100%;height:100%;position:absolute;inset:0;pointer-events:none}
#canvas img{display:block;transform-origin:0 0;transform:translate(var(--x,0%),var(--y,0%)) scale(var(--z,1))}
#left{clip-path:inset(0 calc(100% - var(--p)) 0 0)}
#rule,#grip,.label{position:absolute;pointer-events:none}
#rule{left:var(--p);top:0;bottom:0;width:2px;transform:translateX(-50%);background:#fffdf4;box-shadow:0 0 6px #0a100e77}
#grip{display:grid;place-items:center;width:39px;height:39px;top:50%;left:clamp(20px,var(--p),calc(100% - 20px));transform:translate(-50%,-50%);background:var(--cream);color:#16352c;border-radius:100%;box-shadow:0 1px 10px #0a17145c}
#canvas:active #grip{background:var(--gold)}#grip svg{width:28px;height:28px}
.label{padding:5px 10px;font-size:12px;letter-spacing:.09em;top:14px;border-radius:4px;backdrop-filter:blur(6px)}
#la{left:14px;background:#101715c4;color:#fff}
#lb{right:14px;background:#f3e3bdea;color:#162a23}
#canvas[data-one] #grip,#canvas[data-one] #rule{display:none}
#canvas[data-zoom]{cursor:grab}#canvas[data-zoom]:active{cursor:grabbing}
#canvas[data-zoom] #grip{cursor:ew-resize;pointer-events:auto}
.fsnav{display:none}
#view:is(:fullscreen,.expanded){position:fixed;inset:0;z-index:10;width:100vw;height:100dvh}
#view:is(:fullscreen,.expanded) #canvas{width:min(100vw,177.7778dvh)}
#view:is(:fullscreen,.expanded) .fsnav{position:absolute;display:flex;gap:8px;bottom:12px;padding:4px 6px;background:#09120ee6;border:1px solid #ffffff24;border-radius:9px}
#fstag{padding:0 9px}
#rail{display:grid;grid-template-columns:repeat(9,minmax(0,1fr));gap:clamp(7px,1vw,16px);padding:18px 1px 14px}
#rail button{color:var(--sub);display:grid;grid-template-columns:1fr;gap:6px;font-size:12px;letter-spacing:.035em;position:relative}
#rail img{width:100%;height:clamp(42px,6.5svh,84px);object-fit:cover;border-radius:3px;opacity:.72;transition:opacity .15s}
.num{position:absolute;font-size:10px;left:4px;top:4px;min-width:18px;line-height:17px;color:#fff;background:#07110ecc;border-radius:2px}
#rail button[aria-pressed=true] .num{color:#101912;background:var(--gold)}
#rail button[aria-pressed=true]{color:var(--gold);font-weight:700}
#rail button[aria-pressed=true] img{outline:2px solid var(--gold);outline-offset:2px}
#rail button:hover img,#rail button[aria-pressed=true] img{opacity:1}
footer{border-top:1px solid var(--line);padding-top:9px;font-size:11px;color:var(--sub);flex-wrap:wrap;gap:4px 13px}
footer a{color:inherit;text-decoration:underline;text-underline-offset:2px}.status{font-size:11px}
@media(max-width:920px){main{width:95vw}.brand>svg{width:34px;margin-right:6px}.tools,.bar,.title{gap:5px}.tools button{padding:0 6px;min-width:28px}.switch button{min-width:44px}.title{margin-right:1px}h1{font-size:22px}}
@media(max-width:780px){header{flex-wrap:wrap;gap:10px}.bar{width:100%;justify-content:space-between}.brand span{font-size:10px}#rail{grid-template-columns:repeat(3,1fr);row-gap:12px;column-gap:11px}#rail img{height:clamp(57px,15vw,100px)}#rail button{gap:4px}#grip{width:32px;height:32px}.label{top:8px;padding:3px 6px;font-size:11px}#la{left:8px}#lb{right:8px}}
@media(max-width:510px){.smnav,#tag,.toolname{display:none}#location{font-size:13px}.switch button{padding:0 4px;min-width:36px}.tools button{padding:0 4px}.tools{gap:4px}}
</style></head><body><main>
<header>
<div class="brand">
<svg viewBox="0 0 45 51" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M5 42Q12 29 21 21Q26 16 33 8M10 36Q11 25 4 18Q1 30 10 36ZM16 28Q10 21 14 11Q22 19 16 28ZM23 20Q20 11 25 4Q30 14 23 20ZM11 36Q22 39 29 33Q19 28 11 36ZM18 28Q29 31 36 23Q26 19 18 28ZM25 20Q35 22 41 14Q30 12 25 20ZM30 12Q32 5 40 2Q39 10 30 12ZM3 47H41"/></svg>
<div><h1>温江雾晨</h1><span>四川农业大学成都校区　/　同帧对照</span></div>
</div>
<div class="bar">
<div class="title"><span id="location" aria-live="polite"></span><span id="tag"></span></div>
<div class="tools">
<div class="smnav"><button id="prev" title="上一帧图（←）" aria-label="上一张"><svg viewBox="0 0 20 20"><path d="M12 4l-6 6 6 6"/></svg></button><button id="next" title="下一帧图（→）" aria-label="下一张"><svg viewBox="0 0 20 20"><path d="M8 4l6 6-6 6"/></svg></button></div>
<div class="switch" aria-label="显示方式"><button id="a">V06</button><button id="both">对照</button><button id="b">新版</button></div>
<button id="zoom" title="放大细节（Z）" aria-label="放大细节"><svg viewBox="0 0 20 20"><circle cx="8.2" cy="8.2" r="6"/><path d="M13 13l5 5M5 8h6M8 5v6"/></svg><span id="factor">1×</span></button>
<button id="expand" title="全屏查看（F）" aria-label="全屏"><svg viewBox="0 0 20 20"><path d="M7 3H3v4m10-4h4v4M7 17H3v-4m10 4h4v-4"/></svg></button>
</div></div></header>
<div id="view">
<div id="canvas" tabindex="0" role="slider" aria-label="V06图像占比" aria-valuenow="50" aria-valuemin="0" aria-valuemax="100">
<div id="right"></div><div id="left"></div>
<div id="rule"></div><div id="grip"><svg viewBox="0 0 28 28" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M10 9l-5 5 5 5m8-10 5 5-5 5"/></svg></div>
<div class="label" id="la">V06</div><div class="label" id="lb">V07 雾晨</div>
</div>
<div class="fsnav"><button id="back" aria-label="上一张">←</button><span id="fstag"></span><button id="forward" aria-label="下一张">→</button><button id="middle">对照</button><button id="fz">1×</button><button id="close">退出</button></div>
</div>
<nav id="rail" aria-label="九个取景位置"></nav>
<footer><div id="hint">拖动分隔线对照　·　双击放大　·　← → 切换场景　·　F 全屏</div><span class="status" id="status"></span><div>© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap contributors</a> · ODbL 1.0</div></footer>
</main>
<script>
'use strict';
const shots=@@SHOTS@@, $=id=>document.getElementById(id), canvas=$('canvas'), view=$('view');
const clamp=(v,lo,hi)=>Math.min(hi,Math.max(lo,v)),url=(side,i)=>'frames/'+side+shots[i][0]+'.jpg';
let idx=shots.findIndex(s=>s[0]==='0817'), moving=null,pct=50,scale=1,tx=0,ty=0,token=0;
function split(p){
  pct=clamp(p,0,100); canvas.style.setProperty('--p',pct+'%');
  canvas.setAttribute('aria-valuenow',Math.round(pct));canvas.toggleAttribute('data-one',pct===100||pct===0);
  $('la').hidden=pct<15;$('lb').hidden=pct>79;
  for(const b of ['a','both','b'])$(b).setAttribute('aria-pressed',String((pct===0?'b':pct===100?'a':'both')===b));
}
function transform(x,y,z){
  scale=z;tx=clamp(x,1-z,0);ty=clamp(y,1-z,0);
  canvas.style.setProperty('--x',tx*100+'%');canvas.style.setProperty('--y',ty*100+'%');canvas.style.setProperty('--z',z);
  canvas.toggleAttribute('data-zoom',z>1);$('factor').textContent=$('fz').textContent=z+'×';
  $('hint').textContent=z>1?'拖动画面平移　·　拖动圆环对照　·　按 0 复位':'拖动分隔线对照　·　双击放大　·　← → 切换场景　·　F 全屏';
}
function zoom(x=.5,y=.5,z=scale===1?2:scale===2?3:1){transform(x-(x-tx)*z/scale,y-(y-ty)*z/scale,z)}
$('a').onclick=()=>split(100);$('b').onclick=()=>split(0);$('both').onclick=$('middle').onclick=()=>split(50);
$('zoom').onclick=$('fz').onclick=()=>zoom();
const cache=new Map();
function pair(i){
  if(!cache.has(i)){
    const images=['a','b'].map((m,n)=>{
        const pic=new Image();pic.decoding='async';pic.draggable=false;pic.alt=shots[i][1]+(n?'V07 雾晨':'V06');pic.src=url(m,i);return pic;
    });
    cache.set(i,Promise.all(images.map(pic=>pic.decode())).then(()=>images));
  }
  return cache.get(i);
}
const wrap=i=>(i+shots.length)%shots.length;
async function choose(i){
  idx=wrap(i);const request=++token, pos=idx, [frame,name,w]=shots[pos];
  $('status').textContent='正在加载…';
  try{
    const [a,b]=await pair(pos); if(request!==token)return;
    $('left').replaceChildren(a);$('right').replaceChildren(b);transform(0,0,1);
    $('location').textContent=name;$('tag').textContent='F'+frame;
    $('fstag').textContent=name+' · F'+frame;$('status').textContent=w+' × '+(w*9/16);
    [...$('rail').children].forEach((el,n)=>el.setAttribute('aria-pressed',String(pos===n)));
    const nearby=[wrap(pos-1),pos,wrap(pos+1)];
    for(const k of cache.keys())if(!nearby.includes(k))cache.delete(k);
    for(const j of nearby)pair(j).catch(()=>cache.delete(j));
  }catch(err){if(request===token){cache.delete(pos);$('status').textContent='请检查 frames 文件夹是否完整';}}
}
shots.forEach(([frame,name],i)=>{
  const btn=document.createElement('button'),thumb=new Image(),label=document.createElement('span'),num=document.createElement('span');
  thumb.src=url('t',i);thumb.alt='';thumb.draggable=false;label.textContent=name;num.className='num';num.textContent=i+1;
  btn.title=name+' · F'+frame+'（'+(i+1)+'）';btn.append(thumb,label,num);btn.onclick=()=>choose(i);$('rail').append(btn);
});
$('prev').onclick=$('back').onclick=()=>choose(idx-1);$('next').onclick=$('forward').onclick=()=>choose(idx+1);
function coords(e){const r=canvas.getBoundingClientRect();return [(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height]}
canvas.onpointerdown=e=>{
  if(moving||e.button!==0)return;
  const [x,y]=coords(e);const pan=scale>1&&!$('grip').contains(e.target)&&Math.abs(x-pct/100)*canvas.offsetWidth>16;
  canvas.focus({preventScroll:true});canvas.setPointerCapture(e.pointerId);moving={x,y,id:e.pointerId,pan,tx,ty,start:pct};
};
canvas.onpointermove=e=>{
  const m=moving;if(!m||m.id!==e.pointerId)return;
  const [x,y]=coords(e);
  if(m.pan)transform(m.tx+x-m.x,m.ty+y-m.y,scale);
  else if(Math.abs(x-m.x)>.001||m.moved){split(x*100);m.moved=true}
};
canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>{if(moving&&moving.id===e.pointerId)moving=null};
canvas.ondblclick=e=>zoom(...coords(e),scale>1?1:2);
async function full(){
  if(document.fullscreenElement)await document.exitFullscreen();
  else if(view.classList.contains('expanded'))view.classList.remove('expanded');
  else try{await view.requestFullscreen()}catch(e){view.classList.add('expanded')}
}
$('expand').onclick=$('close').onclick=full;
document.addEventListener('keydown',e=>{
  if(e.ctrlKey||e.metaKey||e.altKey)return;const k=e.key.toLowerCase();
  if(k==='arrowleft'||k==='arrowright')choose(idx+(k==='arrowleft'?-1:1));
  else if(k==='arrowup'||k==='arrowdown')split(pct+(k==='arrowup'?5:-5));
  else if(k==='home')split(100);else if(k==='end')split(0);
  else if(k==='0'){transform(0,0,1);split(50)}
  else if(k==='z'&&!e.repeat)zoom();
  else if(k==='f'&&!e.repeat)full();
  else if(k==='escape'&&view.classList.contains('expanded'))full();
  else if(/^[1-9]$/.test(k))choose(Number(k)-1);else return;e.preventDefault();
});
split(50);choose(idx);
</script></body></html>'''
if __name__=='__main__':
    gallery()
