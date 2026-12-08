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
PAGE = "<!doctype html><html lang=\"uz\"><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>KADR AI Studio</title><style>body{margin:0;background:#090e20;color:white;font:16px system-ui}main{padding:18px;max-width:650px;margin:auto}header{padding:10px 0 24px}h1{font-size:32px;margin:0}small{color:#b7bfd2}.tile{position:relative;overflow:hidden;border-radius:27px;padding:22px;min-height:155px;margin:18px 0;color:#101510;isolation:isolate}.tile:after{content:'✦';position:absolute;right:-35px;top:0;font-size:250px;line-height:1;color:#ffffff66;z-index:-1}.tile:before{content:'';position:absolute;top:0;left:0;right:0;height:9px;background:#fff;border-radius:0 0 50% 50%;box-shadow:0 3px 8px #b9e4ff}.lime{background:linear-gradient(125deg,#c2ff25,#72c800)}.gold{background:linear-gradient(125deg,#ffcc66,#e78a00)}.purple{background:linear-gradient(125deg,#ac38ec,#e94498);color:white}.blue{background:linear-gradient(125deg,#3679c8,#71c7ff)}.tile h2{font-size:32px;margin:30px 0 5px}.brand{font-weight:900;letter-spacing:2px}.tile button,button{border:0;border-radius:24px;padding:12px 18px;font-weight:700;background:#fff;color:#111}section{background:#1c2437;padding:18px;border-radius:22px;margin:16px 0}video{width:100%;max-height:55vh}input,select{font:inherit;max-width:100%;margin:8px 0}.pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}.pair .tile{margin:0;min-height:110px;padding:16px}.pair h2{font-size:23px}.snowoff .tile:before{display:none}</style><main><div class=\"tag\">● KADR PRO / STUDIO</div><h1>KADR AI</h1><small>Bepul mahalliy prototip · fayl serverga yuborilmaydi</small><style>body{background:#080a0e}main{max-width:540px}.tools{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.tools .tile{margin:0;min-height:65px;padding:12px 5px;border-radius:14px;background:#151922;color:#eaf1ff;border:1px solid #303744;text-align:center;font-size:13px}.tile:before,.tile:after{display:none}.tile small{display:block;font-size:10px;margin-top:8px}.core{text-align:center}.core canvas{width:100%;height:300px}.core h2{font-size:21px}.nav{display:flex;justify-content:space-around;padding:15px}.nav a{color:#80e8d5}section{background:#151922}button{background:#80e8d5}</style><div class=\"core\"><canvas id=\"optical\"></canvas><h2>OPTICAL NEURAL CORE</h2><small>CINEMATIC INTELLIGENCE SYSTEM</small></div><script>(()=>{const c=document.getElementById('optical'),x=c.getContext('2d');let t=0,col='#80e8d5';function frame(){let w=c.clientWidth,h=c.clientHeight,d=Math.min(devicePixelRatio,2);if(c.width!==Math.round(w*d)||c.height!==Math.round(h*d)){c.width=Math.round(w*d);c.height=Math.round(h*d)}x.setTransform(d,0,0,d,0,0);x.clearRect(0,0,w,h);let r=Math.min(w,h)*.29;t+=.014;x.save();x.translate(w/2,h/2);for(let j=0;j<8;j++){x.beginPath();x.arc(0,0,r*(1.5-j*.09),0,Math.PI*2);x.strokeStyle=j%2?col+'55':'#29343e';x.lineWidth=j%2?1:5;x.stroke()}for(let i=0;i<48;i++){x.save();x.rotate(i*Math.PI/24+t*.2);x.strokeStyle=col+'99';x.strokeRect(-2,-r*1.65,4,8);x.restore()}for(let i=0;i<9;i++){x.save();x.rotate(i*Math.PI*2/9+t*.25);x.fillStyle='#303946';x.strokeStyle='#62717d';x.beginPath();x.moveTo(r*.9,0);x.quadraticCurveTo(r*.55,r*.7,-r*.3,r*.24);x.lineTo(r*.3,-r*.17);x.quadraticCurveTo(r*.85,-r*.35,r*.9,0);x.fill();x.stroke();x.restore()}let g=x.createRadialGradient(-r*.1,-r*.1,0,0,0,r*.34);g.addColorStop(0,col);g.addColorStop(1,'#071019');x.fillStyle=g;x.beginPath();x.arc(0,0,r*.34,0,Math.PI*2);x.fill();x.strokeStyle=col;x.lineWidth=2;for(let j=0;j<3;j++){x.beginPath();x.arc(0,0,r*(.43+j*.1),t+j,t+j+1.4);x.stroke()}x.restore();requestAnimationFrame(frame)}frame();document.addEventListener('DOMContentLoaded',()=>{document.querySelectorAll('.tools .tile').forEach((el,i)=>{el.style.cursor='pointer';el.onclick=()=>{col=['#80e8d5','#ff8353','#ffd65a','#b48aff','#42bfff','#8f91ff','#ff4a8d','#48f5c0'][i];document.querySelectorAll('.tools .tile').forEach(z=>z.style.borderColor='#303744');el.style.borderColor=col}})})})();</script><h2 id=\"tools\">AI vositalar</h2><div class=\"tools\"><div class=\"tile\"><b>✦ AI rejissyor</b><small>Ulanmagan</small></div><div class=\"tile\"><b>✂ Avto montaj</b><small>Ulanmagan</small></div><div class=\"tile\"><b>CC AI subtitr</b><small>Ulanmagan</small></div><div class=\"tile\"><b>◈ Cinematic LUT</b><small>Ulanmagan</small></div><div class=\"tile\"><b>♫ Audio tozalash</b><small>Ulanmagan</small></div><div class=\"tile\"><b>◎ AI dublyaj</b><small>Ulanmagan</small></div><div class=\"tile\"><b>⚡ Video effektlar</b><small>Ulanmagan</small></div><div class=\"tile\"><b>▥ Instagram analiz</b><small>Ulanmagan</small></div></div><details id=\"workspace\"><summary style=\"padding:15px;background:#151922;border-radius:14px;cursor:pointer\">Montaj loyihasini ochish</summary><section id=\"project\"><h2>＋ Yangi loyiha</h2><input id=\"file\" type=\"file\" accept=\"video/*\"><p id=\"info\"></p><video id=\"preview\" controls playsinline></video></section><section id=\"edit\"><h2>Montaj reja</h2><label>Format <select id=\"ratio\"><option>9:16</option><option>16:9</option><option>1:1</option><option>4:5</option></select></label><br><label>Sarlavha <input id=\"title\" maxlength=\"150\"></label><br><label>Boshlanish (soniya) <input id=\"start\" type=\"number\" min=\"0\" value=\"0\"></label><br><label>Tugash (soniya) <input id=\"end\" type=\"number\" min=\"0\"></label><br><button id=\"save\">Montaj rejasini saqlash</button><p>Video eksport va AI funksiyalari hali ulanmagan.</p></section></details></main><nav class=\"nav\"><a href=\"#\">Asosiy</a><a href=\"#workspace\" onclick=\"document.getElementById('workspace').open=true\">Loyiha</a><a href=\"#tools\">AI vositalar</a></nav><script>let url;const f=document.querySelector('#file'),v=document.querySelector('#preview'),i=document.querySelector('#info');f.onchange=()=>{const x=f.files[0];if(!x)return;if(x.size>1000000000){i.textContent='1 GB limitdan katta';f.value='';return}if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(x);v.src=url;i.textContent=x.name+' · '+(x.size/1000000).toFixed(1)+' MB';};v.onloadedmetadata=()=>{document.querySelector('#end').value=Math.floor(v.duration)};document.querySelector('#save').onclick=()=>{const data={format:document.querySelector('#ratio').value,title:document.querySelector('#title').value,start:Number(document.querySelector('#start').value),end:Number(document.querySelector('#end').value)};if(!f.files[0]||data.end<=data.start||data.end>v.duration){alert('Video va vaqt oralig‘ini tekshiring');return}const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));a.download='kadr-plan.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};</script></html>"
class WebHandler(BaseHTTPRequestHandler):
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
