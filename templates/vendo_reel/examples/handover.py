"""Vendo reel B - 'The handover'."""
import math, os, sys, cairo
from endcard import *
from render_v3 import headline, card
from launch1 import tag, bar, lerp_col
HERE=os.path.dirname(os.path.abspath(__file__))
S2,S3,S4,T0,DUR=2.1,8.4,14.1,18.8,23.6
TAP=10.3; R=(540,738)
HEADS=[(["You just won","a new client."],-.8,1.95,112,"new client."),(["Now someone retypes","everything."],2.15,8.15,100,"everything."),
 (["One tap: Won."],8.45,13.85,118,"Won."),(["The quote is","already started."],14.15,18.6,104,"already started.")]
def avatar(ctx,x,y,r):
    ctx.set_source_rgb(*MINTBG); ctx.new_path(); ctx.arc(x,y,r,0,2*math.pi); ctx.fill()
    ctx.set_source_rgb(*DEEP); ctx.new_path(); ctx.arc(x,y-r*.22,r*.28,0,2*math.pi); ctx.fill()
    ctx.new_path(); ctx.arc(x,y+r*.62,r*.48,math.pi,2*math.pi); ctx.fill()
def lead(won,moved=False):
    def d(ctx,x,y,w,h):
        avatar(ctx,x+110,y+112,62)
        text_at(ctx,"New client",x+205,y+104,INK,PJS_B,48); text_at(ctx,"Quote discussed, price agreed",x+205,y+154,GREY,PJS_S,30)
        ctx.set_source_rgb(*LINE_); ctx.set_line_width(3); ctx.move_to(x+48,y+214); ctx.line_to(x+w-48,y+214); ctx.stroke()
        text_at(ctx,"Sale" if moved else "Lead",x+48,y+308,SOFT,PJS_S,32)
        bw=250; bx,by=x+w-48-bw,y+248
        rrect(ctx,bx,by,bw,96,48); ctx.set_source_rgb(*lerp_col(WHITE,MINT,won)); ctx.fill_preserve(); ctx.set_line_width(5); ctx.set_source_rgb(*lerp_col(INK,MINT,won)); ctx.stroke()
        text_at(ctx,"Won",bx+bw/2+(30*won),by+62,INK,PJS_B,42,anchor="c")
        if won>0:
            ctx.set_source_rgba(*INK,won); ctx.set_line_width(7); ctx.new_path(); ctx.move_to(bx+50,by+50); ctx.line_to(bx+64,by+64); ctx.line_to(bx+90,by+34); ctx.stroke()
    return d
LINE_=hx("#E6E7E2")
FIELDS=[("Client","Client name"),("Phone","Phone number"),("Line 1","First product"),("Price","First price"),("Line 2","Second product"),("Price","Second price")]
def ty(i): return 2.95+.82*i
def win(title,typed,t):
    def d(ctx,x,y,w,h):
        ctx.save(); rrect(ctx,x,y,w,h,32); ctx.clip(); ctx.set_source_rgb(*(INK if typed else GREYBG)); ctx.rectangle(x,y,w,78); ctx.fill(); ctx.restore()
        for k in range(3): ctx.set_source_rgba(*(WHITE if typed else INK),.28); ctx.new_path(); ctx.arc(x+36+k*26,y+39,8,0,2*math.pi); ctx.fill()
        text_at(ctx,title,x+w-30,y+50,WHITE if typed else INK,PJS_B,28,anchor="r")
        for i,(l,v) in enumerate(FIELDS):
            fy=y+128+i*118; text_at(ctx,l,x+32,fy,SOFT,PJS_S,24)
            act=ty(i)<=t<ty(i)+.82
            rrect(ctx,x+28,fy+14,w-56,62,14)
            if act and not typed: ctx.set_source_rgb(*AMBERBG); ctx.fill()
            elif typed:
                ctx.set_source_rgb(*WHITE); ctx.fill_preserve(); ctx.set_line_width(4 if act else 2); ctx.set_source_rgb(*(CORAL if act else hx("#D5D6D0"))); ctx.stroke()
            else: ctx.set_source_rgb(*GREYBG); ctx.fill()
            n=len(v) if not typed else int(len(v)*seg(t,ty(i)+.12,ty(i)+.68)); s=v[:n]
            tw=text_at(ctx,s,x+46,fy+55,INK,PJS_B,29) if s else 0
            if typed and act and int(t*5)%2==0: ctx.set_source_rgb(*CORAL); ctx.rectangle(x+50+tw,fy+26,4,38); ctx.fill()
    return d
def quote(t):
    def d(ctx,x,y,w,h):
        text_at(ctx,"Quote",x+50,y+90,INK,HEAD,64); tag(ctx,"Draft",x+w-160,y+46,AMBERBG,hx("#9A6A05"),30,58)
        a=eo(seg(t,14.6,15.0)); 
        if a>0: group(ctx,a,lambda c:(avatar(c,x+92,y+182,40),text_at(c,"New client",x+155,y+178,INK,PJS_B,36),text_at(c,"Filled in from the lead",x+155,y+216,GREY,PJS_S,26)))
        ctx.set_source_rgb(*LINE_); ctx.set_line_width(3); ctx.move_to(x+50,y+256); ctx.line_to(x+w-50,y+256); ctx.stroke()
        for i,s in enumerate(["First product","Second product"]):
            a=eo(seg(t,15.0+.35*i,15.45+.35*i))
            if a>0:
                def r(c,i=i,s=s):
                    yy=y+318+i*80; text_at(c,s,x+50,yy,INK,PJS_S,34); bar(c,x+w-190,yy-20,140,20,hx("#CFD1CB"))
                group(ctx,a,r)
        a=eo(seg(t,16.0,16.4))
        if a>0: group(ctx,a,lambda c:(rrect(c,x+50,y+446,w-100,82,24),c.set_source_rgb(*MINTBG),c.fill(),text_at(c,"Nothing retyped",x+w/2,y+500,DEEP,PJS_B,36,anchor="c")))
    return d
