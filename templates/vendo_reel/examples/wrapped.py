"""Vendo reel A - 'Your sales team's 2026, wrapped'."""
import math, os, sys, cairo
from endcard import *
from render_v3 import headline, card, excel
from launch1 import tag, bar
HERE=os.path.dirname(os.path.abspath(__file__))
ST=[0.0,2.6,4.9,8.4,11.7,14.7]; T0,DUR=18.0,23.0
HEADS=[(["2027: put it all","in one place."],14.75,17.8,108,"one place.")]
CW,CH,CX,CYY=900,1130,540,905
LC=hx("#F7F8F5"); INK2=hx("#1B1833"); MINT_L=hx("#C9F2E0")
def big(ctx,s,x,y,size,col,a=1):
    text_at(ctx,s,x,y,col,HEAD,size,a)
def s_title(ctx,x,y,w,h,lt):
    cx,cy=x+w/2,y+h-330
    for i,(r,f,sp) in enumerate([(230,.62,.5),(160,.4,-.8)]):
        ctx.set_line_width(34); ctx.set_source_rgba(*LC,.10); ctx.new_path(); ctx.arc(cx,cy,r,0,2*math.pi); ctx.stroke()
        a0=-math.pi/2+sp*lt*2; ctx.set_source_rgb(*(MINT if i==0 else LC)); ctx.new_path(); ctx.arc(cx,cy,r,a0,a0+2*math.pi*f*(.55+.45*eo(seg(lt,0,1.6)))); ctx.stroke()
    ctx.set_source_rgb(*MINT); ctx.new_path(); ctx.arc(cx,cy,64*(1+.06*math.sin(lt*5)),0,2*math.pi); ctx.fill()
    big(ctx,"Your sales",x+70,y+160,118,LC); big(ctx,"team's 2026,",x+70,y+290,118,LC); big(ctx,"wrapped",x+70,y+420,118,MINT)
def lab(ctx,s,x,y,col): text_at(ctx,s,x+70,y+120,col,PJS_B,44)
def s_excel(ctx,x,y,w,h,lt):
    lab(ctx,"Most-used app",x,y,INK)
    p=back(seg(lt,.25,.8)) if lt>.25 else 0
    if p>0:
        ctx.save(); ctx.translate(x+70,y+330); ctx.scale(p,p); big(ctx,"Excel",0,0,230,INK); ctx.restore()
    for i,(dx,dy,r) in enumerate([(-30,760,-8),(40,740,5),(0,775,-2)]):
        a=eo(seg(lt,.45+.16*i,.95+.16*i)); card(ctx,x+w/2+dx,y+dy+(1-a)*260,600,360,r+math.sin(lt*1.6+i),1,a,excel)
def s_file(ctx,x,y,w,h,lt):
    lab(ctx,"Most-opened file",x,y,GREY)
    names=["devis.xlsx","devis_final.xlsx","devis_final_v2.xlsx","devis_final_v3.xlsx"]
    for i,n in enumerate(names):
        a=eo(seg(lt,.2+.42*i,.65+.42*i)); last=i==3
        if a<=0: continue
        cy=y+265+i*185+(40 if last else 0)
        def d(c,X,Y,W_,H_,n=n,last=last):
            rrect(c,X+28,Y+H_/2-38,76,76,18); c.set_source_rgb(*hx("#1D7A45")); c.fill()
            c.set_source_rgb(1,1,1); c.set_line_width(5)
            c.rectangle(X+48,Y+H_/2-18,36,36); c.move_to(X+48,Y+H_/2); c.line_to(X+84,Y+H_/2); c.move_to(X+66,Y+H_/2-18); c.line_to(X+66,Y+H_/2+18); c.stroke()
            text_at(c,n,X+132,Y+H_/2+17,INK if last else SOFT,PJS_B,50 if last else 40)
        sc=1+(.04*math.sin(math.pi*seg(lt,1.9,2.4)) if last else 0)
        card(ctx,x+w/2,cy+(1-a)*80,w-100,180 if last else 140,0,sc,a,d,r=32,fill=MINTBG if last else LC)
def s_tomorrow(ctx,x,y,w,h,lt):
    lab(ctx,"Most-said sentence",x,y,MINT)
    for i,d in enumerate(["Mon","Tue","Wed","Thu"]):
        a=eo(seg(lt,.2+.5*i,.6+.5*i))
        if a<=0: continue
        by=y+210+i*215; hot=i==3
        def b(c,d=d,by=by,hot=hot,a=a):
            text_at(c,d,x+70,by+90,LC,PJS_B,34,.65)
            X=x+170+(1-a)*60; rrect(c,X,by,w-240,150,38); c.set_source_rgb(*(MINT if hot else INK2)); c.fill()
            text_at(c,"\"I'll call him back",X+40,by+64,INK if hot else LC,PJS_B,42); text_at(c,"tomorrow.\"",X+40,by+118,INK if hot else LC,PJS_B,42)
        group(ctx,a,b)
