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
app=Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler('start',start)); app.add_handler(CommandHandler('title',title)); app.add_handler(MessageHandler(filters.VIDEO|filters.Document.ALL,process))
app.run_polling()
