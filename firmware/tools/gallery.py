"""Combine check-display RGB fixtures into a standalone, offline review page."""
import base64, io, json, sys
from pathlib import Path
from PIL import Image

root = Path(sys.argv[1])/'display'
pages = 'Keyer idle|Menu|Memories|Banks|Preview|K3NG|Prosigns|History|Send tools|Beacon|Contest|Settings|Keyer settings|Themes|Profiles|Station|Player|My Fist|Analysis|Tune|TX permission|Reset serial|About|Connections|Density|Erase|Timing|Bands and DX|Sidetone|Reminder|Speed presets|Keyer sending|Dah to dit|Message keyboard|Template keyboard|Wide transcript|Wide preview|Wide history|Everyday|Field|Contest bank|Paddle reverse|Beacon interval|Serial|Farnsworth|Weight|High speed CW|Clock|Numeric keyboard'.split('|')
renders={}
for n,name in enumerate(pages):
    if n in (38,39,40):continue # action tests with empty label fixtures
    renders[name]=[]
    for theme in range(3):
        raw=(root/f'{theme}-{n}.rgb').read_bytes()
        png=io.BytesIO()
        Image.frombytes('RGB',(320,240),raw,'raw','BGR;16').save(png,format='PNG')
        renders[name].append(base64.b64encode(png.getvalue()).decode())
html='''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>VU22PR · Alpha 2 display review</title>
<style>
*{box-sizing:border-box}body{background:#101419;color:#f1f6fb;margin:auto;padding:4vw;max-width:1700px;font:15px system-ui,sans-serif}
header,nav{display:flex;gap:10px;align-items:center;flex-wrap:wrap}header{justify-content:space-between;padding-bottom:24px;border-bottom:1px solid #34414a}
strong{letter-spacing:.18em;color:#53dde6}small,p{color:#a7b9c9}h1{font-size:clamp(22px,3vw,38px);margin:26px 0 14px}figure{margin:0;min-width:0}
main{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px;margin-bottom:24px}
img{width:100%;height:auto;display:block;aspect-ratio:4/3;outline:1px solid #394953}figcaption{font-weight:600;padding:16px 0}
select,button{padding:10px 14px;background:#202d38;color:#f1f6fb;border:1px solid #415363;border-radius:6px;cursor:pointer;font:inherit}
button:hover,select:hover{border-color:#53dde6}main.native{grid-template-columns:repeat(auto-fit,320px)}main.native img{width:320px}
main.single{grid-template-columns:minmax(0,760px)}main.single figure{display:none}main.single figure.show{display:block}
@media(max-width:1050px){main{grid-template-columns:1fr}main img{max-width:640px}}
</style>
<header><strong>VU22PR &nbsp; / &nbsp; ALPHA 2</strong><small>DISPLAY REVIEW &nbsp; · &nbsp; ESP32 CYD &nbsp; / &nbsp; 320 × 240</small></header>
<h1 id="heading"></h1><nav><button id="prev" aria-label="Previous screen">←</button><select id="pick" aria-label="Screen"></select><button id="next" aria-label="Next screen">→</button>
<select id="size" aria-label="View"><option>Compare themes</option><option>Actual pixels</option><option>Enlarge Precision</option><option>Enlarge Minimal</option><option>Enlarge Field</option></select><small id="position"></small></nav>
<main id="grid"></main>
<p>Desktop LVGL renders with example data. Use the arrow keys to browse. Controls inside the display images are inactive.</p>
<small>Based on the CW Encoder by Mauri IW1RMM and VK2IDL · GPLv3</small>
<script>
const renders=PAYLOAD;
const names=Object.keys(renders);
const el=id=>document.getElementById(id);
const pick=el('pick'),size=el('size'),grid=el('grid');
for(const name of names)pick.add(new Option(name));
for(const label of ['Precision Instrument','Modern Minimal','Field Professional']){
 const f=document.createElement('figure');
 f.innerHTML='<figcaption>'+label+'</figcaption><img alt="'+label+'">';
 grid.appendChild(f);
}
function draw(){
 const name=pick.value;
 el('heading').textContent=name;
 el('position').textContent=(pick.selectedIndex+1)+' / '+names.length;
 grid.className=['','native'][size.selectedIndex]??'single';
 Array.from(grid.children).forEach((f,i)=>{
 f.className=i===size.selectedIndex-2?'show':'';
 f.querySelector('img').src='data:image/png;base64,'+renders[name][i];
 });
}
function move(d){pick.selectedIndex=(pick.selectedIndex+d+names.length)%names.length;draw()}
pick.onchange=size.onchange=draw;
el('prev').onclick=()=>move(-1);el('next').onclick=()=>move(1);
document.onkeydown=e=>{if(e.target.tagName!=='SELECT'&&['ArrowLeft','ArrowRight'].includes(e.key))move(e.key==='ArrowLeft'?-1:1)};
draw();
</script></html>'''
Path(sys.argv[2]).write_text(html.replace('PAYLOAD',json.dumps(renders)))
