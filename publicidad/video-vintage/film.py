"""Vintage: 'Eran las 8:30'. Cartel antiguo en movimiento, 1080x1920, 24 fps dibujado de dos en dos (12 dibujos por segundo).
python3 film.py cuadros t1 t2 ...  -> hoja.png | python3 film.py video -> mudo.mp4 | python3 film.py portada"""
import sys, math, subprocess, numpy as np, cv2, skia
from multiprocessing import Pool
cv2.setNumThreads(1)
W,H,FPS,DUR=1080,1920,24,32.5
# ------- lo editable -------
TEL,DIR,HORA='614 188 7035','Mineral del Oro 4704, Col. Real de Minas','9:00 am - 9:00 pm'
CREMA,ROJO,CAFE,CARAMELO,NARANJA=(253,245,235),(217,35,35),(74,39,24),(183,124,80),(233,145,84)
ROJO2,PIEL,PAPEL,NOCHE=(190,27,27),(224,166,118),(247,234,212),(52,27,17)
A='assets/'
# ------- curvas -------
def cl(x): return 0. if x<0 else 1. if x>1 else float(x)
def tr(t,a,b): return cl((t-a)/(b-a))
def sm(x): x=cl(x); return x*x*(3-2*x)
def out(x,n=3): return 1-(1-cl(x))**n
def back(x,s=1.7): x=cl(x)-1; return x*x*((s+1)*x+s)+1
def lerp(a,b,x): return a+(b-a)*x
def gol(t,t0,f=5.,k=6.): d=t-t0; return 0. if d<0 else math.exp(-k*d)*math.cos(2*math.pi*f*d)
# ------- tinta -------
def pin(c,a=1.,**k): return skia.Paint(Color=skia.Color(*c,int(255*cl(a))),AntiAlias=True,**k)
def nump(a): return skia.Image.fromarray(np.ascontiguousarray(a),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType,copy=True)
MIP=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
class R: sem=0
def trazo(w,c=CAFE,vibra=1.6):
    return skia.Paint(Color=skia.Color(*c),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join,PathEffect=skia.PathEffect.MakeCompose(skia.CornerPathEffect.Make(14),skia.DiscretePathEffect.Make(26,vibra,R.sem)) if vibra else None)
def forma(cv,p,c,w=7,lin=CAFE,dx=6,dy=5):
    """Relleno corrido respecto a la linea, como tinta mal registrada."""
    if c: cv.save(); cv.translate(dx,dy); cv.drawPath(p,pin(c)); cv.restore()
    if w: cv.drawPath(p,trazo(w,lin))
def P(*pts,cierra=True):
    p=skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q) if len(q)==2 else p.quadTo(*q) if len(q)==4 else p.cubicTo(*q)
    if cierra: p.close()
    return p
def elip(x,y,a,b=None): b=b or a; p=skia.Path(); p.addOval(skia.Rect.MakeXYWH(x-a,y-b,2*a,2*b)); return p
def caja(x,y,w,h,r=0): p=skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(x,y,w,h),r,r); return p
def brazo(cv,pts,g,c):
    p=P(*pts,cierra=False); cv.drawPath(p,trazo(g+14)); q=trazo(g,c); cv.drawPath(p,q)
def rayos(cv,x,y,c,n=16,giro=0.,r=2300,a=1.):
    p=skia.Path()
    for k in range(n):
        q=giro+2*math.pi*k/n; e=math.pi/n/1.0*.5; p.moveTo(x,y); p.lineTo(x+r*math.cos(q-e),y+r*math.sin(q-e)); p.lineTo(x+r*math.cos(q+e),y+r*math.sin(q+e)); p.close()
    cv.drawPath(p,pin(c,a))
def estallido(x,y,r1,r2,n=18,giro=0.):
    return P(*[(x+(r1 if k%2 else r2)*math.cos(giro+math.pi*k/n),y+(r1 if k%2 else r2)*math.sin(giro+math.pi*k/n)) for k in range(2*n)])
def trama(w,h,f,c,cell=13,ang=.45):
    """Puntos de imprenta cuyo tamano sigue f(x,y) en 0..1. Devuelve BGRA premultiplicado."""
    Y,X=np.mgrid[0:h*2,0:w*2]/2.; u=(X*np.cos(ang)+Y*np.sin(ang))/cell; v=(-X*np.sin(ang)+Y*np.cos(ang))/cell
    s=(np.cos(2*np.pi*u)+np.cos(2*np.pi*v))/4+.5; m=(np.clip(f(X,Y),0,1)>1-s*.999-.0005).astype(np.float32); m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)
    return nump(np.round(np.dstack([m*c[2],m*c[1],m*c[0],m*255])).astype(np.uint8))
