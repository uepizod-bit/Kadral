import os, asyncio, tempfile, csv, io
from pathlib import Path
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters
TOKEN=os.environ['BOT_TOKEN']
OWNER=int(os.environ['OWNER_ID'])
lock=asyncio.Lock()
def allowed(u): return u.effective_user and u.effective_user.id==OWNER and u.effective_chat.type=='private'
async def start(u,c):
 if allowed(u): await u.message.reply_text('KADR AI\nVideo yuboring: 9:16 montaj. CSV yuboring: statistika.\n/title Matn — video sarlavhasi.')
async def title(u,c):
 if allowed(u):
  c.user_data['title']=' '.join(c.args)[:150]; await u.message.reply_text('Sarlavha saqlandi.')
async def process(u,c):
 if not allowed(u): return
 m=u.message; f=m.video or m.document
 if not f: return
 if f.file_size and f.file_size>20_000_000: await m.reply_text('Hozircha 20 MB gacha fayl yuboring.'); return
 if lock.locked(): await m.reply_text('Avvalgi vazifa tugashini kuting.'); return
 async with lock:
  try:
   remote=await f.get_file()
   with tempfile.TemporaryDirectory() as d:
    p=Path(d); src=p/'input'; await remote.download_to_drive(src)
    if m.document and (m.document.file_name or '').lower().endswith('.csv'):
     rows=list(csv.DictReader(io.StringIO(src.read_text(encoding='utf-8-sig'))))
     def num(r,k):
      try: return float(r.get(k,0) or 0)
      except ValueError: return 0
     views=sum(num(r,'views') for r in rows); likes=sum(num(r,'likes') for r in rows)
     await m.reply_text(f'Postlar: {len(rows)}\nKo‘rishlar: {views:g}\nLayklar: {likes:g}\nLayk/ko‘rish: {100*likes/views if views else 0:.2f}%'); return
    if not m.video and not (m.document.mime_type or '').startswith('video/'): await m.reply_text('Video yoki CSV yuboring.'); return
    await m.reply_text('Montaj boshlandi…')
    vf='scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1'
    if c.user_data.get('title'):
     (p/'title.txt').write_text(c.user_data['title'],encoding='utf-8'); vf+=',drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:textfile=title.txt:expansion=none:fontsize=48:fontcolor=white:box=1:boxcolor=black@0.6:x=(w-tw)/2:y=h*0.78'
    proc=await asyncio.create_subprocess_exec('ffmpeg','-nostdin','-y','-i','input','-t','60','-vf',vf,'-af','loudnorm=I=-16:TP=-1.5:LRA=11','-c:v','libx264','-preset','veryfast','-b:v','4M','-maxrate','5M','-bufsize','10M','-c:a','aac','-b:a','128k','-movflags','+faststart','output.mp4',cwd=d,stdout=asyncio.subprocess.DEVNULL,stderr=asyncio.subprocess.DEVNULL)
    try: await asyncio.wait_for(proc.wait(),300)
    except asyncio.TimeoutError: proc.kill(); await proc.wait(); raise RuntimeError('timeout')
    out=p/'output.mp4'
    if proc.returncode or not out.exists(): raise RuntimeError('render')
    if out.stat().st_size>49_000_000: await m.reply_text('Natija Telegram limitidan katta. Qisqaroq video yuboring.'); return
    with out.open('rb') as video: await m.reply_video(video,supports_streaming=True,write_timeout=180)
  except Exception: await m.reply_text('Faylni qayta ishlashda xatolik. Boshqa video yoki CSV bilan sinang.')

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from telegram import MenuButtonWebApp, WebAppInfo
PAGE = "<!doctype html><html lang=\"uz\"><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>KADR AI Studio</title><style>body{margin:0;background:#090e20;color:white;font:16px system-ui}main{padding:18px;max-width:650px;margin:auto}header{padding:10px 0 24px}h1{font-size:32px;margin:0}small{color:#b7bfd2}.tile{position:relative;overflow:hidden;border-radius:27px;padding:22px;min-height:155px;margin:18px 0;color:#101510;isolation:isolate}.tile:after{content:'✦';position:absolute;right:-35px;top:0;font-size:250px;line-height:1;color:#ffffff66;z-index:-1}.tile:before{content:'';position:absolute;top:0;left:0;right:0;height:9px;background:#fff;border-radius:0 0 50% 50%;box-shadow:0 3px 8px #b9e4ff}.lime{background:linear-gradient(125deg,#c2ff25,#72c800)}.gold{background:linear-gradient(125deg,#ffcc66,#e78a00)}.purple{background:linear-gradient(125deg,#ac38ec,#e94498);color:white}.blue{background:linear-gradient(125deg,#3679c8,#71c7ff)}.tile h2{font-size:32px;margin:30px 0 5px}.brand{font-weight:900;letter-spacing:2px}.tile button,button{border:0;border-radius:24px;padding:12px 18px;font-weight:700;background:#fff;color:#111}section{background:#1c2437;padding:18px;border-radius:22px;margin:16px 0}video{width:100%;max-height:55vh}input,select{font:inherit;max-width:100%;margin:8px 0}.pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}.pair .tile{margin:0;min-height:110px;padding:16px}.pair h2{font-size:23px}.snowoff .tile:before{display:none}</style><main><div class=\"tag\">● KADR PRO / STUDIO</div><h1>KADR AI</h1><small>Cinematic Studio · FFmpeg</small><style>body{background:#080a0e}main{max-width:540px}.tools{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.tools .tile{margin:0;min-height:65px;padding:12px 5px;border-radius:14px;background:#151922;color:#eaf1ff;border:1px solid #303744;text-align:center;font-size:13px}.tile:before,.tile:after{display:none}.tile small{display:block;font-size:10px;margin-top:8px}.core{text-align:center}.core canvas{width:100%;height:300px}.core h2{font-size:21px}.nav{display:flex;justify-content:space-around;padding:15px}.nav a{color:#80e8d5}section{background:#151922}button{background:#80e8d5}</style><div class=\"core\"><canvas id=\"optical\"></canvas><h2>OPTICAL NEURAL CORE</h2><small>CINEMATIC INTELLIGENCE SYSTEM</small></div><script>(()=>{const c=document.getElementById('optical'),x=c.getContext('2d');let t=0,col='#80e8d5';function frame(){let w=c.clientWidth,h=c.clientHeight,d=Math.min(devicePixelRatio,2);if(c.width!==Math.round(w*d)||c.height!==Math.round(h*d)){c.width=Math.round(w*d);c.height=Math.round(h*d)}x.setTransform(d,0,0,d,0,0);x.clearRect(0,0,w,h);let r=Math.min(w,h)*.29;t+=.014;x.save();x.translate(w/2,h/2);for(let j=0;j<8;j++){x.beginPath();x.arc(0,0,r*(1.5-j*.09),0,Math.PI*2);x.strokeStyle=j%2?col+'55':'#29343e';x.lineWidth=j%2?1:5;x.stroke()}for(let i=0;i<48;i++){x.save();x.rotate(i*Math.PI/24+t*.2);x.strokeStyle=col+'99';x.strokeRect(-2,-r*1.65,4,8);x.restore()}for(let i=0;i<9;i++){x.save();x.rotate(i*Math.PI*2/9+t*.25);x.fillStyle='#303946';x.strokeStyle='#62717d';x.beginPath();x.moveTo(r*.9,0);x.quadraticCurveTo(r*.55,r*.7,-r*.3,r*.24);x.lineTo(r*.3,-r*.17);x.quadraticCurveTo(r*.85,-r*.35,r*.9,0);x.fill();x.stroke();x.restore()}let g=x.createRadialGradient(-r*.1,-r*.1,0,0,0,r*.34);g.addColorStop(0,col);g.addColorStop(1,'#071019');x.fillStyle=g;x.beginPath();x.arc(0,0,r*.34,0,Math.PI*2);x.fill();x.strokeStyle=col;x.lineWidth=2;for(let j=0;j<3;j++){x.beginPath();x.arc(0,0,r*(.43+j*.1),t+j,t+j+1.4);x.stroke()}x.restore();requestAnimationFrame(frame)}frame();document.addEventListener('DOMContentLoaded',()=>{document.querySelectorAll('.tools .tile').forEach((el,i)=>{el.style.cursor='pointer';el.onclick=()=>{col=['#80e8d5','#ff8353','#ffd65a','#b48aff','#42bfff','#8f91ff','#ff4a8d','#48f5c0','#c5ff70'][i];document.querySelectorAll('.tools .tile').forEach(z=>z.style.borderColor='#303744');el.style.borderColor=col}})})})();</script><style>.tools button{display:flex;flex-direction:column;gap:8px;align-items:center;justify-content:center;min-height:84px}.tools button b{color:var(--accent);font-size:23px}.tools button span{font-size:12px}.tools button small{margin:0}label{display:block;margin:12px 0}input:not([type=file]),select{box-sizing:border-box;width:100%;background:#090d15;color:white;border:1px solid #343d4b;border-radius:10px;padding:10px}button{cursor:pointer}button:disabled{opacity:.5}#preview:not([src]){display:none}#status{white-space:pre-wrap}#result{color:#80e8d5}summary{cursor:pointer}#workspace{margin-top:14px}#render{width:100%;margin-top:10px}.tools .tile{box-sizing:border-box;width:100%}</style><h2 id=\"tools\">Studio vositalari</h2><div class=\"tools\">\n<button class=\"tile\" data-panel=\"director\" style=\"--accent:#80e8d5\"><b>✦</b><span>Director</span><small>Montaj presetlari</small></button>\n<button class=\"tile\" data-panel=\"trim\" style=\"--accent:#ff8353\"><b>✂</b><span>Smart Cut</span><small>Qo‘lda kesish</small></button>\n<button class=\"tile\" data-panel=\"caption\" style=\"--accent:#ffd65a\"><b>CC</b><span>Subtitr</span><small>Qo‘lda matn</small></button>\n<button class=\"tile\" data-panel=\"color\" style=\"--accent:#b48aff\"><b>◈</b><span>Color Lab</span><small>Rang filtrlari</small></button>\n<button class=\"tile\" data-panel=\"audio\" style=\"--accent:#42bfff\"><b>≋</b><span>Audio Lab</span><small>Ovoz filtrlari</small></button>\n<button class=\"tile\" data-panel=\"dub\" style=\"--accent:#8f91ff\"><b>◎</b><span>AI Dubbing</span><small>Ulanmagan</small></button>\n<button class=\"tile\" data-panel=\"vfx\" style=\"--accent:#ff4a8d\"><b>✧</b><span>VFX</span><small>Video filtrlari</small></button>\n<button class=\"tile\" data-panel=\"stats\" style=\"--accent:#48f5c0\"><b>▥</b><span>Analytics</span><small>CSV tahlili</small></button>\n<button class=\"tile\" data-panel=\"export\" style=\"--accent:#c5ff70\"><b>↑</b><span>Export</span><small>MP4</small></button></div>\n<p id=\"notice\" role=\"status\"></p><section id=\"directorPresets\" hidden><h2>Director presets</h2><small>Qoidaga asoslangan tayyor sozlamalar, AI tahlili emas.</small><p><button type=\"button\" data-preset=\"reels\">Reels</button> <button type=\"button\" data-preset=\"film\">Mini serial</button> <button type=\"button\" data-preset=\"interview\">Intervyu</button></p></section><details id=\"workspace\"><summary>Montaj loyihasi</summary><section id=\"project\"><h2>Yangi loyiha</h2><label for=\"file\">Video tanlang (20 MB gacha)</label><input id=\"file\" type=\"file\" accept=\"video/*\"><p id=\"info\"></p><video id=\"preview\" controls playsinline preload=\"metadata\"></video></section><section id=\"edit\"><h2>Montaj sozlamalari</h2><label id=\"trim\">Boshlanish (soniya)<input id=\"start\" type=\"number\" min=\"0\" step=\"0.1\" value=\"0\"></label><label>Tugash (soniya, maksimum 60 soniyalik bo‘lak)<input id=\"end\" type=\"number\" min=\"0\" step=\"0.1\"></label><label id=\"caption\">Sarlavha / doimiy matn<input id=\"title\" maxlength=\"150\"></label><label>Matn animatsiyasi<select id=\"textmotion\"><option value=\"static\">Static</option><option value=\"fade\">Fade in</option><option value=\"slide\">Slide up</option><option value=\"pop\">Pop in</option></select></label><label>Matn joylashuvi<select id=\"textpos\"><option value=\"bottom\">Past</option><option value=\"center\">Markaz</option><option value=\"top\">Tepa</option></select></label><label id=\"color\">Rang<select id=\"grade\"><option value=\"none\">Original</option><option value=\"cinema\">Cinema</option><option value=\"warm\">Warm</option><option value=\"mono\">Black & White</option><option value=\"teal\">Teal & Orange</option><option value=\"soft\">Soft Film</option><option value=\"noir\">Dark Drama</option><option value=\"amber\">Golden Hour</option><option value=\"vivid\">Vivid Reels</option></select></label><label id=\"audio\">Audio<select id=\"sound\"><option value=\"normal\">Ovoz balansi</option><option value=\"clean\">Yengil shovqin kamaytirish</option><option value=\"voice\">Voice presence</option><option value=\"podcast\">Podcast compressor</option><option value=\"mute\">Ovozni o‘chirish</option></select></label><label id=\"vfx\">Effekt<select id=\"effect\"><option value=\"none\">Yo‘q</option><option value=\"fade\">Fade in / out</option><option value=\"grain\">Film grain</option><option value=\"vignette\">Vignette</option><option value=\"rgb\">RGB Split</option><option value=\"trail\">Motion Trail</option><option value=\"sharp\">Detail Enhance</option><option value=\"denoise\">Video Denoise</option><option value=\"blur\">Soft Focus</option><option value=\"light\">Bright Exposure</option><option value=\"letterbox\">Cinema Bars</option></select></label><label id=\"export\">Format<select id=\"ratio\"><option>9:16</option><option>16:9</option><option>1:1</option><option>4:5</option></select></label><label>O‘lcham<select id=\"quality\"><option value=\"720\">720p</option><option value=\"1080\">1080p</option></select></label><p><small>Eksport uchun Telegram bot ichidan oching. Video serverga vaqtincha yuboriladi, renderdan keyin o‘chiriladi.</small></p><button id=\"render\">MP4 eksport</button><p id=\"status\" role=\"status\"></p><a id=\"result\" hidden download=\"kadr.mp4\">Tayyor videoni saqlash</a><button id=\"share\" hidden>Videoni ulashish</button><p><button id=\"save\">Montaj rejasini saqlash</button></p></section></details><section id=\"stats\" hidden><h2>CSV statistika</h2><small>CSV ustunlari: views, likes. Faqat mahalliy hisob, Meta API emas.</small><input id=\"csv\" type=\"file\" accept=\".csv,text/csv\"><p id=\"statsout\"></p></section></main><nav class=\"nav\"><a href=\"#\">Asosiy</a><a href=\"#workspace\" onclick=\"document.getElementById('workspace').open=true\">Loyiha</a><a href=\"#tools\">AI vositalar</a></nav><script src=\"https://telegram.org/js/telegram-web-app.js\"></script><script>\nconst $=id=>document.getElementById(id),f=$('file'),v=$('preview');let url,outUrl,outBlob;\nfunction data(){return {format:$('ratio').value,title:$('title').value,textmotion:$('textmotion').value,textpos:$('textpos').value,start:Number($('start').value),end:Number($('end').value),grade:$('grade').value,sound:$('sound').value,effect:$('effect').value,quality:$('quality').value}}\ndocument.querySelectorAll('[data-panel]').forEach(b=>b.addEventListener('click',()=>{let p=b.dataset.panel;$('notice').textContent='';if(p==='director'){$('directorPresets').hidden=false;$('directorPresets').scrollIntoView({behavior:'smooth'});return}if(p==='dub'){$('notice').textContent='Bu AI xizmati hali ulanmagan.';return}if(p==='stats'){$('stats').hidden=false;$('stats').scrollIntoView({behavior:'smooth'});return}$('workspace').open=true;$(p).scrollIntoView({behavior:'smooth',block:'center'})}));\nf.onchange=()=>{const file=f.files[0];if(!file)return;if(file.size>20000000){$('info').textContent='20 MB limitdan katta';f.value='';return}if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(file);v.src=url;$('info').textContent=file.name+' · '+(file.size/1000000).toFixed(1)+' MB'};\nv.onloadedmetadata=()=>{$('end').value=Math.min(60,Math.floor(v.duration*10)/10);$('start').value=0};\nfunction valid(d){return f.files[0]&&Number.isFinite(v.duration)&&d.start>=0&&d.end>d.start&&d.end<=v.duration+.01&&d.end-d.start<=60}\n$('grade').onchange=()=>{v.style.filter={none:'none',cinema:'contrast(1.12) saturate(.9)',warm:'sepia(.18) saturate(1.16)',mono:'grayscale(1)',teal:'contrast(1.12) saturate(1.08)',soft:'contrast(1.06) saturate(.8) brightness(1.08)',noir:'contrast(1.2) saturate(.75)',amber:'sepia(.2)',vivid:'saturate(1.2)'}[$('grade').value]};\n$('save').onclick=()=>{const d=data();if(!valid(d)){alert('Video va vaqt oralig‘ini tekshiring');return}const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(d,null,2)],{type:'application/json'}));a.download='kadr-plan.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};\n$('render').onclick=async()=>{const d=data(),auth=window.Telegram?.WebApp?.initData;if(!valid(d)){$('status').textContent='Video va vaqt oralig‘ini tekshiring';return}if(!auth){$('status').textContent='Telegram bot ichidagi Mini App orqali oching.';return}const b=$('render');b.disabled=true;$('result').hidden=true;$('share').hidden=true;$('status').textContent='Serverga yuborilmoqda va render qilinmoqda…';try{const r=await fetch('/api/render?'+new URLSearchParams(d),{method:'POST',headers:{'X-Telegram-Init-Data':auth,'Content-Type':'application/octet-stream'},body:f.files[0]});if(!r.ok)throw Error(await r.text());outBlob=await r.blob();if(outUrl)URL.revokeObjectURL(outUrl);outUrl=URL.createObjectURL(outBlob);$('result').href=outUrl;$('result').hidden=false;$('share').hidden=!navigator.canShare?.({files:[new File([outBlob],'kadr.mp4',{type:'video/mp4'})]});$('status').textContent='Render tugadi.'}catch(e){$('status').textContent='Xatolik: '+e.message}finally{b.disabled=false}};\n$('share').onclick=async()=>{try{await navigator.share({files:[new File([outBlob],'kadr.mp4',{type:'video/mp4'})]})}catch(e){if(e.name!=='AbortError')$('status').textContent='Ulashish ishlamadi. Saqlash havolasidan foydalaning.'}};\n$('csv').onchange=async()=>{const file=$('csv').files[0];if(!file)return;if(file.size>1000000){$('statsout').textContent='CSV 1 MB gacha';return}let rows=(await file.text()).replace(/^\\uFEFF/,'').trim().split(/\\r?\\n/).map(l=>l.split(',').map(x=>x.trim().replace(/^\"|\"$/g,'')));let head=rows.shift(),vi=head.indexOf('views'),li=head.indexOf('likes');if(vi<0||li<0){$('statsout').textContent='views va likes ustunlari kerak';return}let views=0,likes=0;for(const r of rows){views+=Number(r[vi])||0;likes+=Number(r[li])||0}$('statsout').textContent='Postlar: '+rows.length+' · Ko‘rishlar: '+views+' · Layklar: '+likes+' · Nisbat: '+(views?100*likes/views:0).toFixed(2)+'%';};\ndocument.querySelectorAll('[data-preset]').forEach(b=>b.onclick=()=>{const p={reels:['9:16','vivid','clean','fade','pop'],film:['9:16','teal','normal','grain','fade'],interview:['16:9','soft','podcast','none','static']}[b.dataset.preset];['ratio','grade','sound','effect','textmotion'].forEach((id,i)=>$(id).value=p[i]);$('grade').onchange();$('workspace').open=true;$('workspace').scrollIntoView({behavior:'smooth'})});window.Telegram?.WebApp?.ready();\n</script></html>"
import hashlib, hmac, json, time, math, subprocess, shutil
from urllib.parse import parse_qsl, urlsplit, parse_qs
from threading import Lock
render_lock = Lock()

