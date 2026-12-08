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
PAGE = "<!doctype html><html lang=\"uz\"><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>KADR AI Studio</title><style>body{background:#101218;color:#f5f5f5;font:16px system-ui;margin:24px}main{max-width:600px;margin:auto}section{background:#20232d;padding:18px;border-radius:16px;margin:16px 0}video{width:100%;max-height:55vh}button,input,select{font:inherit;margin:8px 0;max-width:100%}button{background:#b7f36b;border:0;padding:12px;border-radius:10px}small{color:#b9bfcc}</style><main><h1>KADR AI Studio</h1><small>Bepul mahalliy prototip · fayl serverga yuborilmaydi</small><section><h2>Video tanlash</h2><input id=\"file\" type=\"file\" accept=\"video/*\"><p id=\"info\"></p><video id=\"preview\" controls playsinline></video></section><section><h2>Montaj reja</h2><label>Format <select id=\"ratio\"><option>9:16</option><option>16:9</option><option>1:1</option><option>4:5</option></select></label><br><label>Sarlavha <input id=\"title\" maxlength=\"150\"></label><br><label>Boshlanish (soniya) <input id=\"start\" type=\"number\" min=\"0\" value=\"0\"></label><br><label>Tugash (soniya) <input id=\"end\" type=\"number\" min=\"0\"></label><br><button id=\"save\">Montaj rejasini saqlash</button><p>Video eksport va AI funksiyalari hali ulanmagan.</p></section></main><script>let url;const f=document.querySelector('#file'),v=document.querySelector('#preview'),i=document.querySelector('#info');f.onchange=()=>{const x=f.files[0];if(!x)return;if(x.size>1000000000){i.textContent='1 GB limitdan katta';f.value='';return}if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(x);v.src=url;i.textContent=x.name+' · '+(x.size/1000000).toFixed(1)+' MB';};v.onloadedmetadata=()=>{document.querySelector('#end').value=Math.floor(v.duration)};document.querySelector('#save').onclick=()=>{const data={format:document.querySelector('#ratio').value,title:document.querySelector('#title').value,start:Number(document.querySelector('#start').value),end:Number(document.querySelector('#end').value)};if(!f.files[0]||data.end<=data.start||data.end>v.duration){alert('Video va vaqt oralig‘ini tekshiring');return}const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));a.download='kadr-plan.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};</script></html>"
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
