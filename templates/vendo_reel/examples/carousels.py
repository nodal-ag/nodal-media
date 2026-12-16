import math,sys,os,subprocess,glob
sys.path.insert(0,'/home/claude/reel1')
from render_v3 import LETTERS
from playwright.sync_api import sync_playwright
F=os.path.expanduser('~/.fonts')
def path(polys): return ' '.join('M'+' L'.join(f'{x:.1f} {y:.1f}' for x,y in p) for p in polys)
LOGO='<svg viewBox="0 0 556 160" class="%s"><g fill="none" stroke="#0D0B1F" stroke-width="8" stroke-linecap="round" stroke-linejoin="round">'+''.join(f'<path d="{path(p)}"/>' for p in LETTERS.values())+'<circle cx="498" cy="100" r="50"/></g><circle cx="498" cy="100" r="25" fill="#2BC48A"/></svg>'
def ring(f,size,num=''):
    r=42; c=2*math.pi*r; dot='<circle cx="50" cy="50" r="21" fill="#2BC48A"/>' if f>=1 else ''
    arc='' if f<=0 else f'<circle cx="50" cy="50" r="{r}" fill="none" stroke="#0D0B1F" stroke-width="9" stroke-linecap="round" stroke-dasharray="{c*f:.1f} {c+10:.1f}" transform="rotate(-90 50 50)"/>'
    t=f'<text x="50" y="62" text-anchor="middle" font-family="O" font-weight="700" font-size="34" fill="#0D0B1F">{num}</text>' if num else ''
    return f'<svg viewBox="0 0 100 100" width="{size}" height="{size}"><circle cx="50" cy="50" r="{r}" fill="none" stroke="#0D0B1F" stroke-opacity=".09" stroke-width="9"/>{arc}{dot}{t}</svg>'
