from PIL import Image, ImageDraw, ImageFont
import subprocess, os
B='/mnt/project-files/tiktok/'
OUT=B+'stories/'
os.makedirs(OUT+'20_ans_apres',exist_ok=True); os.makedirs(OUT+'histoires_animees',exist_ok=True)
F='/usr/share/fonts/opentype/inter/'
def font(w,s): return ImageFont.truetype(F+('Inter-Bold.otf' if w=='b' else 'Inter-SemiBold.otf' if w=='s' else 'Inter-Regular.otf'),s)
BG=(11,13,24); OR=(247,146,48); WH=(236,236,244); GR=(150,152,175)
def wrap(d,txt,f,maxw):
    words=txt.split(); lines=[]; cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines
def center(d,y,txt,f,col,maxw=940,lh=1.18):
    for l in wrap(d,txt,f,maxw):
        d.text((540-d.textlength(l,font=f)/2,y),l,font=f,fill=col); y+=int(f.size*lh)
    return y
def stick(d,x,y,s=1.0):
    r=46*s; d.ellipse((x-r,y-r,x+r,y+r),fill=WH)
    d.ellipse((x-16*s-5,y-10*s-5,x-16*s+5,y-10*s+5),fill=BG); d.ellipse((x+16*s-5,y-10*s-5,x+16*s+5,y-10*s+5),fill=BG)
    d.arc((x-18*s,y-2*s,x+18*s,y+22*s),20,160,fill=BG,width=5)
    w=int(22*s); top=y+r; d.line((x,top,x,top+120*s),fill=WH,width=w)
    d.line((x,top+20*s,x-55*s,top+100*s),fill=WH,width=int(18*s)); d.line((x,top+20*s,x+55*s,top+100*s),fill=WH,width=int(18*s))
    d.line((x,top+115*s,x-38*s,top+225*s),fill=WH,width=int(20*s)); d.line((x,top+115*s,x+38*s,top+225*s),fill=WH,width=int(20*s))
def tp(d,y,label,f,fg,bg,pad=22):
    w=d.textlength(label,font=f); d.rounded_rectangle((540-w/2-pad*1.6,y,540+w/2+pad*1.6,y+f.size+pad*2),radius=40,fill=bg)
    d.text((540-w/2,y+pad-4),label,font=f,fill=fg)
A=[("14","lun.","1_salaire","Avec 2 000 € par mois, tu mets combien de côté ?"),
("15","mar.","2_salle","Tu es allé à la salle combien de fois ce mois-ci ?"),
("16","mer.","3_voiture","Voiture neuve à crédit ou occasion payée cash ?"),
("17","jeu.","4_telephone","Tu changes de téléphone tous les combien ?"),
("18","ven.","5_coucher","Tu t'es couché à quelle heure hier soir ?"),
("19","sam.","6_livres","Tu as lu combien de livres cette année ?"),
("20","dim.","7_livraison","Tu te fais livrer combien de fois par semaine ?"),
("21","lun.","8_cigarette","Un paquet par jour pendant 10 ans, ça coûte combien ?"),
("22","mar.","9_anglais","15 minutes d'anglais par jour : tu tiendrais 3 ans ?"),
("23","mer.","10_cafe","Team café maison ou café à emporter ?"),
("24","jeu.","11_abonnements","Combien d'abonnements tu paies sans les utiliser ?"),
("25","ven.","12_marche","Tu marches combien de minutes par jour ?"),
("26","sam.","13_soldes","Tu vas craquer pendant les soldes ?"),
("27","dim.","14_cadeaux","Les cadeaux de Noël : payés en 4 fois ou préparés ?"),
("28","lun.","15_resolution","Ta résolution 2027 va tenir jusqu'en février ?"),
("29","mar.","16_epargne_auto","Tu épargnes ce qui reste ou tu épargnes d'abord ?"),
("30","mer.","17_scroll","Ton temps d'écran d'hier, sois honnête ?"),
("31","jeu.","18_nouvel_an","Tu commences à épargner en 2027 ?")]
for day,wd,vid,q in A:
    im=Image.new('RGB',(1080,1920),BG); d=ImageDraw.Draw(im)
    tp(d,170,f"CE SOIR 19 H",font('b',44),BG,OR)
    y=center(d,330,q,font('b',84),WH,maxw=920)
    # zone libre pour le sticker sondage : ~ y+40 .. 1150
    stick(d,290,1220,1.0); stick(d,790,1220,1.0)
    d.line((100,1530,980,1530),fill=(40,42,60),width=4)
    lf=font('s',56); 
    for x,n in ((290,'Léo'),(790,'Sam')): d.text((x-d.textlength(n,font=lf)/2,1560),n,font=lf,fill=WH)
    center(d,1700,"La réponse dans la vidéo de ce soir",font('r',40),GR)
    im.save(OUT+f'20_ans_apres/{day}dec_{vid}.png')
