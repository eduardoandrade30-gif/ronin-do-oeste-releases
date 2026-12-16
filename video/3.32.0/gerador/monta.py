# Padrão de vídeo explicativo (3.32.0) · passo 2: monta o vídeo no padrão fixo e junta a música do início ao fim.
# PADRÃO (reutilizar nas próximas versões):
#   duração = duração da música (a música nunca é cortada; o vídeo acompanha);
#   ABERTURA 4 s: sol vermelho cresce, ícone e título aparecem;
#   5 BLOCOS de ~7 s com cena real do jogo + pergaminho de legenda (título do bloco + uma frase);
#   ENCERRAMENTO ~7 s: ícone, nome, versão e chamada; últimos 1,2 s escurecem;
#   música entra em 0,5 s e sai em 3 s no fim; troca de bloco escurece 0,2 s; 1280×720, 30 qps, H.264 + AAC.
import os,sys,json,math,subprocess,shutil
from PIL import Image,ImageDraw,ImageFont
D='/home/claude/video';LG=sys.argv[1] if len(sys.argv)>1 else 'pt';C=os.path.join(D,'cenas' if LG=='pt' else 'cenas_'+LG)
MUS=sys.argv[2] if len(sys.argv)>2 else '/home/claude/live/audio/abertura-western-ronin.mp3'
OUT=sys.argv[3] if len(sys.argv)>3 else os.path.join(D,'explicativo-%s.mp4'%LG)
VER=sys.argv[4] if len(sys.argv)>4 else '3.32.0'
W,H,FPS=1280,720,30
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',MUS]).decode().strip())
N=int(dur*FPS)
T={
 'pt':{'b':[('1 · Katana','FRACO e FORTE encadeiam cortes. Cada lutador tem a sua arma.'),
            ('2 · Revólver e Espírito','TIRO usa o revólver. Com o Espírito cheio, ESPECIAL solta o golpe do lutador.'),
            ('3 · Aparo e Issen','Ataque no instante do golpe inimigo para APARAR. O golpe seguinte é o ISSEN.'),
            ('4 · Chefes','Eles esquivam, aparam e contra-atacam: viu o “!”, responda. Só falam parados, a 60% e 40%.'),
            ('5 · A jornada','Escolha relíquias, junte os cacos da lâmina quebrada e vença os 12 chefes.')],
       'fim':'Jogue agora','sub':'The Path of the Broken Blade · Ronin do Oeste'},
 'en':{'b':[('1 · Katana','LIGHT and HEAVY chain cuts. Every fighter has a weapon of their own.'),
            ('2 · Revolver and Spirit','SHOOT fires the revolver. With full Spirit, SPECIAL unleashes the fighter\'s move.'),
            ('3 · Parry and Issen','Attack right as the enemy strikes to PARRY. Your next strike is the ISSEN.'),
            ('4 · Bosses','They dodge, parry and counter: see the “!”, react. They only speak standing still, at 60% and 40%.'),
            ('5 · The journey','Pick relics, gather the shards of the broken blade and defeat the 12 bosses.')],
       'fim':'Play now','sub':'The Path of the Broken Blade · Ronin do Oeste'},
 'es':{'b':[('1 · Katana','DÉBIL y FUERTE encadenan cortes. Cada luchador tiene su propia arma.'),
            ('2 · Revólver y Espíritu','DISPARO usa el revólver. Con el Espíritu lleno, ESPECIAL suelta el golpe del luchador.'),
            ('3 · Parada e Issen','Ataca justo cuando golpea el enemigo para PARAR. El golpe siguiente es el ISSEN.'),
            ('4 · Jefes','Esquivan, paran y contraatacan: ves el «!», responde. Solo hablan quietos, al 60% y al 40%.'),
            ('5 · El viaje','Elige reliquias, junta los fragmentos de la hoja rota y vence a los 12 jefes.')],
       'fim':'Juega ahora','sub':'The Path of the Broken Blade · Ronin do Oeste'}}[LG]
