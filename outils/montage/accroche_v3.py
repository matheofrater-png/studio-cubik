# Accroche v3 (bilan stats du 14/12) : la frame 0 montre l'ÉTAT FINAL en image,
# comme l'ouverture du Lancement. Léo gris, voûté, triste / Sam orange, lumineux, souriant.
# Chiffre choc en gros à côté du personnage, jamais un encadré qui les cache.
# 6 mots max à 0:00. Mouvement dès 0:00 (zoom lent, compteur qui tourne, halo qui pulse).
# Usage : python3 accroche_v3.py src.mp4 dst.mp4
import sys, os, math, subprocess, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30; DUR=1.6  # durée de l'ouverture remplacée (s)
F="/usr/share/fonts/opentype/inter/"
fb=lambda s: ImageFont.truetype(F+"InterDisplay-Bold.otf",s)
fx=lambda s: ImageFont.truetype(F+("InterDisplay-Black.otf" if os.path.exists(F+"InterDisplay-Black.otf") else "InterDisplay-Bold.otf"),s)
fm=lambda s: ImageFont.truetype(F+"Inter-Medium.otf",s)
BG=(12,14,26); WHITE=(238,238,244); GREY=(95,99,120); ORANGE=(255,150,55); SUN=(255,200,100)
LX,RX,GY=300,780,1300
# slug: (titre ≤4 mots, chiffre, valeur numérique à faire tourner ou None, côté du chiffre "S"/"L")
O=dict(
 _1_salaire=("Même salaire. 20 ans après…","48 000 €",48000,"S"),
 _12_marche=("1 an de marche…","912 km",912,"S"),
 _13_soldes=("10 ans de soldes…","+6 000 €",6000,"S"),
 _14_cadeaux=("Noël sans stress…","480 € prêts",480,"S"),
 _15_resolution=("1 an de pompes…","7 200 pompes",7200,"S"),
 _16_epargne_auto=("10 ans après…","12 000 €",12000,"S"),
 _17_scroll=("5 ans de scroll…","5 475 h perdues",5475,"L"),
 _18_nouvel_an=("2027 → 2037","6 000 €",6000,"S"),
)
def nb(s): return re.sub(r"(\d) (?=\d)","\\1\u00a0",s)
def lerpc(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def body(d,x,y,col,fat=0.0,slump=0.0,mood=0.0,bob=0.0,fit=0.0,s=1.35):
    hy=y-235*s+slump*45*s+bob; hx=x+slump*28*s; r=40*s
    d.ellipse((hx-r,hy-r,hx+r,hy+r),fill=col)
    ex=14*s; ey=hy-6*s+slump*4
    for sx in (-1,1):
        if mood<-0.3: d.line([(hx+sx*ex-8*s,ey+2),(hx+sx*ex+8*s,ey+2)],fill=BG,width=int(5*s))
        else: d.ellipse((hx+sx*ex-5*s,ey-5*s,hx+sx*ex+5*s,ey+5*s),fill=BG)
    my=hy+18*s; w=16*s
    if mood>=0: d.arc((hx-w,my-12*s-6*mood*s,hx+w,my+8*s+6*mood*s),20,160,fill=BG,width=int(5*s))
    else: d.arc((hx-w,my+2*s,hx+w,my+22*s-6*mood*s),200,340,fill=BG,width=int(5*s))
    neck=(x+slump*20*s,hy+r+4); hip=(x,y-90*s)
    if fat>0.05:
        tw=(22+fat*70)*s; cx=(neck[0]+hip[0])/2+fat*12; cy=(neck[1]+hip[1])/2+10
        d.ellipse((cx-tw/2-6,cy-(60+fat*10)*s,cx+tw/2+6,cy+(60+fat*10)*s),fill=col)
    d.line([neck,hip],fill=col,width=int((22+fit*8)*s))
    sh=(x+slump*16*s,hy+r+30*s)
    if fit>0.5:
        d.line([sh,(x-60*s,hy+150*s-60*(fit-0.5)*s)],fill=col,width=int(18*s))
        d.line([sh,(x+70*s,hy+40*s-60*(fit-0.5)*s)],fill=col,width=int(18*s))
    else:
        for sx in (-55-fat*20,55+fat*20): d.line([sh,(x+sx*s,hy+(165-fat*45)*s+slump*20*s)],fill=col,width=int(18*s))
    for sx in (-35-fat*10,35+fat*10): d.line([hip,(x+sx*s,y)],fill=col,width=int((20+fat*8)*s))
def frame(i,title,num,val,side):
    t=i/FPS
    img=Image.new("RGB",(W,H),BG)
    # halo derrière le gagnant, qui pulse
    hx=RX if side=="S" else LX
    a=0.55+0.15*math.sin(t*5)
    hal=Image.new("L",(W,H),0); ImageDraw.Draw(hal).ellipse((RX-320,GY-620,RX+320,GY+60),fill=int(200*a))
    hal=hal.filter(ImageFilter.GaussianBlur(110)); img.paste(Image.new("RGB",(W,H),(255,140,40)),(0,0),hal)
    d=ImageDraw.Draw(img)
    d.line([(90,GY+14),(990,GY+14)],fill=(40,44,64),width=5)
    bob=math.sin(t*6)*6
    body(d,LX,GY,GREY,fat=0.9,slump=1.0,mood=-1.2)
    body(d,RX,GY,ORANGE,mood=1.0,fit=1.0,bob=-abs(bob))
    for x,n,c in ((LX,"Léo",GREY),(RX,"Sam",ORANGE)):
        d.text((x,GY+80),n,font=fm(62),fill=c,anchor="mm")
    # titre (≤4 mots) en haut
    f=fx(96); tw=d.textlength(title,font=f)
    if tw>980: f=fx(int(96*980/tw))
    d.text((W/2,330),nb(title),font=f,fill=WHITE,anchor="mm")
    # chiffre choc à côté du personnage concerné, compteur qui finit de tourner
    p=min(1,t/0.5); p=1-(1-p)**3
    shown=num
    if val:
        v=val  # valeur finale dès la frame 0 (couverture)
        sv=f"{v:,}".replace(","," ")
        shown=re.sub(r"[\d ]*\d",sv,num,count=1)
    x=RX if side=="S" else LX; col=SUN if side=="S" else (200,205,225)
    fn=fx(int(118*(1+0.05*math.sin(t*7)))); w=d.textlength(nb(shown),font=fn)
    if w>560: fn=fx(int(fn.size*560/w))
    cx=min(max(x,300),780)
    d.text((cx,GY-560),nb(shown),font=fn,fill=col,anchor="mm",stroke_width=4,stroke_fill=BG)
    # zoom lent continu
    z=1.0+0.06*t/DUR
    im=img.resize((int(W*z),int(H*z)),Image.LANCZOS)
    ox=(im.width-W)//2; oy=int((im.height-H)*0.55)
    return im.crop((ox,oy,ox+W,oy+H))
if __name__=="__main__":
    src,dst=sys.argv[1],sys.argv[2]; slug=os.path.basename(src)[:-4]
    title,num,val,side=O["_"+slug]
    n=int(DUR*FPS)
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-i",src,"-filter_complex",
        f"[0:v]format=yuv420p,setsar=1[o];[1:v]trim=start={DUR-0.2:.2f},setpts=PTS-STARTPTS,fps={FPS},format=yuv420p,setsar=1[r];"
        f"[o][r]xfade=transition=fade:duration=0.2:offset={DUR-0.2}[v]",
        "-map","[v]","-map","1:a","-c:v","libx264","-preset","medium","-crf","20","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",dst],
        stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(i,title,num,val,side).tobytes())
    p.stdin.close(); p.wait()