bar=lambda w,h=18,c='#CFD1CB':f'<i class="bar" style="width:{w}px;height:{h}px;background:{c}"></i>'
tag=lambda s,k:f'<b class="tag {k}">{s}</b>'
av='<i class="av"></i>'
def row(*c): return '<div class="row">'+''.join(c)+'</div>'
sp='<span class="sp"></span>'
two=lambda a,b:f'<span class="two">{bar(a)}{bar(b,14,"#E1E3DD")}</span>'
today='<div class="card"><h4>Today</h4>'+row(av,two(230,150),sp,tag('Follow-up due','am'),tag('Call','mint'))+row(av,two(190,170),sp,tag('New prospect','soft'),tag('Call','mint'))+row(av,two(250,130),sp,tag('Call back','gr'),tag('Call','mint'))+'</div>'
follow='<div class="card"><h4>Follow-ups</h4>'+'<div class="late">'+row(av,two(210,140),sp,tag('Late','co'))+'</div>'+row(av,two(240,160),sp,tag('Thursday','gr'))+'<div class="msg"><b>WhatsApp message, ready to send</b>Hello, as promised, here is the quote we discussed.</div></div>'
arrow='<svg width="60" height="60" viewBox="0 0 60 60"><path d="M8 30H50M36 16L50 30L36 44" fill="none" stroke="#0D0B1F" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
hand=f'<div class="flow"><div class="card mini">{tag("Won","mint")}<h4>The lead</h4>{bar(200)}{bar(150,14,"#E1E3DD")}</div>{arrow}<div class="stack"><div class="card mini"><h4>Client</h4>{tag("Created","soft")}</div><div class="card mini"><h4>Quote</h4>{tag("Draft","am")}</div></div></div>'
def doc(n,on): return f'<div class="doc {"on" if on else ""}"><i></i>{bar(110,12)}{bar(86,12)}{bar(98,12)}<b>{n}</b></div>'
inv='<div class="card"><div class="docs">'+''.join(doc(n,n=="Invoice") for n in ["Quote","Order","Delivery note","Invoice"])+'</div><div class="chips">'+tag('E-mail','gr')+tag('Link','gr')+tag('PDF','gr')+'</div></div>'
coll='<div class="card"><h4>Payments</h4>'+row('<b class="k">Invoice</b>',bar(210),sp,tag('Late','co'))+row('<b class="k">Cheque</b>',bar(170),sp,tag('Due today','am'))+row('<b class="k">Cheque</b>',bar(230),sp,tag('Cashed','mint'))+'</div>'
def chip(s,r,x,y): return f'<div class="float" style="transform:rotate({r}deg);left:{x}px;top:{y}px">{s}</div>'
mess='<div class="mess">'+chip('Spreadsheet',-5,20,30)+chip('WhatsApp',4,500,0)+chip('Phone',-3,330,190)+chip('Word',5,40,330)+chip('Excel',-4,590,320)+'</div>'
def wrong_right(a,b): return f'<div class="wr"><div class="w"><svg width="64" height="64" viewBox="0 0 64 64"><path d="M18 18L46 46M46 18L18 46" stroke="#D9573F" stroke-width="7" stroke-linecap="round"/></svg>{a}</div><div class="r"><svg width="64" height="64" viewBox="0 0 64 64"><path d="M14 34L27 47L50 19" fill="none" stroke="#0E7A52" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>{b}</div></div>'
cta=lambda s:f'<div class="pill">{s}</div>'
C1=[("","From the first call<br>to the paid invoice,<br><em>in 4 steps.</em>","",'cover',0),
("","One sale,<br><em>five tools.</em>","A spreadsheet for prospects, WhatsApp and the phone, then Word or Excel for the quote and the invoice. Everything is typed twice.",mess,0),
("Step 1","Find","Every morning, the “Today” page lists who to call. The call sheet shows the script, and the outcome is saved in one click.",today,.25),
("Step 2","Convince","Every follow-up has a date, and the late ones rise to the top. WhatsApp messages are ready, with the client's details already filled in.",follow,.5),
("From step 2 to step 3","The handover","When a lead is won, Vendo creates the client and a draft quote. Nothing is retyped.",hand,.625),
("Step 3","Invoice","The quote becomes the order, the delivery note, then the invoice. You send it by e-mail, by link or as a PDF.",inv,.75),
("Step 4","Collect","Due dates are sorted, every cheque is followed until it is cashed, and one page shows what is left to collect.",coll,1),
("","Let's try it with<br><em>your own clients.</em>","Book a 30-minute demo: we import one of your prospect files and create your first quote together.",'end',1)]
sg=lambda n,t,a,b:(f"Sign {n}",t,"",wrong_right(a,b),n/5)
C2=[("","5 signs<br>your sales<br><em>are leaking.</em>","Swipe to check yours.",'cover',0),
sg(1,"Your quotes live<br>in Excel.","devis_final_v3.xlsx","With Vendo, the quote starts from the client card."),
sg(2,"Nobody knows<br>who called whom.","“Did someone call him?”","With Vendo, every call outcome is saved."),
sg(3,"Follow-ups depend<br>on memory.","“I'll call him back tomorrow.”","With Vendo, every follow-up has a date."),
sg(4,"Cheques sit<br>in a drawer.","“Which drawer was it?”","With Vendo, every cheque is followed until it is cashed."),
sg(5,"You see your numbers<br>at month end.","“We'll know on the 31st.”","With Vendo, one dashboard shows them live."),
("","How many<br><em>did you tick?</em>","Book a 30-minute demo, and we'll show you Vendo with your own clients.",'end',1)]
CSS=f'''@page{{size:1080px 1350px;margin:0}}*{{box-sizing:border-box;margin:0}}
@font-face{{font-family:O;font-weight:700;src:url(file://{F}/outfit-700.ttf)}}@font-face{{font-family:J;font-weight:600;src:url(file://{F}/plus-jakarta-sans-600.ttf)}}@font-face{{font-family:J;font-weight:700;src:url(file://{F}/plus-jakarta-sans-700.ttf)}}
body{{font-family:J;font-weight:600;color:#0D0B1F;width:1080px}}
.s{{width:1080px;height:1350px;position:relative;overflow:hidden;background:#F7F8F5;padding:96px 90px;page-break-after:always;-webkit-print-color-adjust:exact}}
.st{{font-weight:700;font-size:34px;color:#0E7A52;margin-bottom:22px}}h1{{font:700 108px/1.08 O;letter-spacing:-1px}}em{{font-style:normal;color:#0E7A52}}
.sg h1{{font-size:88px}}.cv h1{{font-size:104px}}p,.r{{text-wrap:pretty}}.s>p{{text-wrap:balance}}p{{font-size:42px;line-height:1.42;color:#4A475E;margin-top:34px}}
.vis{{position:absolute;left:90px;right:90px;bottom:215px}}
.ft{{position:absolute;left:90px;right:90px;bottom:72px;display:flex;justify-content:space-between;align-items:center}}.lg{{width:200px}}.pg{{font-size:28px;color:#6B6880;margin-right:24px}}.fr{{display:flex;align-items:center}}
.card{{background:#fff;border-radius:40px;padding:42px 44px;box-shadow:0 24px 60px rgba(13,11,31,.11),0 4px 12px rgba(13,11,31,.05)}}h4{{font-size:40px;font-weight:700;margin-bottom:12px}}
.row{{display:flex;align-items:center;gap:18px;height:98px}}.sp{{flex:1}}.bar{{display:block;border-radius:20px}}.two{{display:grid;gap:12px}}.av{{width:60px;height:60px;border-radius:50%;background:#E4E6E1}}.k{{width:130px;font-size:32px}}
.tag{{display:inline-block;border-radius:40px;padding:12px 24px;font-size:28px;font-weight:700;white-space:nowrap}}.am{{background:#FDF1D6;color:#8A5F05}}.mint{{background:#2BC48A}}.soft{{background:#DDF5EA;color:#0E7A52}}.gr{{background:#F0F1ED;color:#4A475E}}.co{{background:#FBE1DB;color:#B03D27}}
.late{{background:#FDF3F0;border-radius:26px;margin:0 -22px;padding:0 22px}}.msg{{background:#E3F7EC;border-radius:28px;padding:26px 32px;font-size:32px;line-height:1.4;margin-top:12px}}.msg b{{display:block;color:#0E7A52;font-size:27px;margin-bottom:6px}}
.flow{{display:flex;align-items:center;justify-content:space-between}}.mini{{width:390px;display:grid;gap:16px;justify-items:start}}.mini h4{{margin:0}}.stack{{display:grid;gap:30px}}
.docs{{display:flex;justify-content:space-between}}.doc{{width:190px;height:260px;border:3px solid #DADBD6;border-radius:22px;padding:24px 20px;display:grid;gap:14px;align-content:start;position:relative}}.doc>i:first-child{{height:14px;border-radius:8px;background:#D9DAD5}}.doc.on{{border:5px solid #0D0B1F}}.doc.on>i:first-child{{background:#2BC48A}}.doc b{{position:absolute;bottom:20px;left:0;right:0;text-align:center;font-size:25px}}.chips{{display:flex;gap:16px;margin-top:32px;justify-content:center}}
.mess{{height:470px;position:relative}}.float{{position:absolute;background:#fff;border-radius:30px;padding:34px 44px;font-size:44px;font-weight:700;box-shadow:0 24px 60px rgba(13,11,31,.12)}}
.wr{{display:grid;gap:34px}}.wr>div{{display:flex;gap:30px;align-items:center;border-radius:40px;padding:48px 44px;font-size:43px;line-height:1.32;font-weight:700}}.wr svg{{flex:none}}.w{{background:#fff;color:#6B6880;box-shadow:0 24px 60px rgba(13,11,31,.09)}}.r{{background:#DDF5EA}}
.cov{{display:flex;justify-content:center;margin-bottom:-10px}}.pill{{display:inline-block;background:#2BC48A;border-radius:70px;padding:36px 62px;font-size:46px;font-weight:700;box-shadow:0 20px 44px rgba(13,11,31,.14)}}.big{{width:640px;display:block;margin:0 auto 70px}}.endv{{text-align:center}}.by{{font-size:28px;color:#6B6880;margin:-58px 0 66px;padding-left:500px;text-align:center}}'''
def slides(C):
    o=''
    for i,(st,h,p,v,f) in enumerate(C):
        cov=v=='cover'; end=v=='end'
        vis=f'<div class="cov">{ring(0,360)}</div>' if cov else (f'<div class="endv">{LOGO%"big"}<div class="by">by Nodal</div>{cta("Book your demo")}</div>' if end else v)
        foot='' if end else f'<div class="ft">{LOGO%"lg"}<div class="fr"><span class="pg">{i+1} / {len(C)}</span>{ring(f,92)}</div></div>'
        if end: foot=f'<div class="ft"><span></span><div class="fr"><span class="pg">{i+1} / {len(C)}</span>{ring(1,92)}</div></div>'
        o+=f'<section class="s {"cv" if cov else ("sg" if st.startswith("Sign") else "")}">'+(f'<div class="st">{st}</div>' if st else '')+f'<h1>{h}</h1>'+(f'<p>{p}</p>' if p else '')+f'<div class="vis">{vis}</div>{foot}</section>'
    return f'<meta charset="utf-8"><style>{CSS}</style>{o}'
with sync_playwright() as pw:
    b=pw.chromium.launch(); pg=b.new_page(viewport=dict(width=1080,height=1350))
    for n,C in (("Vendo_Carousel_1_4_steps",C1),("Vendo_Carousel_2_5_signs",C2)):
        open(n+'.html','w').write(slides(C)); pg.goto('file://'+os.path.abspath(n+'.html')); pg.wait_for_timeout(400)
        bad=pg.evaluate("""[...document.querySelectorAll('.s')].map((s,i)=>{const v=s.querySelector('.vis').getBoundingClientRect(),e=[...s.querySelectorAll('h1,p')].pop().getBoundingClientRect();return [i+1,Math.round(v.top-e.bottom)]})"""); print(n,bad)
        pg.pdf(path=n+'.pdf',width='1080px',height='1350px',print_background=True,prefer_css_page_size=True)
    b.close()
for n in ("Vendo_Carousel_1_4_steps","Vendo_Carousel_2_5_signs"):
    subprocess.run(f"rm -f {n}-*.png; pdftoppm -r 48 -png {n}.pdf {n}; pdfinfo {n}.pdf | grep Pages; montage {n}-*.png -tile 4x -geometry +8+8 -background '#888' m_{n.split("_")[2]}.png",shell=True)
