# 3.32.0: ícone minimalista — ronin de perfil com kasa e lâmina quebrada (gerado por código, sem anexo)
from PIL import Image, ImageDraw, ImageFilter
import math,os,sys
S=1024
FUNDO=(18,13,24,255);SOL=(184,50,42,255);SOL2=(214,84,52,255);SIL=(10,8,14,255);ACO=(233,238,246,255);ACO2=(150,160,182,255);OURO=(240,194,76,255)
def rot(p,c,a):
    x,y=p[0]-c[0],p[1]-c[1];ca,sa=math.cos(a),math.sin(a);return (c[0]+x*ca-y*sa,c[1]+x*sa+y*ca)
def base(fundo=True):
    im=Image.new('RGBA',(S,S),(0,0,0,0));d=ImageDraw.Draw(im)
    if fundo:d.rounded_rectangle([0,0,S-1,S-1],radius=200,fill=FUNDO)
    d.ellipse([512-350,470-350,512+350,470+350],fill=SOL)
    d.ellipse([512-350,470-350,512+350,470+350],outline=SOL2,width=10)
    # corpo de perfil (olhando para a esquerda): costas curvas à direita, peito e braço para a frente
    d.polygon([(600,560),(690,560),(780,640),(820,760),(840,1024),(470,1024),(470,900),(430,860),(450,820),(520,800),(540,660)],fill=SIL)
    # pescoço, cabeça e rosto de perfil (testa, nariz, queixo)
    d.polygon([(600,520),(668,520),(676,590),(604,592)],fill=SIL)
    d.ellipse([584,430,700,548],fill=SIL)
    d.polygon([(592,470),(556,512),(588,522),(582,540),(604,552),(620,500)],fill=SIL)
    # kasa: cone largo e baixo, aba passando do rosto
    d.polygon([(380,452),(640,282),(900,452),(860,468),(420,468)],fill=SIL)
    d.line([(404,460),(876,460)],fill=(44,30,40,255),width=6)
    # lâmina quebrada (central): cabo embaixo, quebra no meio, ponta solta acima
    c=(400,690);a=math.radians(-16)
    def poly(pts):return [rot(p,c,a) for p in pts]
    d.polygon(poly([(378,1000),(422,1000),(422,860),(378,860)]),fill=SIL)          # cabo
    d.polygon(poly([(350,852),(450,852),(450,876),(350,876)]),fill=OURO)            # tsuba
    lam=[(380,852),(426,852),(426,560),(414,544),(404,566),(392,536),(380,556)]    # lâmina até a quebra (serrilhada)
    d.polygon(poly(lam),fill=ACO);d.line(poly([(418,850),(418,566)]),fill=ACO2,width=8)
    ponta=[(382,500),(394,484),(404,502),(416,476),(426,476),(426,300),(404,224),(382,300)]
    d.polygon([rot(rot(p,c,a),(405,400),math.radians(-9)) for p in [(x+18,y-22) for x,y in ponta]],fill=ACO)
    return im
im=base()
out=sys.argv[1] if len(sys.argv)>1 else '/home/claude/live/assets/icone'
os.makedirs(out,exist_ok=True)
def tam(img,n):
    r=img.resize((n,n),Image.LANCZOS)
    if n<=32:r=r.filter(ImageFilter.UnsharpMask(radius=1,percent=60,threshold=2))
    return r
for n in [16,32,48,64,180,192,512]:tam(im,n).save(os.path.join(out,'icone-ronin-%d.png'%n))
im.save('/home/claude/icone2/icone-ronin-1024.png')
if len(sys.argv)>2:
    pk=sys.argv[2];os.makedirs(pk,exist_ok=True)
    # Android: ícone legado (quadrado arredondado), redondo e adaptativo (primeiro plano 108dp + fundo)
    quad=Image.new('RGBA',(S,S),FUNDO);quad.alpha_composite(base(False))
    mask=Image.new('L',(S,S),0);ImageDraw.Draw(mask).ellipse([0,0,S-1,S-1],fill=255)
    red=Image.new('RGBA',(S,S),(0,0,0,0));red.paste(quad,(0,0),mask)
    fg=Image.new('RGBA',(S,S),(0,0,0,0));art=base(False).resize((int(S*0.66),int(S*0.66)),Image.LANCZOS);fg.alpha_composite(art,(int(S*0.17),int(S*0.17)))
    bg=Image.new('RGBA',(S,S),FUNDO)
    for dpi,n in [('mdpi',48),('hdpi',72),('xhdpi',96),('xxhdpi',144),('xxxhdpi',192)]:
        d=os.path.join(pk,'android','res','mipmap-'+dpi);os.makedirs(d,exist_ok=True)
        tam(im,n).save(os.path.join(d,'ic_launcher.png'));tam(red,n).save(os.path.join(d,'ic_launcher_round.png'))
        f=int(n*108/48);tam(fg,f).save(os.path.join(d,'ic_launcher_foreground.png'));tam(bg,f).save(os.path.join(d,'ic_launcher_background.png'))
    os.makedirs(os.path.join(pk,'play'),exist_ok=True);tam(im,512).save(os.path.join(pk,'play','icone_512.png'))
    os.makedirs(os.path.join(pk,'web'),exist_ok=True)
    for n in [16,32,48,64,180,192,512]:tam(im,n).save(os.path.join(pk,'web','icone-ronin-%d.png'%n))
    im.save(os.path.join(pk,'icone-ronin-1024.png'))