def cheque(ctx,x,y,w,h):
    rrect(ctx,x+26,y+26,90,16,8); ctx.set_source_rgb(*MINT); ctx.fill()
    text_at(ctx,"Cheque",x+w-26,y+50,INK,PJS_B,30,anchor="r")
    bar(ctx,x+26,y+84,w*.5); bar(ctx,x+26,y+114,w*.34)
    ctx.set_source_rgba(*INK,.6); ctx.set_line_width(4); ctx.new_path()
    for k in range(20): ctx.line_to(x+w-150+k*6,y+h-40+math.sin(k*1.3)*9)
    ctx.stroke()
def s_drawer(ctx,x,y,w,h,lt):
    text_at(ctx,"Favourite place for cheques",x+70,y+120,INK,PJS_B,44)
    p=back(seg(lt,.3,.85)) if lt>.3 else 0
    if p>0:
        ctx.save(); ctx.translate(x+70,y+290); ctx.scale(p,p); big(ctx,"The drawer",0,0,138,INK); ctx.restore()
    cl=eio(seg(lt,2.1,2.5)); fy=y+760+(1-cl)*70
    ctx.set_source_rgb(*DEEP); rrect(ctx,x+90,y+690,w-180,340,30); ctx.fill()
    ctx.save(); ctx.rectangle(x,y+300,w,fy-y-300+30); ctx.clip()
    for i in range(3):
        a=seg(lt,.55+.42*i,1.05+.42*i); 
        if a<=0: continue
        yy=lerp(y+480,y+800+i*10+cl*60,a*a); card(ctx,x+w/2+[-110,100,0][i],yy,420,210,[-9,8,-2][i]*(1-.4*a),1,min(1,a*5),cheque,r=20)
    ctx.restore()
    s,pd=shadow(w-140,270,30); ctx.set_source_surface(s,x+70-pd,fy-pd+16); ctx.paint()
    rrect(ctx,x+70,fy,w-140,270,30); ctx.set_source_rgb(1,1,1); ctx.fill()
    rrect(ctx,x+w/2-90,fy+110,180,34,17); ctx.set_source_rgb(*INK); ctx.fill()
SL=[(s_title,INK),(s_excel,MINT),(s_file,WHITE),(s_tomorrow,INK),(s_drawer,MINT)]
CHIPS=["Excel","devis_final_v3","\"Tomorrow\"","Cheque"]; IN=[15.3,15.75,16.2,16.65]; POP=(17.05,17.5); R=(540,1010)
def frame(t):
    sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); ctx=cairo.Context(sf); background(ctx)
    bo=1-eio(seg(t,T0-.2,T0+.2))
    if bo>0:
        sw=(CW-5*12)/6
        for i in range(6):
            x=90+i*(sw+12); e=ST[i+1] if i<5 else T0-.2; f=seg(t,ST[i],e)
            rrect(ctx,x,262,sw,10,5); ctx.set_source_rgba(*INK,.12*bo); ctx.fill()
            if f>.03: rrect(ctx,x,262,sw*f,10,5); ctx.set_source_rgba(*INK,bo); ctx.fill()
    for i,(fn,bg) in enumerate(SL):
        a0,b0=ST[i],ST[i+1]
        if t<a0-.05 or t>b0+.5: continue
        p=1 if i==0 else eo(seg(t,a0-.05,a0+.5)); q=eio(seg(t,b0-.05,b0+.45))
        card(ctx,CX,CYY+(1-p)*1300-q*120,CW,CH,(1-p)*5,1-.1*q,1-q,lambda c,x,y,w,h:fn(c,x,y,w,h,t-a0),r=56,fill=bg)
    for hl in HEADS: headline(ctx,t,*hl)
    if 14.7<=t:
        a=back(seg(t,14.8,15.3)) if t>14.8 else 0
        fill=sum(eio(seg(t,T+.2,T+.55)) for T in IN)/4; pop=seg(t,*POP)
        if t<T0 and a>0: ring(ctx,*R,180*a,36*a,fill,dot=max(0,back(pop,2.2)) if pop>0 else 0,glow=math.sin(math.pi*pop)*.3)
        for i,T in enumerate(IN):
            sx,sy=[(225,800),(850,790),(240,1270),(835,1245)][i]; ap=eo(seg(t,14.85+.1*i,15.2+.1*i)); k=eio(seg(t,T-.1,T+.35))
            if ap>0 and k<1:
                font(ctx,PJS_B[0],34,True); tw=ctx.text_extents(CHIPS[i]).x_advance+64
                card(ctx,lerp(sx,R[0],k),lerp(sy,R[1],k)+(1-ap)*30,tw,86,[-4,4,3,-3][i]*(1-k),1-.75*k,ap*(1-k**4),lambda c,x,y,w,h,s=CHIPS[i]:text_at(c,s,x+w/2,y+55,INK,PJS_B,34,anchor="c"),r=43)
    logo_end(ctx,t,T0,R,180,36,"Book your demo","link in bio")
    return sf
SCENES=[(0,4.9),(4.9,11.7),(11.7,18),(18,DUR)]
if __name__=="__main__":
    if sys.argv[1:2]==["stills"]: stills(frame,map(float,sys.argv[2:]),HERE,"a")
    else: render(frame,SCENES,"A_silent.mp4",HERE,"ra")
