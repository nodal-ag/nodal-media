"""Vendo reel C - '3 things your sales team will need in 2027'."""
import math, os, sys, cairo
from endcard import *
from render_v3 import headline, card
from launch1 import tag, bar, c_today, c_collect
HERE=os.path.dirname(os.path.abspath(__file__))
ST=[0,3.3,6.9,10.3]; T0,DUR=14.1,19.8; R=(540,752)
HEADS=[(["3 things your","sales team will","need in 2027"],-.8,3.1,122,"2027"),(["One list of who","to call today."],3.35,6.7,106,"today."),
 (["Follow-ups that","never slip."],6.95,10.1,106,"never slip."),(["A clear view of who","still has to pay."],10.35,13.9,98,"has to pay.")]
QS=[(5.2,5.8),(8.9,9.5),(12.1,12.7)]; POP=(12.8,13.3)
def c_late(ctx,x,y,w,h,lt):
    text_at(ctx,"Follow-ups",x+44,y+76,INK,PJS_B,42)
    rows=[("Thursday",GREYBG,GREY,0),("Friday",GREYBG,GREY,1),("Late",CORALBG,CORAL,2)]
    k=eio(seg(lt,1.1,1.8))
    for i,(lab,bg,fg,s) in enumerate(rows):
        a=eo(seg(lt,.15+.14*i,.55+.14*i))
        if a<=0: continue
        pos=lerp(2,0,k) if i==2 else i+k; ry=y+124+pos*108
        def row(c,i=i,lab=lab,bg=bg,fg=fg,ry=ry):
            if i==2:
                rrect(c,x+24,ry-8,w-48,92,26); c.set_source_rgb(*WHITE); c.fill_preserve(); c.set_source_rgba(*CORAL,.10+.25*k); c.fill_preserve() if False else c.new_path()
                rrect(c,x+24,ry-8,w-48,92,26); c.set_source_rgb(*hx("#FDF3F0")); c.fill()
            c.set_source_rgb(*hx("#E4E6E1")); c.new_path(); c.arc(x+76,ry+38,30,0,2*math.pi); c.fill()
            bar(c,x+124,ry+20,[210,170,190][i],18,hx("#CFD1CB")); bar(c,x+124,ry+48,[140,180,130][i],14)
            font(c,PJS_B[0],28,True); tw=c.text_extents(lab).x_advance+36; tag(c,lab,x+w-48-tw,ry+12,bg,fg,28,54)
        group(ctx,a,row)
CON=[c_today,c_late,lambda c,x,y,w,h,lt:c_collect(c,x,y,w,h,lt-.1)]
def frame(t):
    sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); ctx=cairo.Context(sf); background(ctx)
    for hl in HEADS: headline(ctx,t,*hl)
    # opening: 1 2 3
    if t<3.8:
        q=eio(seg(t,3.15,3.6))
        for i in range(3):
            p=back(seg(t,.3*i-.3,.2+.3*i)) if t>.3*i-.3 else 0
            if p>0: card(ctx,230+i*310,1080+math.sin(t*2+i)*8-q*60,270,330,[-4,0,4][i],p,1-q,lambda c,x,y,w,h,i=i:text_at(c,str(i+1),x+w/2,y+h/2+70,[LC,INK,INK][i],HEAD,200,anchor="c"),r=44,fill=[INK,MINT,WHITE][i])
    o=eio(seg(t,T0,T0+.45)); rin=min(1,max(0,back(seg(t,3.4,3.9)))) if t>3.4 else 0
    f=sum(eio(seg(t,*s)) for s in QS)/3; pop=seg(t,*POP)
    if 0<rin and t<T0:
        ring(ctx,*R,112*rin,23*rin,f,dot=max(0,back(pop,2.2)) if pop>0 else 0,glow=math.sin(math.pi*pop)*.3)
        if pop<=0:
            for i in range(3):
                al=eo(seg(t,ST[i+1]+.1,ST[i+1]+.4))*(1-eio(seg(t,(ST[i+2] if i<2 else POP[0])-.15,(ST[i+2] if i<2 else POP[0])+.05)))
                if al>0: text_at(ctx,str(i+1),R[0],R[1]+34,INK,HEAD,96,al,"c")
    for i,fn in enumerate(CON):
        a0=ST[i+1]; b0=ST[i+2] if i<2 else T0
        if a0<=t<b0+.5:
            a=min(1,max(0,back(seg(t,a0+.1,a0+.65)))); q=eio(seg(t,b0-.05,b0+.4))
            card(ctx,540+(1-a)*380-q*(380 if i<2 else 0),1185-(q*30 if i==2 else 0),920,480,(1-a)*5-(q*5 if i<2 else 0),1,a*(1-q),lambda c,x,y,w,h:fn(c,x,y,w,h,t-a0-.25),r=44)
    logo_end(ctx,t,T0,R,112,23,"Book your demo","link in bio")
    return sf
LC=hx("#F7F8F5")
SCENES=[(0,6.9),(6.9,T0),(T0,DUR)]
if __name__=="__main__":
    if sys.argv[1:2]==["stills"]: stills(frame,map(float,sys.argv[2:]),HERE,"c")
    else: render(frame,SCENES,"C_silent.mp4",HERE,"rc")