def frame(t):
    sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); ctx=cairo.Context(sf); background(ctx)
    for hl in HEADS: headline(ctx,t,*hl)
    if t<S2+.5:
        q=eio(seg(t,S2-.1,S2+.4)); bob=math.sin(t*2.4)*6
        for k in range(14):   # quiet mint confetti
            p=seg(t,.1+.03*k,1.7+.03*k); an=k*2.4
            if 0<p<1: ctx.set_source_rgba(*(MINT if k%3 else INK),(1-p)*(1-q)); ctx.new_path(); ctx.arc(540+math.cos(an)*(470*eo(p)),950+math.sin(an)*(360*eo(p))+90*p*p,9+k%4*3,0,2*math.pi); ctx.fill()
        card(ctx,540,950+bob-q*80,900,390,0,1+.02*math.sin(t*3),1-q,lead(0),r=44)
    if S2<=t<S3+.5:
        a=eo(seg(t,S2+.1,S2+.6)); q=eio(seg(t,S3-.1,S3+.35))
        card(ctx,292-(1-a)*200,1055,436,850,0,1-.1*q,a*(1-q),win("The lead",False,t),r=32)
        card(ctx,788+(1-a)*200,1055,436,850,0,1-.1*q,a*(1-q),win("Another tool",True,t),r=32)
        for i in range(6):     # the value carried by hand from left to right
            p=seg(t,ty(i),ty(i)+.3)
            if 0<p<1: ctx.set_source_rgba(*AMBER,1-q); ctx.new_path(); ctx.arc(lerp(470,600,eio(p)),630+128+i*118+45-30*math.sin(math.pi*p),13,0,2*math.pi); ctx.fill()
    if S3<=t<T0:
        a=min(1,max(0,back(seg(t,S3+.1,S3+.65)))) ; out=0
        f=.5+.25*eio(seg(t,TAP+.15,TAP+.8)); 
        ring(ctx,R[0],R[1]+lerp(0,0,out),100*a,21*a,f+.25*eio(seg(t,17.2,17.9)),glow=math.sin(math.pi*seg(t,TAP,TAP+.9))*.35,dot=max(0,back(seg(t,17.8,18.2),2.2)) if t>17.8 else 0,alpha=a)
        # stage rail
        rl=a*(1-eio(seg(t,S4-.2,S4+.2)))
        mv=eio(seg(t,11.0,11.8))
        if rl>0:
            def rail(c):
                for i,s in enumerate(["Leads","Sales"]):
                    on=(1-mv) if i==0 else mv; rrect(c,90+i*460,880,440,80,40); c.set_source_rgb(*lerp_col(GREYBG,INK,on)); c.fill()
                    text_at(c,s,90+i*460+220,932,lerp_col(GREY,WHITE,on),PJS_B,34,anchor="c")
            group(ctx,rl,rail)
        won=eo(seg(t,TAP,TAP+.2)); q=eio(seg(t,S4-.1,S4+.35)); press=math.sin(math.pi*seg(t,TAP-.08,TAP+.2))
        slide=math.sin(math.pi*mv)
        card(ctx,540+slide*90,1200+(1-a)*80,900,390,slide*3,1-.03*press-.06*slide,a*(1-q),lead(won,mv>.5),r=44)
        # small results that appear after the tap
        for i,s in enumerate(["Client created","Draft quote created"]):
            b=eo(seg(t,12.0+.6*i,12.4+.6*i))*(1-q)
            if b>0: pill(ctx,s,[300,735][i],1430+20*(1-b),b,size=32,h=78,pad=70,bg=MINTBG,fg=DEEP,shadow_on=False)
        if TAP-1.1<t<TAP+.6:   # finger
            k=eio(seg(t,TAP-1.1,TAP-.1)); fx,fy=lerp(980,817,k),lerp(1600,1305,k); al=min(1,k*3)*(1-seg(t,TAP+.25,TAP+.6))
            ctx.set_source_rgba(*INK,.22*al); ctx.new_path(); ctx.arc(fx,fy,46-10*press,0,2*math.pi); ctx.fill_preserve(); ctx.set_source_rgba(*INK,.7*al); ctx.set_line_width(5); ctx.stroke()
            rp=seg(t,TAP,TAP+.55)
            if 0<rp<1: ctx.set_source_rgba(*MINT,.8*(1-rp)); ctx.set_line_width(8); ctx.new_path(); ctx.arc(817,1305,50+170*rp,0,2*math.pi); ctx.stroke()
    if t>=S4 and t<T0+.5:
        a=min(1,max(0,back(seg(t,S4+.15,S4+.7)))); o=eio(seg(t,T0,T0+.45))
        card(ctx,540,1185+(1-a)*90-o*30,900,570,0,.94+.06*a,a*(1-o),quote(t),r=44)
    logo_end(ctx,t,T0,R,100,21,"Book your demo","link in bio")
    return sf
SCENES=[(0,6),(6,12),(12,T0),(T0,DUR)]
if __name__=="__main__":
    if sys.argv[1:2]==["stills"]: stills(frame,map(float,sys.argv[2:]),HERE,"b")
    else: render(frame,SCENES,"B_silent.mp4",HERE,"rb")