# Histoires Animées : extraits 12 s avec bandeau
H=[("16","mer.","1_pigeon_delegue","Ce soir 17 h 30 : on a élu un pigeon délégué 🐦"),
("17","jeu.","2a_telephone_partie1","Ce soir 17 h 30 : le seul du lycée sans téléphone 📱"),
("18","ven.","2_telephone_partie2","Ce soir 17 h 30 : la partie 2 📵"),
("19","sam.","3_pire_danse","Ce soir 17 h 30 : le concours de la pire danse 🕺")]
for day,wd,vid,txt in H:
    ov=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(ov)
    t=txt.rsplit(' ',1)[0]  # sans emoji (police)
    f=font('b',54); lines=wrap(d,t,f,860); h=len(lines)*66+60
    d.rounded_rectangle((70,1560,1010,1560+h),radius=36,fill=(124,58,237,235))
    y=1590
    for l in lines: d.text((540-d.textlength(l,font=f)/2,y),l,font=f,fill='white'); y+=66
    p=f'/tmp/w/ov_{vid}.png'; ov.save(p)
    subprocess.run(['ffmpeg','-v','error','-y','-ss','0','-t','12','-i',B+f'brainrot/lancement/{vid}.mp4','-i',p,
      '-filter_complex','[0:v][1:v]overlay=0:0,fade=t=out:st=11.5:d=0.5[v];[0:a]afade=t=out:st=11.3:d=0.7[a]','-map','[v]','-map','[a]',
      '-c:v','libx264','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',
      OUT+f'histoires_animees/{day}dec_{vid}.mp4'],check=True)
# images questions pour les jours suivants
Q=[("20","dim.","1_pigeon_delegue",30,"TEAM GÉRARD 🐦 ou TEAM KENZO ?"),
("21","lun.","2_telephone_partie2",40,"Vous voulez une partie 3 ?"),
("22","mar.","3_pire_danse",40,"Quelle histoire du lycée on raconte ensuite ?")]
for day,wd,vid,ts,q in Q:
    fr=f'/tmp/w/fr_{vid}.png'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ts),'-i',B+f'brainrot/lancement/{vid}.mp4','-frames:v','1',fr],check=True)
    im=Image.open(fr).convert('RGBA'); dk=Image.new('RGBA',im.size,(0,0,0,110)); im=Image.alpha_composite(im,dk); d=ImageDraw.Draw(im)
    q2=q.replace(' 🐦','')
    f=font('b',76); lines=wrap(d,q2,f,880); h=len(lines)*92+70
    d.rounded_rectangle((60,300,1020,300+h),radius=40,fill=(124,58,237,240))
    y=335
    for l in lines: d.text((540-d.textlength(l,font=f)/2,y),l,font=f,fill='white'); y+=92
    im.convert('RGB').save(OUT+f'histoires_animees/{day}dec_question_{vid.split("_",1)[1]}.png')
print('ok')