FR=lambda n,s:ImageFont.truetype(os.path.join(D,n),s)
RYE=FR('rye-latin-400-normal.ttf',40);RYE2=FR('rye-latin-400-normal.ttf',64);BOLD=FR('alegreya-latin-700-normal.ttf',30);REG=FR('alegreya-latin-400-normal.ttf',26)
FUNDO=(18,13,24);SOL=(184,50,42);PAPEL=(234,215,168);ROLO=(200,154,92);TINTA=(42,22,12);QUEM=(138,30,30)
ICON=Image.open('/home/claude/icone2/icone-ronin-1024.png').convert('RGBA')
cenas={k:sorted(os.listdir(os.path.join(C,k))) for k in ['katana','revolver','aparo','chefe']}
telas=[Image.open(os.path.join(C,'tela%d.png'%i)).convert('RGB').resize((1200,640)) for i in range(2)]
A0=4.0;BL=[('katana',7.0),('revolver',7.0),('aparo',7.0),('chefe',7.8),('telas',7.0)]
t=A0;SEG=[]
for k,d in BL:SEG.append((k,t,t+d));t+=d
FIM0=t
def game(k,tt):
    if k=='telas':
        im=telas[0 if tt<3.5 else 1];z=1+0.05*((tt%3.5)/3.5);w,h=int(1200/z),int(640/z);return im.crop(((1200-w)//2,(640-h)//2,(1200-w)//2+w,(640-h)//2+h)).resize((1200,640),Image.LANCZOS)
    L=cenas[k];i=min(len(L)-1,int(tt*30));return Image.open(os.path.join(C,k,L[i])).convert('RGB').resize((1200,640),Image.NEAREST)
def quebra(txt,font,larg,d):
    ws=txt.split(' ');ls=[];c=''
    for w in ws:
        x=(c+' '+w).strip()
        if d.textlength(x,font=font)>larg and c:ls.append(c);c=w
        else:c=x
    if c:ls.append(c)
    return ls
def pergaminho(im,tit,txt,a):
    if a<=0:return
    ov=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(ov);x0,x1=120,W-120
    ls=quebra(txt,BOLD,x1-x0-60,d);h=58+len(ls)*36;y0=H-h-26
    d.rectangle([x0+12,y0,x1-12,y0+h],fill=PAPEL+(255,));d.rectangle([x0+12,y0,x1-12,y0+3],fill=(201,168,106,255));d.rectangle([x0+12,y0+h-3,x1-12,y0+h],fill=(201,168,106,255))
    for rx in (x0,x1-14):d.rectangle([rx,y0-6,rx+14,y0+h+6],fill=ROLO+(255,));d.rectangle([rx+2,y0-6,rx+4,y0+h+6],fill=(240,216,160,255))
    d.text((x0+34,y0+12),tit,font=RYE,fill=QUEM+(255,))
    for i,l in enumerate(ls):d.text((x0+34,y0+58+i*36-6),l,font=BOLD,fill=TINTA+(255,))
    if a<1:ov.putalpha(ov.getchannel('A').point(lambda v:int(v*a)))
    im.alpha_composite(ov)
def centro(d,y,s,f,cor):w=d.textlength(s,font=f);d.text(((W-w)/2,y),s,font=f,fill=cor)
def quadro(n):
    tt=n/FPS;im=Image.new('RGBA',(W,H),FUNDO+(255,));d=ImageDraw.Draw(im)
    if tt<A0 or tt>=FIM0:
        loc=tt if tt<A0 else tt-FIM0;fim=tt>=FIM0
        a=min(1,max(0,(loc-0.3)/1.0));sz=int(260+40*min(1,loc/1.6));ic=ICON.resize((sz,sz),Image.LANCZOS);ic.putalpha(ic.getchannel('A').point(lambda v:int(v*a)));im.alpha_composite(ic,(W//2-sz//2,290-sz//2))
        if loc>1.4:
            a2=min(1,(loc-1.4)/0.8);col=lambda c:tuple(int(v*a2+FUNDO[i]*(1-a2)) for i,v in enumerate(c))
            centro(d,470,'WESTERN RONIN 2',RYE2,col((240,194,76)));centro(d,552,T['sub'],REG,col((239,230,210)))
            if fim:centro(d,600,'Combat Core '+VER+' · '+T['fim'],BOLD,col((216,69,60)))
    else:
        for i,(k,s,e) in enumerate(SEG):
            if s<=tt<e:
                im.paste(game(k,tt-s),(40,0));a=min(1,(tt-s)/0.35,(e-tt)/0.25)
                pergaminho(im,T['b'][i][0],T['b'][i][1],a);break
    # trocas: escurece 0,2 s nas bordas de cada bloco; fim escurece 1,2 s
    bordas=[A0]+[e for _,_,e in SEG];k=0
    for b in bordas:
        dd=abs(tt-b)
        if dd<0.2:k=max(k,1-dd/0.2)
    if tt>dur-1.2:k=max(k,(tt-(dur-1.2))/1.2)
    if k>0:im.alpha_composite(Image.new('RGBA',(W,H),(0,0,0,int(255*min(1,k)))))
    # barra de progresso fina
    d=ImageDraw.Draw(im);d.rectangle([0,H-3,int(W*tt/dur),H],fill=(216,69,60,255))
    return im.convert('RGB')
tmp=os.path.join(D,'q_'+LG);shutil.rmtree(tmp,ignore_errors=True);os.makedirs(tmp)
for n in range(N):quadro(n).save(os.path.join(tmp,'%05d.jpg'%n),quality=90)
fo=max(0,dur-3)
subprocess.check_call(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',os.path.join(tmp,'%05d.jpg'),'-i',MUS,
  '-filter_complex','[1:a]afade=t=in:st=0:d=0.5,afade=t=out:st=%.3f:d=3[a]'%fo,'-map','0:v','-map','[a]',
  '-c:v','libx264','-preset','veryfast','-crf','23','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-t','%.3f'%dur,'-movflags','+faststart',OUT])
shutil.rmtree(tmp)
json.dump({'lingua':LG,'duracao_musica':dur,'quadros':N,'abertura':A0,'blocos':[[k,round(s,2),round(e,2)] for k,s,e in SEG],'encerramento':[round(FIM0,2),round(dur,2)],'fade_musica':[0.5,3.0]},open(OUT.replace('.mp4','.json'),'w'),ensure_ascii=False,indent=1)
print(OUT,dur,N)
