import io,base64
from PIL import Image
from engine import frame
OS=('OpenStax A&amp;P 2e, 6.5','https://openstax.org/books/anatomy-and-physiology-2e/pages/6-5-fractures-bone-repair')
SP=('StatPearls: Fracture Healing','https://www.ncbi.nlm.nih.gov/books/NBK551678/')
GO=('Goodman 2016, NIH/PMC','https://pmc.ncbi.nlm.nih.gov/articles/PMC4833637/')
DR=('StatPearls: Distal Radius Fractures','https://www.ncbi.nlm.nih.gov/books/NBK536916/')
NH=('NHS 111 Wales: Broken arm','https://111.wales.nhs.uk/brokenarmorwrist/')
B=[
('0:00–0:02','—','—',[.3,1.7],'HOOK: skateboard se girte hi haath zameen par lagta hai. X-ray flash mein haddi toot-ti dikhti hai, phir sojan aur neel.','Thud + bone crack (sab se loud)',DR),
('0:02–0:03','REWIND','—',[2.5],'Andar ka view, phir glitch ke saath sab ulta chalta hai.','Tape glitch',None),
('0:03–0:05','SLOW','RADIUS BONE',[4.35,4.64],'Force ki lehrein haddi mein upar jati hain. Haddi jhukti hai, crack phailta hai, phir SNAP.','Riser, phir bada crack',DR),
('0:05–0:07','MINUTES','FRACTURE',[6.5],'Tooti haddi apni jagah se hat jati hai.','Debris crunch',OS),
('0:07–0:09','MINUTES','TORN VESSELS',[8.5],'Phati hui naliyon se khoon bhar jata hai.','Wet squish + heartbeat',OS),
('0:09–0:11','MINUTES','PLATELETS',[10.6],'Peele platelets zakhm par jama hote hain.','Halkay blips',GO),
('0:11–0:14','HOURS','HEMATOMA',[13.1],'Khoon jam kar clot ban jata hai, fibrin ke dhaage phailtay hain. (lagbhag 6–8 ghantay)','Bubbles',OS),
('0:14–0:16','HOURS','BONE SET',[15.4],'Haddi seedhi ki jati hai aur cast lagta hai.','Click + thunk',DR),
('0:16–0:19','DAYS','MACROPHAGES',[17.9],'Macrophages clot aur murda cells saaf karte hain.','Soft squelch',GO),
('0:19–0:21','DAYS','SOFT CALLUS',[20.5],'Neela cartilage toote siray jorta hai.','Bubbles barhte hain',SP),
('0:21–0:24','WEEKS','OSTEOCLASTS',[23],'Jamni cells murda haddi ko khatam karte hain.','Chhota crunch',OS),
('0:24–0:26','WEEKS','OSTEOBLASTS',[24.9],'Sabz cells nai haddi banate hain, nai naliyan andar aati hain.','Rising arpeggio',OS),
('0:26–0:28','WEEKS','HARD CALLUS',[27.3],'Cartilage ki jagah asli haddi aa jati hai.','Chime',SP),
('0:28–0:32','MONTHS','REMODELING',[30.3,31.6],'Gumri ghis kar chhoti hoti hai, haddi wapas apni shape mein aati hai.','Music khulta hai',SP),
('0:32–0:35','MONTHS LATER','HEALED BONE',[33.3,34.9],'Cast toot kar girta hai. X-ray scan mein jurri hui haddi, sirf halka sa ubhar.','Plaster crack + scan beep',NH),
('0:35–0:37','—','—',[36.5],'LOOP: haath phir girta hai aur pehle frame par cut.','Whoosh, seedha impact mein',None)]
def im(t):
    b=io.BytesIO(); Image.fromarray(frame(t)).save(b,'PNG'); return '<img alt="frame at %.1f s" src="data:image/png;base64,%s">'%(t,base64.b64encode(b.getvalue()).decode())
rows=''
for i,(tm,h,l,ts,d,s,src) in enumerate(B,1):
    so=f'<p class=s>Source: <a href="{src[1]}">{src[0]}</a></p>' if src else ''
    rows+=f'<article><div class=f>{"".join(map(im,ts))}</div><div><h2>{i}. {l if l!="—" else ("Hook" if i==1 else "Rewind" if i==2 else "Loop")}</h2><p class=m>{tm} · HUD: {h}</p><p>{d}</p><p class=a>Sound: {s}</p>{so}</div></article>'
open('storyboard.html','w').write('''<!DOCTYPE html><html lang="ur-Latn"><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Broken Bone storyboard</title><style>
body{margin:0 auto;max-width:900px;padding:20px 16px;background:#0b171c;color:#e8efe9;font:16px/1.5 system-ui,sans-serif}h1{margin:0 0 4px;font-size:26px}h2{margin:8px 0 2px;font-size:19px}p{margin:4px 0}.m{color:#ffd45e}.a{color:#8ff0cf}.s{font-size:14px;color:#a9b9bd}a{color:#9fd8ee}
article{display:flex;flex-wrap:wrap;gap:16px;padding:18px 0;border-top:1px solid #2e4450}article>div:last-child{flex:1 1 240px}.f{display:flex;gap:6px}img{width:160px;height:auto;image-rendering:pixelated;display:block}img:only-child{width:270px}</style>
<h1>Broken Bone: storyboard</h1><p>36.67 s · 1080x1920 · 30 fps · 144 BPM chiptune · no voice. Har tasveer video ke asli engine se bani hai.</p>'''+rows+'</html>')
