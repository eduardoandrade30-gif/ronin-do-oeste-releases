# Padrão de vídeo explicativo (3.32.0) · passo 1: captura cenas reais do jogo, quadro a quadro (relógio do jogo travado).
# Cada cena grava RO.buf (300×160) a cada 2 ticks = 30 quadros por segundo de jogo.
import asyncio,sys,os,json,base64,shutil
sys.path.insert(0,'/home/claude')
from t3210 import INIT,SEED,JOGO,PREP
from playwright.async_api import async_playwright
URL=sys.argv[1] if len(sys.argv)>1 else 'http://localhost:8765/index.html'
OUT=sys.argv[2] if len(sys.argv)>2 else '/home/claude/video/cenas'
LG=sys.argv[3] if len(sys.argv)>3 else 'pt'
VET="localStorage.setItem('ro_primeira_v1',JSON.stringify({v:1,novo:false}));localStorage.setItem('ro_acess_v1',JSON.stringify({v:1,daltonico:false,idioma:'%s'}));"%LG
CAP="""(a)=>{var RO=window.__ro,p=RO.player,F=[];RO.manual=true;RO.state='play';
  function q(){F.push(RO.buf.toDataURL('image/png'));}
  function passo(n,fn){for(var i=0;i<n;i++){if(a.cena!=='aparo')p.inv=999;else if(p.inv>2)p.inv=Math.min(p.inv,2);if(p.hp<4)p.hp=p.hpMax||11;RO.hitstop=Math.min(RO.hitstop,4);if(fn)fn(i);RO.tick();if(i%2===0){RO.render();q();}}}
  RO.enemies.length=0;RO.shots.length=0;RO.bossLine=null;p.face=1;
  var gy=RO.room.ground,px=p.x;
  function inimigos(n,d){for(var i=0;i<n;i++){var e=RO.wrMakeEnemy(i%2?'bandit':'bandit',px+d+i*26,gy,false);e.state='chase';e.t=0;RO.enemies.push(e);}}
  if(a.cena==='katana'){inimigos(3,70);var ks=['atk','atk','atk','hvy'];
    passo(420,function(i){var e=RO.enemies.filter(function(x){return !x.dead;})[0];if(!e){if(i%90===0)inimigos(2,80);return;}
      var dx=e.x-p.x;RO.release('left');RO.release('right');if(Math.abs(dx)>26)RO.press(dx>0?'right':'left');
      if(i%12===0)RO.press(ks[(i/12|0)%4]);if(i%12===4){RO.release('atk');RO.release('hvy');}});}
  else if(a.cena==='revolver'){inimigos(3,150);
    passo(420,function(i){var e=RO.enemies.filter(function(x){return !x.dead;})[0];if(!e&&i%80===0)inimigos(2,140);
      if(e)p.face=e.x>p.x?1:-1;if(i<250){if(i%18===0)RO.press('shoot');if(i%18===5)RO.release('shoot');}
      if(i===260){p.sp=p.spMax||100;if(p.gainSp)p.gainSp(999);RO.press('sp');}if(i===268)RO.release('sp');});}
  else if(a.cena==='aparo'){inimigos(2,40);var pw=RO.parryWin;RO.parryWin=function(pp){return {ok:true,f:0,a:{}};};
    passo(420,function(i){var e=RO.enemies.filter(function(x){return !x.dead;})[0];if(!e&&i%60===0)inimigos(2,46);
      if(e)p.face=e.x>p.x?1:-1;if(p.counterT>0&&!p.atk&&i%3===0){RO.press('atk');}else RO.release('atk');});RO.parryWin=pw;}
  else if(a.cena==='chefe'){var bo=new RO.Boss('xerife',px+110,gy,0,false);RO.enemies.push(bo);RO.game.boss=bo;
    passo(40);bo.hp=Math.floor(bo.hpMax*0.58);
    var falou=false;passo(280,function(i){if(bo.bst==='fala331')falou=true;});
    bo.bst='idle';bo.bt=9999;bo.cd331=0;RO.bossLine=null;p.x=bo.x-26;p.face=1;
    passo(150,function(i){if(i===6){RO.press('atk');}if(i===10)RO.release('atk');p.x=Math.min(p.x,bo.x-18);});}
  return JSON.stringify({F:F,log:RO.chefes331?RO.chefes331.LOG.map(function(x){return x.t+(x.fam?':'+x.fam:'');}):[]});}"""
TELAS=["()=>{var RO=window.__ro;RO.state='play';RO.manual=true;RO.wrRelicScreen();}","()=>{var RO=window.__ro;try{RO.ui.hideOv();}catch(e){}RO.modoChefes.tela();}"]
async def main():
    if os.path.exists(OUT):shutil.rmtree(OUT)
    os.makedirs(OUT)
    async with async_playwright() as pw:
        b=await pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        info={}
        for cena in ['katana','revolver','aparo','chefe']:
            ctx=await b.new_context(viewport={'width':1200,'height':640});pg=await ctx.new_page();E=[];pg.on('pageerror',lambda e:E.append(str(e)))
            await pg.add_init_script(INIT+SEED+VET);await pg.goto(URL);await pg.wait_for_timeout(1200);await pg.evaluate(JOGO,'ronin')
            await pg.evaluate("()=>{var RO=window.__ro;for(var i=0;i<40;i++)RO.tick();}")
            R=json.loads(await pg.evaluate(CAP,{'cena':cena}));F=R['F'];d=os.path.join(OUT,cena);os.makedirs(d)
            for i,x in enumerate(F):open(os.path.join(d,'%04d.png'%i),'wb').write(base64.b64decode(x.split(',')[1]))
            info[cena]={'quadros':len(F),'erros':E[:3],'eventos':R['log'][:40]};await ctx.close()
        ctx=await b.new_context(viewport={'width':1200,'height':640});pg=await ctx.new_page()
        await pg.add_init_script(INIT+SEED+VET);await pg.goto(URL);await pg.wait_for_timeout(1200);await pg.evaluate(JOGO,'ronin')
        for i,t in enumerate(TELAS):
            await pg.evaluate(t);await pg.wait_for_timeout(400);await pg.screenshot(path=os.path.join(OUT,'tela%d.png'%i))
        await ctx.close();await b.close()
        json.dump(info,open(os.path.join(OUT,'info.json'),'w'));print(info)
asyncio.run(main())