def imprime(a,w,pal,cell=8.,lo=2,hi=98,gam=1.,borde=0,clahe=1.5,ang=.45):
    """Convierte una foto en serigrafia de pocas tintas: pal va de clara a oscura."""
    k=w/a.shape[1]; h=int(round(a.shape[0]*k)); a=cv2.resize(a,(2*w,2*h),interpolation=cv2.INTER_AREA if k<.5 else cv2.INTER_CUBIC)
    al=a[...,3]/255. if a.shape[2]==4 else np.ones(a.shape[:2]); g=cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2GRAY)
    if clahe: g=cv2.createCLAHE(clahe,(6,6)).apply(g)
    g=cv2.GaussianBlur(g,(0,0),1.6).astype(np.float32); q=np.percentile(g[al>.5],[lo,hi]); d=(1-np.clip((g-q[0])/(q[1]-q[0]),0,1)**gam)*(len(pal)-1)
    Y,X=np.mgrid[0:2*h,0:2*w]/2.; u=(X*np.cos(ang)+Y*np.sin(ang))/cell; v=(-X*np.sin(ang)+Y*np.cos(ang))/cell; s=(np.cos(2*np.pi*u)+np.cos(2*np.pi*v))/4+.5
    i=np.clip(np.floor(d)+((d-np.floor(d))>s),0,len(pal)-1).astype(int); rgb=np.array(pal,np.float32)[i][...,::-1]
    m=(al>.5).astype(np.float32)
    if borde:
        b=int(borde); rgb=np.pad(rgb,((2*b,2*b),(2*b,2*b),(0,0))); m=np.pad(m,2*b); g2=cv2.dilate(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25))),cv2.getStructuringElement(2,(2*b+1,2*b+1))); rgb=rgb*m[...,None]+np.array(CREMA[::-1],np.float32)*(1-m[...,None]); m=g2
    z=np.dstack([rgb*m[...,None],m*255]); return nump(np.round(cv2.resize(z,(z.shape[1]//2,z.shape[0]//2),interpolation=cv2.INTER_AREA)).astype(np.uint8))
def abre():
    if hasattr(R,'ok'): return
    g=lambda p:cv2.imread(A+p,-1); f=lambda n:skia.Typeface.MakeFromFile(n)
    R.anton=f(A+'fuentes/Anton-Regular.ttf'); R.slab,R.guion=f('fuentes/alfa-slab-one.ttf'),f('fuentes/yellowtail.ttf'); R.t6,R.t7=f('fuentes/is600.ttf'),f('fuentes/is700.ttf')
    b=g('productos/frijoles-la-olla-am.webp'); R.bolsa=imprime(b,620,[CREMA,NARANJA,CARAMELO,CAFE],7.5,borde=9,gam=.9); R.bolsita=imprime(b,250,[CREMA,NARANJA,CARAMELO,CAFE],5.,borde=6,gam=.9)
    o=g('fotos/olla-de-barro.webp'); R.olla=imprime(o,1140,[CREMA,NARANJA,CARAMELO,(120,62,36),CAFE],8.5,gam=.85,clahe=2.)
    pc=[CREMA,(240,120,95),ROJO,(150,22,20),CAFE]
    R.cf=imprime(g('marca/canasta-frente.png'),1000,pc,6.5,clahe=0,gam=.8,lo=1,hi=99.5); R.cb=imprime(g('marca/canasta-fondo.png'),1000,pc,6.5,clahe=0)
    l=g('marca/logo-minisuper-am.png').astype(np.float32); l[...,:3]*=l[...,3:]/255; R.logo=nump(np.round(l).astype(np.uint8))
    d=lambda x,y,r0,r1:lambda X,Y:np.clip((np.hypot(X-x,Y-y)-r0)/(r1-r0),0,1)*.8
    R.vig={k:trama(W,H,d(540,980,520,1500),c,15) for k,c in dict(crema=NARANJA,rojo=(150,18,18),noche=(30,14,8),naranja=CARAMELO).items()}
    R.luna=trama(320,320,lambda X,Y:np.clip((X+Y-250)/330,0,1),CARAMELO,10); R.reloj=trama(700,700,lambda X,Y:np.clip((X+Y-640)/900,0,1),NARANJA,11)
    r=np.random.default_rng(4); n=lambda s:cv2.GaussianBlur(r.standard_normal((H,W)).astype(np.float32),(0,0),s)
    z=lambda s:(lambda x:x/x.std())(n(s)); R.papel=(1+.016*z(.8)+.018*z(6)+.02*z(60))[...,None]
    R.gasto=[]
    for k in range(3): m=(z(1.1)+.9*z(18)>3.35).astype(np.float32); m=cv2.GaussianBlur(m,(0,0),.7); m[120:300,270:810]=0; R.gasto.append((m*.85)[...,None])
    Y,X=np.mgrid[0:H,0:W]; e=np.maximum(np.abs(X/W-.5)*2,np.abs(Y/H-.5)*2)**6; q=np.hypot(X/W-.5,(Y/H-.5))/.707; R.marco=(1-.10*e-.10*q**3)[...,None].astype(np.float32)
    R.ok=1
def fu(tf,t): f=skia.Font(tf,t); f.setEdging(skia.Font.Edging.kAntiAlias); f.setSubpixel(True); return f
def ancho(s,tf,t): return fu(tf,t).measureText(s)
def ajusta(s,tf,t,w): return min(t,t*w/ancho(s,tf,t))
def txt(cv,s,x,y,tf,t,c,al=.5,som=None,d=7,k=1.,rot=0.,a=1.):
    """Texto impreso: sombra dura corrida y tinta encima. k escala el sello al caer."""
    f=fu(tf,t); w=f.measureText(s); cv.save(); cv.translate(x,y); cv.rotate(rot); cv.scale(k,k)
    if som:
        for j in range(1,d+1): cv.drawString(s,-al*w+j,j,f,pin(som,a))
    cv.drawString(s,-al*w,0,f,pin(c,a)); cv.restore()
def sello(t,t0): return None if t<t0 else 1+.22*(1-out((t-t0)/.2,2)) if t<t0+.21 else 1.
def tit(cv,t,t0,s,y,tam,c,som,tf=None,x=540,rot=0.,w=960):
    k=sello(t,t0)
    if k: tf=tf or R.anton; txt(cv,s,x,y,tf,ajusta(s,tf,tam,w),c,som=som,k=k,rot=rot+(k-1)*12)
def img(cv,im,x,y,k=1.,rot=0.,ax=.5,ay=.5,kx=1.,ky=1.,a=1.):
    cv.save(); cv.translate(x,y); cv.rotate(rot); cv.scale(k*kx,k*ky); cv.drawImage(im,-ax*im.width(),-ay*im.height(),MIP,skia.Paint(AntiAlias=True,Alphaf=cl(a))); cv.restore()
def logo(cv):
    p=caja(296,142,488,132,16); cv.save(); cv.translate(6,6); cv.drawPath(p,pin(CAFE)); cv.restore(); cv.drawPath(p,pin(CREMA)); q=caja(306,152,468,112,10); cv.drawPath(q,trazo(3,ROJO,0)); img(cv,R.logo,540,208,410/2213)
# ------- personajes -------
def cabeza(cv,x,y,s,pelo,animo,mira=0.,parp=False,gorra=False):
    cv.save(); cv.translate(x,y); cv.scale(s,s)
    if pelo=='chongo': forma(cv,elip(-66,-86,42),CAFE,0); forma(cv,P((-92,30),(-120,-110,20,-122),(112,-112,92,-10),(60,-50),(-40,-40),(-60,20)),CAFE,0)
    forma(cv,P((-72,-60),(-78,60,-30,92),(0,108,34,92),(80,58,74,-60),(0,-104,-72,-60)),PIEL,7)
    if pelo=='chongo': forma(cv,P((-84,10),(-104,-112,0,-112),(100,-108,82,-28),(30,-34,-6,-70),(-30,-20,-84,10)),CAFE,0,dx=0,dy=0)
    else:
        forma(cv,P((-80,-20),(-90,-90,-40,-96),(0,-112,44,-96),(92,-88,80,-20),(66,-58),(-64,-58)),CAFE,0,dx=0,dy=0)
    if gorra: forma(cv,P((-88,-66),(-74,-142),(70,-150),(88,-70),(0,-94,-88,-66)),CREMA,7); forma(cv,P((-88,-66),(-85,-88),(0,-112,85,-90),(88,-70),(0,-94,-88,-66)),ROJO,0,dx=0,dy=0)
    if parp or animo=='feliz':
        for e in (-30,30): cv.drawPath(P((e-14+mira*8,2),(e+mira*8,-16,e+14+mira*8,2),cierra=False),trazo(7,CAFE,0))
    else:
        for e in (-30,30): cv.drawOval(skia.Rect.MakeXYWH(e-8+mira*10,-14,16,22),pin(CAFE))
    if animo=='apuro':
        cv.drawPath(P((-48,-34),(-18,-44),cierra=False),trazo(7,CAFE,0)); cv.drawPath(P((20,-44),(50,-34),cierra=False),trazo(7,CAFE,0)); forma(cv,elip(6+mira*8,56,15,11),CAFE,0,dx=0,dy=0)
        forma(cv,P((92,-60),(112,-26,92,-18),(72,-26,92,-60)),CREMA,5)
    else:
        cv.drawPath(P((-34+mira*8,38),(mira*8,76,36+mira*8,38),cierra=False),trazo(8,CAFE,0))
        for e in (-52,52): cv.drawOval(skia.Rect.MakeXYWH(e-13+mira*6,24,26,18),pin(ROJO,.55))
    if pelo=='bigote': cv.drawPath(P((-4,26),(-40,10,-58,38),(-20,50,0,36),(20,50,58,38),(40,10,4,26)),pin(CAFE))
    cv.drawPath(P((2+mira*10,4),(14+mira*10,20),(0+mira*10,22),cierra=False),trazo(5,CAFE,0)); cv.restore()
def clienta(cv,x,y,s,fase,animo,bolsa=False,dir=1):
    """Camina: y es el piso."""
    b=abs(math.sin(fase))*12; cv.save(); cv.translate(x,y); cv.scale(s*dir,s)
    for k in (0,1):
        q=math.sin(fase+k*math.pi)*.62; lx=math.sin(q)*170; ly=-max(0,math.cos(fase+k*math.pi))*26
        brazo(cv,[(0,-190-b),(lx*.45,-90+ly*.6),(lx,-18+ly)],20,PIEL); forma(cv,P((lx-24,-30+ly),(lx+20,-32+ly),(lx+58,-4+ly),(lx-24,-2+ly)),CAFE,0,dx=0,dy=0)
    q=math.sin(fase)*.6
    brazo(cv,[(-26,-440-b),(-70-q*60,-350-b),(-60-q*110,-262-b)],28,ROJO2)
    forma(cv,P((-58,-470-b),(58,-470-b),(112,-170-b),(0,-150-b,-112,-170-b)),ROJO,8)
    for k in range(3): cv.drawCircle(6,-420+k*76-b,8,pin(CREMA))
    forma(cv,P((-64,-486-b),(0,-452-b,64,-486-b),(70,-452-b),(0,-420-b,-70,-452-b)),NARANJA,6)
    cabeza(cv,6,-566-b,1.,'chongo',animo,mira=.7)
    if bolsa: brazo(cv,[(30,-440-b),(104,-372-b),(150,-338-b)],28,ROJO); cv.save(); cv.translate(178,-330-b); cv.rotate(4*math.sin(fase*2)); cv.scale(dir,1); img(cv,R.bolsita,0,-18,.92,ay=0.); cv.restore()
    else: brazo(cv,[(30,-440-b),(82+q*50,-352-b),(120+q*70,-300-b)],28,ROJO)
    cv.restore()
def tendero(cv,x,y,s,t,saluda=0.,animo='bien',deja=0.):
    cv.save(); cv.translate(x,y); cv.scale(s,s)
    if saluda>0: w=math.sin(t*9)*22; brazo(cv,[(-96,-190),(-170,-250),(-176+w,-250-150*saluda)],44,CREMA); forma(cv,elip(-178+w*1.2,-282-150*saluda,32),PIEL,7)
    forma(cv,P((-120,40),(-126,-200,-60,-222),(60,-222),(126,-200,120,40)),CREMA,8); forma(cv,P((-70,40),(-74,-140),(-46,-140),(-40,-214),(-20,-214),(-16,-130),(16,-130),(20,-214),(40,-214),(46,-140),(74,-140),(70,40)),ROJO,6)
    cabeza(cv,0,-300,1.,'bigote',animo,mira=.55,gorra=True)
    if deja>0: brazo(cv,[(96,-186),(170,-110),(170+70*deja,-60)],44,CREMA); forma(cv,elip(196+76*deja,-52,32),PIEL,7)
    else: brazo(cv,[(96,-186),(150,-90),(110,10)],44,CREMA)
    cv.restore()
def reloj(cv,x,y,s,t,hora,risa=0.):
    sq=1+.04*math.sin(t*22)*risa; cv.save(); cv.translate(x,y); cv.scale(s*(2-sq),s*sq)
    for e in (-1,1):
        brazo(cv,[(e*170,250),(e*220,340)],30,CAFE); cv.save(); cv.translate(e*170,-292); cv.rotate(e*32+math.sin(t*70)*3*(.4+risa)); forma(cv,P((-104,34),(-100,-78,0,-82),(100,-78,104,34)),NARANJA,9); cv.restore()
        brazo(cv,[(e*300,20),(e*(400+14*math.sin(t*9)),-60-e*20),(e*390,-170+18*math.sin(t*9+e))],30,CAFE); forma(cv,elip(e*390,-196+18*math.sin(t*9+e),40),CREMA,9)
    brazo(cv,[(0,-300),(0,-392)],16,CAFE); forma(cv,caja(-34,-420,68,44,10),CAFE,0,dx=math.sin(t*70)*8*(.3+risa),dy=0)
    forma(cv,elip(0,0,318),CAFE,0,dx=8,dy=8); forma(cv,elip(0,0,308),ROJO2,9); forma(cv,elip(0,0,258),CREMA,8,dx=5,dy=4)
    cv.save(); cv.clipPath(elip(5,4,252),True); cv.drawImage(R.reloj,-300,-300); cv.restore()
    for k in range(12):
        q=k*math.pi/6; a,b=(206,238) if k%3 else (194,240); cv.drawLine(a*math.sin(q),-a*math.cos(q),b*math.sin(q),-b*math.cos(q),trazo(9 if k%3 else 15,CAFE,0))
    for e in (-1,1):
        forma(cv,elip(e*76,-62,44,52),CREMA,8,dx=0,dy=0); cv.drawCircle(e*76+14*math.sin(t*2.2),-44,17,pin(CAFE)); cv.drawPath(P((e*22,-104),(e*136,-150),(e*138,-122),(e*26,-70)),pin(CAFE))
    if risa: forma(cv,P((-110,60),(0,104,110,60),(96,186,0,190),(-96,186,-110,60)),CAFE,0,dx=0,dy=0); forma(cv,P((-94,72),(0,110,94,72),(88,104),(0,138,-88,104)),CREMA,0,dx=0,dy=0)
    else: cv.drawPath(P((-90,130),(0,86,96,122),cierra=False),trazo(13,CAFE,0))
    for L,g,q in ((150,20,hora/12),(218,12,hora%1)): q*=2*math.pi; cv.drawLine(-26*math.sin(q),26*math.cos(q),L*math.sin(q),-L*math.cos(q),trazo(g,ROJO,0))
    cv.drawCircle(0,0,19,pin(ROJO)); cv.drawCircle(0,0,8,pin(CREMA)); cv.restore()
def olla(cv,x,y,s,llena=0):
    cv.save(); cv.translate(x,y); cv.scale(s,s)
    for e in (-1,1): brazo(cv,[(e*150,-120),(e*206,-130),(e*190,-60),(e*146,-66)],14,NARANJA)
    forma(cv,P((-160,-150),(-190,-10,-90,0),(90,0),(190,-10,160,-150)),NARANJA,9); forma(cv,elip(0,-152,166,36),CAFE,9,dx=0,dy=0)
    r=np.random.default_rng(3)
    for _ in range(18): q=r.uniform(0,6.3); d=r.uniform(0,1)**.5; frijol(cv,130*d*math.cos(q),-150+18*d*math.sin(q),1.,r.uniform(0,180),CARAMELO)
    cv.restore()
def frijol(cv,x,y,s,rot,c):
    cv.save(); cv.translate(x,y); cv.rotate(rot); cv.scale(s,s); cv.drawOval(skia.Rect.MakeXYWH(-17,-11,34,22),pin(CAFE)); cv.drawOval(skia.Rect.MakeXYWH(-13,-8,27,17),pin(c)); cv.drawOval(skia.Rect.MakeXYWH(-8,-6,11,5),pin(CREMA,.7)); cv.restore()
def fondo(cv,c,v): cv.clear(skia.Color(*c)); 
# ------- escenas -------
def e_noche(cv,t):
    cv.clear(skia.Color(*CAFE)); cv.drawPath(elip(176,892,100),pin(CREMA)); cv.save(); cv.clipPath(elip(176,892,100),True); cv.drawImage(R.luna,26,742); cv.restore()
    r=np.random.default_rng(8)
    for k in range(34):
        x,y=r.uniform(40,1040),r.uniform(330,1000); z=r.uniform(3,8)*(1 if (k+int(t*3))%5 else .4)
        if math.hypot(x-176,y-892)>130 and y>790: cv.drawPath(P((x,y-2*z),(x+z*.4,y-z*.4),(x+2*z,y),(x+z*.4,y+z*.4),(x,y+2*z),(x-z*.4,y+z*.4),(x-2*z,y),(x-z*.4,y-z*.4)),pin(CREMA))
    cv.drawPath(P((0,1060),(150,900,330,985),(520,860,760,985),(900,920,1080,1000),(1080,1920),(0,1920)),pin((128,76,48))); cv.drawImage(R.vig['noche'],0,0)
    cv.drawPath(caja(-10,1502,1100,440),pin(CARAMELO)); cv.drawLine(0,1502,1080,1502,trazo(9))
    forma(cv,caja(520,1010,470,492),CREMA,9); forma(cv,P((470,1020),(755,812),(1040,1020)),ROJO,9); forma(cv,caja(880,800,58,130),ROJO2,8)
    forma(cv,caja(566,1080,256,206),NARANJA,9); 
    for k,(x,h) in enumerate(((622,54),(694,72),(766,46))): b=math.sin(t*3+k)*3; cv.drawPath(caja(x-22,1286-h-26+b,44,h+30,20),pin(CAFE)); cv.drawCircle(x,1286-h-34+b,25,pin(CAFE))
    cv.drawLine(694,1080,694,1286,trazo(6)); cv.drawPath(caja(552,1286,286,18),pin(CAFE)); forma(cv,caja(856,1210,104,292),CARAMELO,9); cv.drawCircle(876,1364,8,pin(CAFE))
    clienta(cv,lerp(-120,392,tr(t,.0,4.1)),1512,.86,t*8.2,'apuro')
    k=sello(t,0); txt(cv,'Eran las',222,392,R.guion,116,NARANJA,k=k,rot=-6); txt(cv,'8:30',590,592,R.slab,250,CREMA,som=ROJO,d=12)
    tit(cv,t,1.75,'Y NADIE HABÍA CENADO.',752,118,CREMA,None)
def e_hambre(cv,t):
    cv.clear(skia.Color(*PAPEL)); cv.drawImage(R.vig['crema'],0,0); g=gol(t,4.5)*.05; x,y=540,1130
    cv.save(); cv.translate(x,y); cv.scale(1+g,1+g); cv.rotate(math.sin(t*34)*1.6*(1 if 5.<t<5.7 else 0))
    forma(cv,elip(0,0,330),ROJO,9,dx=9,dy=8); forma(cv,elip(0,0,296),CREMA,7); forma(cv,elip(0,0,196),CREMA,6)
    for e,p in ((-1,'t'),(1,'c')):
        X=e*430; brazo(cv,[(X,40),(X,300)],26,CARAMELO)
        if p=='t': [brazo(cv,[(X+j*30,-230),(X+j*30,-110),(X,-50),(X,50)],10,CARAMELO) for j in (-1,0,1)]
        else: forma(cv,P((X-22,50),(X-30,-220),(X+34,-260,X+30,50)),CARAMELO,8)
    q=skia.Path()
    for k in range(60): a=k*.33+t*5; d=6+k*1.7; (q.moveTo if not k else q.lineTo)(d*math.cos(a),d*math.sin(a))
    cv.drawPath(q,trazo(11,CAFE,0)); cv.restore()
    tit(cv,t,4.5,'EL ENEMIGO NO ERA',440,130,CAFE,None); tit(cv,t,5.75,'EL HAMBRE.',680,205,ROJO,CAFE)
    z=tr(t,6.0,6.2)
    if z>0: cv.drawPath(P((130,640),(130+820*z,640-80*z),cierra=False),trazo(26,CAFE,3))
def e_reloj(cv,t):
    cv.clear(skia.Color(*ROJO)); rayos(cv,540,1060,ROJO2,14,t*.22); cv.drawImage(R.vig['rojo'],0,0); en=out((t-6.42)/.25); h=8.5
    if t>8.: h=8.5+(t-8.)*3.1
    r=1. if t>8. else 0.; k=lerp(2.1,1.,en)*(1+.05*gol(t,6.67)); y=1060
    x=lerp(540,460,sm((t-8.)/.3)); y=lerp(1100,1080,sm((t-8.)/.3)); reloj(cv,x,y,k*lerp(1.12,.9,sm((t-8.)/.3)),t,h,r)
    if t<8.: tit(cv,t,6.5,'ERA EL RELOJ.',560,240,CREMA,CAFE)
    else:
        tit(cv,t,8.,'UNA OLLA PIDE',430,130,CREMA,None); tit(cv,t,9.5,'HORAS.',640,205,CREMA,CAFE,rot=-3)
        u=out((t-8.05)/.25); cv.drawPath(caja(-10,1560,1100,400),pin(CAFE)); olla(cv,800,1572+260*(1-u)-10*abs(gol(t,8.3)),1.12)
def tienda(cv,t,ab=1.,x0=0):
    """Fachada: toldo, estantes y mostrador."""
    forma(cv,caja(90,760,900,800),CAFE,10); 
    r=np.random.default_rng(12)
    for f in range(3):
        y=960+f*150; cv.drawRect(skia.Rect.MakeXYWH(110,y,860,12),pin(CARAMELO)); x=130
        while x<930:
            w=int(r.integers(34,62)); h=int(r.integers(56,104)); c=(ROJO,CREMA,NARANJA,CARAMELO)[int(r.integers(4))]
            if r.random()<.5: cv.drawPath(caja(x,y-h,w,h,6),pin(c)); cv.drawRect(skia.Rect.MakeXYWH(x,y-h*.62,w,h*.3),pin(CREMA if c!=CREMA else ROJO))
            else: cv.drawPath(caja(x+4,y-h*.7,w-8,h*.7,10),pin(c)); cv.drawRect(skia.Rect.MakeXYWH(x+w/2-6,y-h,12,h*.34),pin(c))
            x+=w+int(r.integers(10,22))
def toldo(cv,ab):
    h=112*ab; n=9; w=960/n
    for k in range(n):
        x=60+k*w; c=ROJO if k%2==0 else CREMA; p=skia.Path(); p.moveTo(x+(540-x)*.05,720); p.lineTo(x+w+(540-x-w)*.05,720); p.lineTo(x+w,720+h); p.arcTo(skia.Rect.MakeXYWH(x,720+h-w/2*ab,w,w*ab),0,180,False); p.close(); forma(cv,p,c,8,dx=3,dy=3)
def mostrador(cv,y=1330):
    forma(cv,caja(60,y+46,960,300),CARAMELO,10)
    for k in range(1,8): cv.drawLine(60+k*120,y+60,60+k*120,y+340,trazo(5))
    forma(cv,caja(36,y,1008,54,10),NARANJA,10)
def e_vecino(cv,t):
    cv.clear(skia.Color(*PAPEL)); rayos(cv,540,1100,NARANJA,16,t*.05,a=.55); cv.drawImage(R.vig['crema'],0,0); cv.drawPath(caja(-10,1600,1100,400),pin(CAFE))
    tienda(cv,t); s=sm((t-10.5)/.3); sale=back((t-12.5)/.35); dj=t>=14.
    if t>12.5: tendero(cv,lerp(540,330,sm((t-14.)/.25)),1334+430*(1-sale),1.04,t,saluda=0. if dj else sale,animo='feliz' if not dj else 'bien',deja=out((t-14.1)/.3) if dj else 0.)
    if t>14.5: forma(cv,estallido(722,1100,296+14*math.sin(t*14),348,18,t*.25),ROJO,0)
    mostrador(cv); toldo(cv,out((t-10.55)/.5))
    if t<14.: tit(cv,t,10.6,'FUE CON QUIEN SÍ SABE:',420,118,CAFE,None); tit(cv,t,12.6,'SU VECINO.',668,215,ROJO,CAFE)
    else:
        u=tr(t,14.25,14.5); y=1364-520*(1-u*u); q=.10*gol(t,14.5,4,7) if t>14.5 else 0
        if t>14.25:
            img(cv,R.bolsa,716,y,.93,ay=1.,kx=1+q,ky=1-q)
        yb=lerp(505,660,sm((t-15.2)/.16)); g=P((70,320),(1010,320),(1010,yb),(430,yb),(372,yb+92),(356,yb),(70,yb)); k=sello(t,14.0); cv.save(); cv.translate(540,490); cv.scale(k,k); cv.translate(-540,-490); forma(cv,g,CREMA,9,dx=10,dy=10); cv.restore()
        tit(cv,t,14.05,'LLÉVATE ESTOS.',470,140,CAFE,None,w=860); tit(cv,t,15.3,'YA ESTÁN COCIDOS.',632,128,ROJO,None,w=860)
        if t>16.35: k=sello(t,16.35); cv.save(); cv.translate(540,1500); cv.rotate(-3); cv.scale(k,k); forma(cv,P((-400,-62),(400,-62),(362,0),(400,62),(-400,62),(-362,0)),ROJO,8); txt(cv,'Nomás los calientas',0,28,R.guion,92,CREMA); cv.restore()
def letrero(cv,t,t0,t1):
    h=lerp(188,356,sm((t-t1+.08)/.16)); g=caja(60,310,960,h,18); k=sello(t,t0); cv.save(); cv.translate(540,490); cv.scale(k,k); cv.translate(-540,-490); forma(cv,g,CREMA,9,dx=10,dy=10); cv.restore()
def humo(cv,t,x,y,n=3,c=CREMA):
    for j in range(n):
        p=skia.Path()
        for k in range(26):
            v=k/25; X=x+(j-(n-1)/2)*120+34*math.sin(v*6+t*3.4+j*1.9)*(.3+v); Y=y-v*330; (p.moveTo if not k else p.lineTo)(X,Y)
        cv.drawPath(p,trazo(22,CAFE,0)); cv.drawPath(p,trazo(11,c,0))
def e_olla(cv,t):
    z=1+.05*tr(t,17.75,20.9); img(cv,R.olla,540,985,z); humo(cv,t,560,1010)
    letrero(cv,t,17.75,19.7)
    tit(cv,t,17.9,'A LA OLLA,',462,136,CAFE,None,w=880); tit(cv,t,19.7,'Y A LA MESA.',632,142,ROJO,None,w=880)
PL=[(290,915),(790,915),(290,1360),(790,1360)]
def e_mesa(cv,t):
    cv.clear(skia.Color(*CREMA)); c=108
    for k in range(-1,11):
        if k%2: cv.drawRect(skia.Rect.MakeXYWH(k*c,0,c,H),pin(ROJO,.42))
    for k in range(-1,19):
        if k%2: cv.drawRect(skia.Rect.MakeXYWH(0,k*c,W,c),pin(ROJO,.42))
    come=tr(t,22.45,23.6); r=np.random.default_rng(5)
    for j,(x,y) in enumerate(PL):
        u=out((t-20.95-j*.09)/.22); 
        if t<20.95+j*.09: r.uniform(size=4*88); continue
        s=lerp(1.5,1.,u); vib=gol(t,23.9+j*.05,5,7)*4; cv.save(); cv.translate(x,y); cv.scale(s,s); cv.rotate(vib)
        cv.drawPath(elip(12,14,205),pin(CAFE)); forma(cv,elip(0,0,200),CREMA,8,dx=0,dy=0); cv.drawPath(elip(0,0,176),trazo(9,ROJO,1.)); forma(cv,elip(0,0,136),CREMA,6,dx=0,dy=0)
        cv.drawPath(elip(0,0,max(1,150*(1-come)**.5)),pin(CARAMELO if come<1 else CREMA))
        for m in range(88):
            q,d,g,o=r.uniform(size=4)
            if (m+1)/88>come: frijol(cv,128*d**.5*math.cos(q*6.283),128*d**.5*math.sin(q*6.283),1.35,g*180,CARAMELO if o<.6 else NARANJA)
        if t>23.88: 
            for e in (-1,1): cv.drawPath(P((e*40-18,-22),(e*40,-46,e*40+18,-22),cierra=False),trazo(10,CAFE,0))
            cv.drawPath(P((-62,18),(0,92,62,18),cierra=False),trazo(12,ROJO,0))
        cv.restore()
        if 21.9<t<24.:                                     # manos con cuchara desde las orillas
            e=-1 if x<540 else 1; v=out((t-21.95-j*.06)/.3)*(1-sm((t-23.55)/.35)); w=math.sin(t*13+j*1.7); X=lerp(540+e*760,x+e*150,v)+w*24; Y=y+26+w*14
            brazo(cv,[(X+e*420,Y+130),(X+e*70,Y+20)],66,(ROJO,NARANJA,CARAMELO,CAFE)[j]); brazo(cv,[(X,Y),(X-e*92,Y-22)],12,CARAMELO); forma(cv,elip(X-e*112,Y-26,34,24),CARAMELO,7); forma(cv,elip(X+e*20,Y+8,46,38),PIEL,8)
    letrero(cv,t,20.9,22.05)
    if t<23.1: tit(cv,t,21.0,'LLEGARON',458,130,CAFE,None,w=880); tit(cv,t,22.05,'LLENOS.',636,150,ROJO,None,w=880)
    else: tit(cv,t,23.1,'REGRESARON',444,118,CAFE,None,w=880); tit(cv,t,23.9,'VACÍOS.',638,144,ROJO,None,w=880)
def e_salida(cv,t):
    cv.clear(skia.Color(*PAPEL)); rayos(cv,220,1200,NARANJA,16,t*.05,a=.55); cv.drawImage(R.vig['crema'],0,0); cv.drawPath(caja(-10,1560,1100,400),pin(CAFE))
    cv.save(); cv.translate(lerp(-120,-440,tr(t,25.0,28.4)),330); cv.scale(.79,.79); tienda(cv,t); tendero(cv,700,1330,1.12,t,saluda=1.,animo='feliz'); mostrador(cv); toldo(cv,1.); cv.restore()
    clienta(cv,lerp(600,716,tr(t,25.0,28.4)),1572,1.04,t*6.3,'feliz',bolsa=True)
    tit(cv,t,25.0,'LLEGÓ CON PRISA.',452,140,CAFE,None); tit(cv,t,26.25,'SE FUE CON LA',586,110,ROJO,None); tit(cv,t,27.2,'CENA RESUELTA.',742,150,ROJO,CAFE)
def e_cierre(cv,t,post=False):
    if not post: cv.clear(skia.Color(*PAPEL)); rayos(cv,540,1040,NARANJA,18,.0,a=.6); cv.drawImage(R.vig['crema'],0,0)
    cv.drawRect(skia.Rect.MakeXYWH(-400,1560,1900,500),pin(CAFE)); cv.drawRect(skia.Rect.MakeXYWH(-400,1552,1900,12),pin(ROJO))
    tit(cv,t,28.3,'TU CENA,',446,170,CAFE,None); tit(cv,t,28.55,'RESUELTA.',672,205,ROJO,CAFE)
    u=out((t-28.3)/.3); bx=lerp(-620,540,u); by=1392; q=.08*gol(t,29.1,4,7) if t>=29.1 else 0
    img(cv,R.cb,bx,by,ay=1.)
    if t>28.75: v=tr(t,28.8,29.1); img(cv,R.bolsa,540,lerp(600,1190,v*v),.86,ay=1.,kx=1+q,ky=1-q)
    img(cv,R.cf,bx,by,ay=1.)
    k=sello(t,29.5)
    if k:
        cv.save(); cv.translate(890,850); cv.rotate(11); cv.scale(k,k); forma(cv,estallido(0,0,122,146,20),ROJO,6); cv.drawPath(elip(0,0,106),trazo(4,CREMA,0)); txt(cv,'Frijoles',0,-18,R.guion,60,CREMA); txt(cv,'La Olla AM',0,20,R.t7,34,CREMA); txt(cv,'Recién cocidos',0,52,R.t7,25,CREMA); cv.restore()
    k=sello(t,30.1)
    if k:
        cv.save(); cv.translate(540,1462); cv.scale(k,k); f=caja(-270,-58,540,116,58); cv.save(); cv.translate(7,8); cv.drawPath(f,pin(CAFE)); cv.restore(); cv.drawPath(f,pin(ROJO)); cv.drawPath(caja(-258,-46,516,92,46),trazo(3,CREMA,0)); w=ancho('Manda tu lista',R.t7,58); txt(cv,'Manda tu lista',-34,20,R.t7,58,CREMA)
        x=-34+w/2+22; cv.drawPath(P((x,0),(x+44,0),cierra=False),trazo(7,CREMA,0)); cv.drawPath(P((x+27,-17),(x+45,0),(x+27,17),cierra=False),trazo(7,CREMA,0)); cv.restore()
    a=tr(t,29.7,30.)
    if a: txt(cv,TEL,540,1654,R.t7,78,CREMA,a=a); txt(cv,DIR,540,1708,R.t6,37,CREMA,a=a); txt(cv,HORA,540,1756,R.t6,37,CREMA,a=a)
ESC=[(0,e_noche),(4.5,e_hambre),(6.42,e_reloj),(10.4,e_vecino),(17.75,e_olla),(20.9,e_mesa),(25.,e_salida),(28.25,e_cierre)]
def dibuja(t):
    abre(); R.sem=int(round(t*12))%4+1; s=skia.Surface(np.zeros((H,W,4),np.uint8)) if 0 else skia.Surface(W,H)
    with s as cv:
        [f for a,f in ESC if t>=a-1e-6][-1](cv,t)
        for c in (10.4,25.0):                               # cierre de iris, como caricatura antigua
            d=t-c
            if -.34<d<.34: r=1180*(abs(d)/.34)**1.3; p=skia.Path(); p.setFillType(skia.PathFillType.kEvenOdd); p.addRect(skia.Rect.MakeWH(W,H)); p.addCircle(540,1050,r); cv.drawPath(p,pin(CAFE))
        cv.drawPath(caja(22,22,W-44,H-44,26),trazo(5,CREMA if t<4.5 or 6.42<=t<10.4 else CAFE,0)); logo(cv)
    a=s.toarray(colorType=skia.kRGB_888x_ColorType)[...,:3].astype(np.float32); m=R.gasto[int(round(t*12))//3%3 if t<31 else 0]
    if t>=28.25: m=m.copy(); m[1390:1790]=0                  # el boton y los datos de contacto salen limpios
    a+=(np.array(PAPEL,np.float32)-a)*m; a*=R.papel*R.marco; return np.clip(a,0,255).round().astype(np.uint8)
def post45():
    abre(); R.sem=2; h=1350; s=skia.Surface(W,h)
    with s as cv:
        cv.clear(skia.Color(*PAPEL)); rayos(cv,540,760,NARANJA,18,.0,a=.6); cv.drawImage(R.vig['crema'],0,-285)
        cv.save(); cv.translate(540*(1-.78),-68); cv.scale(.78,.78); e_cierre(cv,32.,True); logo(cv); cv.restore(); cv.drawPath(caja(22,22,W-44,h-44,26),trazo(5,CAFE,0))
    a=s.toarray(colorType=skia.kRGB_888x_ColorType)[...,:3].astype(np.float32); m=R.gasto[1][:h].copy(); m[1010:]=0; m[20:150]=0; a+=(np.array(PAPEL,np.float32)-a)*m; a*=R.papel[:h]*cv2.resize(R.marco[...,0],(W,h))[...,None]; return np.clip(a,0,255).round().astype(np.uint8)
def cuadro(i): return dibuja((i//2)*2/FPS).tobytes()
if __name__=='__main__':
    m=sys.argv[1]
    if m=='cuadros':
        ts=[float(x) for x in sys.argv[2:]]
        with Pool(4) as p: f=[cv2.resize(np.frombuffer(b,np.uint8).reshape(H,W,3)[...,::-1],(405,720),interpolation=cv2.INTER_AREA) for b in p.map(cuadro,[round(t*FPS) for t in ts],1)]
        n=6; f+=[np.full_like(f[0],128)]*(-len(f)%n); cv2.imwrite('hoja.png',np.vstack([np.hstack(f[k:k+n]) for k in range(0,len(f),n)]))
    elif m=='post': cv2.imwrite(sys.argv[2],post45()[...,::-1])
    elif m=='uno': cv2.imwrite(sys.argv[3],dibuja(float(sys.argv[2]))[...,::-1])
    else:
        N=int(DUR*FPS); e=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','21','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart','mudo.mp4'],stdin=subprocess.PIPE)
        with Pool(4) as p:
            for b in p.imap(cuadro,range(0,N,2),4): e.stdin.write(b); e.stdin.write(b)
        e.stdin.close(); print('ffmpeg',e.wait())