def valid_web_owner(raw):
 try:
  pairs=parse_qsl(raw,keep_blank_values=True,max_num_fields=50)
  data=dict(pairs)
  if len(data)!=len(pairs): return False
  given=data.pop('hash')
  check='\n'.join(k+'='+v for k,v in sorted(data.items()))
  secret=hmac.new(b'WebAppData',TOKEN.encode(),hashlib.sha256).digest()
  expected=hmac.new(secret,check.encode(),hashlib.sha256).hexdigest()
  age=time.time()-int(data['auth_date'])
  return hmac.compare_digest(given,expected) and -60<=age<=86400 and int(json.loads(data['user'])['id'])==OWNER
 except (ValueError, KeyError, TypeError, AttributeError):
  return False

class WebHandler(BaseHTTPRequestHandler):
 def log_message(self, fmt, *args):
  return
 def fail(self, code, message):
  self.close_connection=True
  body=message.encode('utf-8')
  self.send_response(code)
  self.send_header('Content-Type','text/plain; charset=utf-8')
  self.send_header('Content-Length',str(len(body)))
  self.send_header('Cache-Control','no-store')
  self.end_headers()
  self.wfile.write(body)
 def do_POST(self):
  self.close_connection=True
  if urlsplit(self.path).path!='/api/render': return self.fail(404,'Endpoint topilmadi')
  if not valid_web_owner(self.headers.get('X-Telegram-Init-Data','')): return self.fail(403,'Telegram egasi orqali oching')
  try:
   n=int(self.headers.get('Content-Length','0'))
   if not 0<n<=20000000: return self.fail(413,'Video 20 MB gacha')
   q=parse_qs(urlsplit(self.path).query,max_num_fields=16,keep_blank_values=True)
   def arg(k,default): return q.get(k,[default])[0]
   start=float(arg('start','0')); end=float(arg('end','0'))
   if not (math.isfinite(start) and math.isfinite(end) and 0<=start<=3600 and 0<end-start<=60): raise ValueError()
   duration=end-start
   dims={'9:16':(720,1280),'16:9':(1280,720),'1:1':(720,720),'4:5':(720,900)}
   w,h=dims[arg('format','9:16')]
   if arg('quality','720')=='1080':
    w,h=w*3//2,h*3//2
    w-=w%2; h-=h%2
   vf=[f'scale={w}:{h}:force_original_aspect_ratio=decrease',f'pad={w}:{h}:(ow-iw)/2:(oh-ih)/2','setsar=1','fps=30']
   grade={'none':'','cinema':'eq=contrast=1.12:saturation=0.9:gamma=1.03','warm':'colorbalance=rs=0.07:bs=-0.05,eq=saturation=1.12','mono':'hue=s=0',"teal":"colorbalance=rs=-0.04:gs=0.02:bs=0.09:rh=0.08:gh=0.01:bh=-0.06,eq=contrast=1.12:saturation=1.08","soft":"eq=contrast=1.06:saturation=0.8:gamma=1.12","noir":"eq=contrast=1.2:saturation=0.75","amber":"colorbalance=rs=0.06:bs=-0.07,eq=saturation=0.85","vivid":"vibrance=intensity=0.2"}[arg('grade','none')]
   if grade: vf.append(grade)
   fade=min(0.5,duration/3)
   effect={'none':'','fade':f'fade=t=in:st=0:d={fade},fade=t=out:st={duration-fade}:d={fade}','grain':'noise=alls=8:allf=t+u','vignette':'vignette=PI/5',"rgb":"chromashift=cbh=5:crh=-5","trail":"tmix=frames=3","sharp":"unsharp=5:5:0.7:5:5:0","denoise":"hqdn3d=2:1.5:3:2.25","blur":"gblur=sigma=2","light":"eq=brightness=0.07:contrast=1.04","letterbox":"drawbox=x=0:y=0:w=iw:h=ih*0.08:color=black:t=fill,drawbox=x=0:y=ih*0.92:w=iw:h=ih*0.08:color=black:t=fill"}[arg('effect','none')]
   if effect: vf.append(effect)
   sound=arg('sound','normal')
   if sound not in ('normal','clean','mute','voice','podcast'): raise ValueError()
   motion=arg('textmotion','static')
   pos={'bottom':'h*0.78','center':'(h-th)/2','top':'h*0.12'}[arg('textpos','bottom')]
   if motion not in ('static','fade','slide','pop'): raise ValueError()
   title=arg('title','')[:150].replace(chr(0),'')
  except (ValueError,KeyError,OverflowError): return self.fail(400,'Montaj sozlamalari noto‘g‘ri')
  if not render_lock.acquire(blocking=False): return self.fail(429,'Boshqa render ishlamoqda')
  try:
   self.connection.settimeout(45)
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    with (p/'input').open('wb') as dst:
     remaining=n
     while remaining:
      chunk=self.rfile.read(min(65536,remaining))
      if not chunk: return self.fail(400,'Video to‘liq kelmadi')
      dst.write(chunk); remaining-=len(chunk)
    if title:
     (p/'title.txt').write_text(title,encoding='utf-8')
     anim={'static':'','fade':":alpha='min(1,max(0,t/0.5))'",'slide':'','pop':":alpha='min(1,max(0,t/0.15))'"}[motion]
     y=pos if motion!='slide' else "'"+pos+"+max(0,0.5-t)*h*0.2'"
     size="36" if motion!='pop' else "'36*(1+0.4*max(0,1-t/0.25))'"
     vf.append('drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:textfile=title.txt:expansion=none:fontsize='+size+':fontcolor=white:borderw=2:x=(w-tw)/2:y='+y+anim)
    args=['ffmpeg','-nostdin','-y','-v','error','-protocol_whitelist','file,pipe','-threads','2','-ss',str(start),'-i','input','-t',str(duration),'-map','0:v:0','-map','0:a:0?','-filter_threads','2','-vf',','.join(vf)]
    if sound=='mute': args+=['-an']
    else: args+=['-af',{'normal':'','clean':'highpass=f=80,afftdn=nf=-25,','voice':'highpass=f=80,equalizer=f=2500:t=q:w=1:g=2,','podcast':'highpass=f=80,acompressor=threshold=0.125:ratio=3:attack=20:release=150,'}[sound]+'loudnorm=I=-16:TP=-1.5:LRA=11','-c:a','aac','-b:a','128k']
    args+=['-c:v','libx264','-threads','2','-preset','veryfast','-pix_fmt','yuv420p','-b:v','3M','-maxrate','4M','-bufsize','8M','-movflags','+faststart','output.mp4']
    proc=subprocess.run(args,cwd=d,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=180)
    out=p/'output.mp4'
    if proc.returncode or not out.exists() or not 0<out.stat().st_size<=40000000: return self.fail(422,'Render ishlamadi. Qisqaroq video bilan sinang')
    self.send_response(200)
    self.send_header('Content-Type','video/mp4')
    self.send_header('Content-Disposition','attachment; filename=kadr.mp4')
    self.send_header('Cache-Control','no-store')
    self.send_header('Content-Length',str(out.stat().st_size))
    self.end_headers()
    with out.open('rb') as src: shutil.copyfileobj(src,self.wfile)
  except (BrokenPipeError,ConnectionResetError): pass
  except (subprocess.TimeoutExpired,TimeoutError): self.fail(504,'Render vaqti tugadi')
  except Exception: self.fail(500,'Render xatosi')
  finally: render_lock.release()

 def do_GET(self):
  if self.path.split('?')[0] not in ('/', '/health'):
   self.send_error(404); return
  body = (PAGE if self.path.split('?')[0]=='/' else 'OK').encode('utf-8')
  self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
async def setup_menu(application):
 try:
  await application.bot.set_chat_menu_button(chat_id=OWNER,menu_button=MenuButtonWebApp(text='KADR AI STUDIO',web_app=WebAppInfo(url='https://kadr-ai-production.up.railway.app/')))
 except Exception:
  print('Owner menu setup failed',flush=True)
Thread(target=ThreadingHTTPServer(('0.0.0.0',8080),WebHandler).serve_forever,daemon=True).start()

app=Application.builder().token(TOKEN).post_init(setup_menu).build()
app.add_handler(CommandHandler('start',start)); app.add_handler(CommandHandler('title',title)); app.add_handler(MessageHandler(filters.VIDEO|filters.Document.ALL,process))
app.run_polling()
