"""El Chorizo contra La Cobija. Cartel de lucha libre en movimiento, 1080x1920, 24 fps dibujado de dos en dos.
python3 film.py cuadros t1 t2.. | video | uno t archivo | cartel archivo.png | cartel916 archivo.png
Los precios se escriben en precios.json: en cuanto ya no diga [PRECIO], el video agrega solo la escena de la cartelera."""
from personajes import *
import json
PR=json.load(open('precios.json')); LISTO=all('[' not in a+b for a,b in PR['filas'])
TC=31.9; EX=4.5 if LISTO else 0.; DUR=35.5+EX
def e_cama(cv,t):
    cv.clear(skia.Color(*NARANJA)); [cv.drawRect(skia.Rect.MakeXYWH(k*120,0,60,H),pin((226,132,70))) for k in range(9)]; cv.drawImage(R.vig['naranja'],0,0); cv.drawPath(caja(-10,1580,1100,400),pin(CAFE)); cv.drawRect(skia.Rect.MakeXYWH(0,1566,W,16),pin(CARAMELO))
    s=1. if (t%1.1)<.62 and t<4.1 else 0.; cama_atras(cv); manta_cama(cv,t,'duerme')
    for k in range(3):
        for e in (-1,1): pie(cv,226+k*249+e*37,1532+4*math.sin(t*2.6+k),1.12,e*(12+7*math.sin(t*5+k*2+e)))
    buro(cv,t,s)
    if s:
        for a in (-62,-90,-118): q=math.radians(a); cv.drawLine(981+128*math.cos(q),1238+128*math.sin(q),981+166*math.cos(q),1238+166*math.sin(q),trazo(11,CAFE,0))
    for k in range(3):
        u=(t*.42+k/3)%1; txt(cv,'Z',560+u*250+20*math.sin(u*9),1010-u*170,R.slab,44+70*u,CREMA,som=CAFE,d=5,rot=14,a=1. if u<.85 else (1-u)/.15)
    txt(cv,'Domingo,',270,402,R.guion,130,CAFE,rot=-6,k=sello(t,-.1)); tit(cv,t,.75 if t>.5 else 9,'9:00',612,250,CREMA,CAFE,R.slab)
    tit(cv,t,2.25,'Y NADIE SE QUERÍA LEVANTAR.',760,118,CAFE,None)
def confeti(cv,t,t0,n=70):
    r=np.random.default_rng(21)
    for k in range(n):
        x,v,f,w=r.uniform(20,1060),r.uniform(380,760),r.uniform(0,6),r.uniform(12,24); y=-80-r.uniform(0,700)+v*(t-t0)*1.2; y=y%1900 if t-t0>1.2 else y
        cv.save(); cv.translate(x+26*math.sin(t*3+f),y); cv.rotate(t*200+f*60); cv.drawRect(skia.Rect.MakeXYWH(-w/2,-w*.28,w,w*.56),pin((ROJO,CREMA,CARAMELO,CAFE)[k%4])); cv.restore()
def nombre(cv,t,t0,s,y=700,c=ROJO,som=CAFE): tit(cv,t,t0,s,y,230,c,som,R.slab,w=950)
def e_ruda(cv,t):
    fondo_lucha(cv,CREMA,NARANJA,ROJO); rayos(cv,540,1200,CREMA,18,t*.05,a=.28); cv.drawImage(R.vig['crema'],0,0); cv.drawPath(caja(-10,1640,1100,400),pin(CAFE)); v=t>=6.72
    tit(cv,t,4.8,'EN ESTA ESQUINA,',448,132,CAFE,None)
    if not v: tit(cv,t,6.02,'LA RUDA:',640,190,CAFE,None)
    g=.07*gol(t,6.9,5,6) if v else 0; cv.save(); cv.translate(540,1656); cv.scale(1+g,1-g)
    if v: cv.save(); cv.clipRect(skia.Rect.MakeXYWH(-600,-1200,1200,1182)); cv.drawPath(estallido(0,-400,440+10*math.sin(t*16),560,20,t*.2),pin(CREMA,.75)); cv.restore()
    if not v: silueta(cv,CAFE)
    cobija(cv,0,0,1.04,t,'ruge' if v else 'malo',brazos=.5+.5*out((t-6.72)/.2) if v else .35); 
    if not v:
        cv.restore()
        for e in (-1,1): cv.drawPath(P((e*18,-452),(e*132,-506),(e*118,-440,e*70,-426),(e*30,-424,e*18,-452)),pin(CREMA))
    cv.restore()
    if v: nombre(cv,t,6.72,'LA COBIJA',668)
def e_ring(cv,t):
    cv.clear(skia.Color(*PAPEL)); rayos(cv,540,1200,NARANJA,16,t*.06,a=.5); cv.drawImage(R.vig['crema'],0,0); ring(cv,t,1250); f=t>=10.2; h=9.12; hb=11.55
    p=out((t-h)/.1)*(1-sm((t-h-.35)/.3)) if not f else out((t-hb)/.1)
    cobija(cv,664 if not f else 540,1700,.98 if not f else .98,t,'ruge' if (h<t<h+.8 or t>hb) else 'malo',brazos=.35+.85*p)
    if not f:
        tit(cv,t,8.4,'YA LE GANÓ AL',446,132,CAFE,None); tit(cv,t,h,'DESPERTADOR.',664,190,ROJO,CAFE)
        d=t-h
        if d<0: cv.save(); cv.translate(190+5*math.sin(t*60),1590); reloj(cv,0,0,.40,t,9.,0.); cv.restore()
        else:
            u=cl(d/.55); x,y,ro=190-10*u,1590-330*math.sin(math.pi*u)+20*u,-540*out(u,1.5)-85; cv.save(); cv.translate(x,y); cv.rotate(ro%360 if u<1 else -85); reloj(cv,0,0,.40,0,9.,0.); cv.restore()
            if d<.3: cv.drawPath(estallido(250,1400,80+200*d,150+420*d,12),pin(ROJO)); cv.drawPath(estallido(250,1400,40+120*d,90+260*d,12),pin(CREMA))
            if u>=1: 
                for k in range(3): a=t*5+k*2.1; cv.drawPath(estrella(180+120*math.cos(a),1430+24*math.sin(a),22),pin(ROJO))
    else:
        tit(cv,t,10.24,'Y LE GANÓ AL',446,132,CAFE,None); d=t-hb; k=sello(t,10.98)
        if k:
            for e in (-1,1):
                cv.save()
                if d>0: q=d*d; cv.translate(e*230*d,1500*q-160*d); cv.translate(540,640); cv.rotate(e*70*d); cv.translate(-540,-640)
                z=P((-50,440),(560,440),(520,560),(575,620),(515,720),(548,880),(-50,880)) if e<0 else P((1130,440),(560,440),(520,560),(575,620),(515,720),(548,880),(1130,880))
                if d>0: cv.clipPath(z,True)
                elif e>0: cv.restore(); continue
                cv.translate(540,610); cv.scale(k,k); cv.translate(-540,-610); forma(cv,P((84,510),(996,510),(996,716),(300,716),(236,800),(206,716),(84,716)),ROJO,10,dx=9,dy=9); txt(cv,'YA LEVÁNTENSE',540,672,R.anton,ajusta('YA LEVÁNTENSE',R.anton,134,800),CREMA); cv.restore()
            if 0<d<.25: cv.drawPath(estallido(540,690,110+260*d,190+420*d,14),pin(CREMA)); cv.drawPath(estallido(540,690,50+160*d,110+260*d,14),pin(NARANJA))
def e_refuerzo(cv,t):
    cv.clear(skia.Color(*PAPEL)); rayos(cv,540,1100,NARANJA,16,t*.05,a=.55); cv.drawImage(R.vig['crema'],0,0); cv.drawPath(caja(-10,1600,1100,400),pin(CAFE)); tienda(cv,t); c=15.05
    tendero(cv,lerp(540,350,sm((t-14.75)/.25)),1334,1.04,t,saluda=1. if t<14.75 else 0.,animo='feliz' if t<14.75 else 'bien',deja=out((t-14.85)/.25) if t>14.75 else 0.)
    for k,(x,n) in enumerate(((168,3),(912,3))): ristra(cv,x,905,n,t,1.,k*2.)
    if t>c: cv.drawPath(estallido(742,1120,262+10*math.sin(t*14),326,18,t*.25),pin(ROJO))
    mostrador(cv); toldo(cv,out((t-12.65)/.4))
    if t>c-.3: u=tr(t,c-.3,c); q=.12*gol(t,c,4,7) if t>c else 0; cv.save(); cv.clipRect(skia.Rect.MakeXYWH(0,868,W,1200)); cv.translate(742,1346-700*(1-u*u)); cv.scale(1+q,1-q); chorizo(cv,0,0,.72,t,'jarras'); cv.restore()
    tit(cv,t,13.1,'PIDIERON REFUERZOS',446,130,CAFE,None); tit(cv,t,14.2,'CON SU VECINO.',662,190,ROJO,CAFE)
def e_tecnico(cv,t):
    fondo_lucha(cv,CREMA,NARANJA,ROJO2); rayos(cv,540,1200,CREMA,18,-t*.05,a=.28); cv.drawImage(R.vig['crema'],0,0); cv.drawPath(caja(-10,1640,1100,400),pin(CAFE)); r=17.96; v=t>=r
    tit(cv,t,16.4,'Y EN ESTA OTRA',448,132,CAFE,None)
    if not v: tit(cv,t,17.05,'ESQUINA:',640,190,CAFE,None)
    if v: cv.save(); cv.clipRect(skia.Rect.MakeXYWH(0,0,W,1640)); cv.drawPath(estallido(540,1250,440+12*math.sin(t*16),560,20,t*.25),pin(CREMA,.85)); cv.restore()
    y=1660-900*(1-tr(t,16.42,16.72)**2); g=.07*gol(t,16.72,5,6)+.06*gol(t,r,5,6); cv.save(); cv.translate(540,y); cv.scale(1+g,1-g)
    if not v: silueta(cv,CAFE); chorizo(cv,0,0,1.32,t,'jarras'); cv.restore(); [cv.drawPath(P((e*30,-630),(e*56,-686,e*116,-676),(e*122,-620,e*76,-610),(e*44,-606,e*30,-630)),pin(CREMA)) for e in (-1,1)]
    else: chorizo(cv,0,0,1.32,t,'musculo' if t>18.3 else 'jarras')
    cv.restore()
    if v: nombre(cv,t,r,'EL CHORIZO',668)
def estufa(cv):
    cv.drawPath(caja(-10,1604,1100,400),pin(CAFE)); forma(cv,caja(60,1560,960,70,12),CARAMELO,10)
    for x in (300,470,640): cv.drawLine(x,1560,x,1528,trazo(16,CAFE,0))
    cv.drawLine(150,1530,790,1530,trazo(16,CAFE,0))
def e_aroma(cv,t):
    cv.clear(skia.Color(*PAPEL)); rayos(cv,470,1300,NARANJA,16,t*.05,a=.55); cv.drawImage(R.vig['crema'],0,0); estufa(cv); u=out((t-21.22)/.9,2)
    sarten(cv,470,1330+4*math.sin(t*26),1.1,t)
    if u>.03: aroma(cv,[(470,1290),(140,1010),(520,760),(842,972)],t,u,70)
    r=np.random.default_rng(int(t*12)); [cv.drawCircle(470+r.uniform(-300,300),1290-r.uniform(20,170),r.uniform(4,9),pin(NARANJA if k%2 else ROJO)) for k in range(9)]
    if t<21.3: w=12*math.sin(t*22); txt(cv,'Tssss…',520+w*.4,1010,R.guion,250,CAFE,rot=-7+w*.12,k=1+.03*math.sin(t*31),a=1-tr(t,21.15,21.3))
    tit(cv,t,19.94,'NO USÓ LLAVES.',446,132,CAFE,None); tit(cv,t,21.22,'USÓ EL AROMA.',662,190,ROJO,CAFE)
def e_jala(cv,t):
    cv.clear(skia.Color(*NARANJA)); [cv.drawRect(skia.Rect.MakeXYWH(k*120,0,60,H),pin((226,132,70))) for k in range(9)]; cv.drawImage(R.vig['naranja'],0,0); cv.drawPath(caja(-10,1580,1100,400),pin(CAFE)); cv.drawRect(skia.Rect.MakeXYWH(0,1566,W,16),pin(CARAMELO)); a=23.3; u=out((t-22.55)/.6,2); L=out((t-a)/.35)
    cama_atras(cv); buro(cv,t)
    for k,(p,c) in enumerate((('chongo',CREMA),('bigote',(236,200,170)),('corto',CREMA))): almohadazo(cv,230+k*245,1184-10*L-6*abs(math.sin(t*7+k))*(L>.9),.84,p,t,'feliz',c)
    forma(cv,P((84,1560),(84,1300),(280,1270,475,1294),(670,1270,866,1300),(866,1560)),CREMA,10); [cv.drawPath(P((210+k*250,1350),(200+k*250,1440,226+k*250,1520),cierra=False),trazo(6,CARAMELO,0)) for k in range(3)]
    if L<.01: manta_cama(cv,t,'duerme' if t<22.95 else 'susto')
    mx,my=lerp(700,590,L),lerp(1180,800,L); 
    if L>=.01: cobija(cv,lerp(475,470,L),lerp(1600,1078,L),lerp(1.,.52,L),t,'susto',brazos=.2)
    aroma(cv,[(1180,1640),(1120,1100),(1180,lerp(900,760,L)),(mx+lerp(0,140,L),my)],t,u,62,agarra=.9 if t>22.95 else 0.,onda=16)
    tit(cv,t,22.62,'Y LA COBIJA',446,132,CAFE,None); tit(cv,t,a,'SE LEVANTÓ.',660,200,CREMA,CAFE)
CT=(24.6,25.5,26.4)
def e_conteo(cv,t):
    n=sum(t>=c for c in CT); c=CT[max(0,n-1)]; g=gol(t,c,6,7)*(n>0)
    cv.clear(skia.Color(*(ROJO if n%2 else ROJO2))); rayos(cv,540,600,ROJO2 if n%2 else ROJO,16,n*.2); cv.drawImage(R.vig['rojo'],0,0); cv.save(); cv.translate(0,10*g); ring(cv,t,1250)
    chorizo(cv,330,1560-abs(g)*26,.98,t,('jarras','jarras','musculo','triunfo')[n],animo='feliz' if n==3 else 'firme'); cobija_ko(cv,560,1690,1.02,t,max(0,g)); cv.restore()
    if n:
        k=sello(t,c); cv.save(); cv.translate(740 if n<3 else 740,760); cv.scale(k,k); f=estallido(0,0,232+8*math.sin(t*18),300,18,n*.4); cv.save(); cv.translate(9,9); cv.drawPath(f,pin(CAFE)); cv.restore(); cv.drawPath(f,pin(CREMA)); txt(cv,str(n),0,122,R.slab,340,ROJO,som=CAFE,d=10); cv.restore()
        w=('UNO','DOS','TRES')[n-1]; txt(cv,w,270,560,R.slab,150,CREMA,som=CAFE,d=9,k=k,rot=-5)
def e_campeon(cv,t):
    fondo_lucha(cv,CREMA,NARANJA,ROJO); rayos(cv,540,1200,CREMA,18,t*.12,a=.45); cv.drawImage(R.vig['crema'],0,0); cv.drawPath(caja(-10,1640,1100,400),pin(CAFE)); confeti(cv,t,27.7)
    cv.save(); cv.clipRect(skia.Rect.MakeXYWH(0,0,W,1640)); cv.drawPath(estallido(540,1250,430+12*math.sin(t*16),540,20,t*.3),pin(ROJO)); cv.restore(); y=1660-60*abs(math.sin((t-27.7)*7))
    chorizo(cv,540,y,1.24,t,'triunfo',cinto=True,animo='feliz'); tit(cv,t,27.92,'GANÓ EL',440,130,CAFE,None); tit(cv,t,28.35,'DESAYUNO.',670,220,ROJO,CAFE)
def e_revancha(cv,t):
    cv.clear(skia.Color(*PAPEL)); rayos(cv,540,1200,NARANJA,16,t*.05,a=.55); cv.drawImage(R.vig['crema'],0,0); r=30.6; b=math.sin(t*13)*12*(t>r); u=out((t-r)/.2)
    cobija(cv,540,1530+b*.4,.78,t,'feliz',brazos=.1+.5*u)
    for e,p,c in ((-1,'chongo',ROJO),(1,'bigote',CREMA)):
        x=540+e*375; Y=1120+b*e*.6; cv.save(); cv.translate(x,Y); forma(cv,P((-116,330),(-112,120,-44,104),(44,104),(112,120,116,330)),c,9,dx=0,dy=0); cabeza(cv,0,0,1.1,p,'feliz',mira=-e*.6)
        q=[(e*86,170),(e*lerp(150,142,u),lerp(240,10,u)),(e*lerp(40,34,u),lerp(270,-168,u)+b)]; brazo(cv,q,40,c); X,Z=q[-1]; forma(cv,elip(X,Z,30),PIEL,7,dx=0,dy=0)
        if u>.3: cv.save(); cv.translate(X-e*20,Z-62); cv.rotate(e*10+b); forma(cv,elip(0,0,96,78),CREMA,8,dx=3,dy=3); cv.drawPath(elip(0,0,66,52),trazo(6,ROJO,0)); cv.restore()
        cv.restore()
    c=90; forma(cv,P((-40,1400),(1120,1400),(1120,2000),(-40,2000)),CREMA,10); cv.save(); cv.clipRect(skia.Rect.MakeXYWH(-40,1405,1200,600)); [cv.drawRect(skia.Rect.MakeXYWH(k*2*c,1400,c,600),pin(ROJO,.42)) for k in range(7)]; [cv.drawRect(skia.Rect.MakeXYWH(0,1400+k*2*c,W,c),pin(ROJO,.42)) for k in range(4)]; cv.restore()
    cv.save(); cv.translate(450,1500); cv.scale(.86,.86); forma(cv,P((-350,0),(-330,120,-210,128),(210,128),(330,120,350,0)),(58,32,22),10,dx=0,dy=0); brazo(cv,[(330,6),(470,-20),(640,-60)],40,CAFE); forma(cv,elip(0,0,352,112),(58,32,22),11,dx=0,dy=0); cv.drawPath(elip(0,6,314,92),pin((36,18,12)))
    [disco(cv,u_,v_,26) for u_,v_ in ((-130,20),(60,-20),(170,40))]; cv.restore()
    tit(cv,t,29.6,'Y TODOS PIDIERON',446,132,CAFE,None); tit(cv,t,r,'LA REVANCHA.',662,196,ROJO,CAFE)
def boton(cv,x,y,k=1.):
    cv.save(); cv.translate(x,y); cv.scale(k,k); f=caja(-270,-58,540,116,58); cv.save(); cv.translate(7,8); cv.drawPath(f,pin(CAFE)); cv.restore(); cv.drawPath(f,pin(ROJO)); cv.drawPath(caja(-258,-46,516,92,46),trazo(3,CREMA,0)); w=ancho('Manda tu lista',R.t7,58); txt(cv,'Manda tu lista',-34,20,R.t7,58,CREMA)
    x=-34+w/2+22; cv.drawPath(P((x,0),(x+44,0),cierra=False),trazo(7,CREMA,0)); cv.drawPath(P((x+27,-17),(x+45,0),(x+27,17),cierra=False),trazo(7,CREMA,0)); cv.restore()
def contacto(cv,y,a=1.): txt(cv,TEL,540,y,R.t7,78,CREMA,a=a); txt(cv,DIR,540,y+54,R.t6,37,CREMA,a=a); txt(cv,HORA,540,y+102,R.t6,37,CREMA,a=a)
def e_fin(cv,t):
    cv.clear(skia.Color(*PAPEL)); rayos(cv,540,1040,NARANJA,18,.0,a=.6); cv.drawImage(R.vig['crema'],0,0); cv.drawRect(skia.Rect.MakeXYWH(-400,1560,1900,500),pin(CAFE)); cv.drawRect(skia.Rect.MakeXYWH(-400,1552,1900,12),pin(ROJO))
    tit(cv,t,31.95,'TU DESAYUNO,',446,160,CAFE,None); tit(cv,t,32.3,'RESUELTO.',672,205,ROJO,CAFE)
    u=out((t-31.95)/.3); bx=lerp(-620,540,u); by=1392; q=.08*gol(t,32.85,4,7) if t>=32.85 else 0; img(cv,R.cb,bx,by,ay=1.)
    if t>32.55: v=tr(t,32.55,32.85); cv.save(); cv.clipRect(skia.Rect.MakeXYWH(0,0,W,1290)); cv.translate(530,lerp(2000,1352,back(v,1.4))); cv.scale(1-q,1+q); chorizo(cv,0,0,.95,min(t,34.2),'musculo',animo='feliz',capa=False); cv.restore()
    img(cv,R.cf,bx,by,ay=1.); k=sello(t,33.05)
    if k: cv.save(); cv.translate(890,852); cv.rotate(11); cv.scale(k,k); forma(cv,estallido(0,0,128,152,20),ROJO,6); cv.drawPath(elip(0,0,112),trazo(4,CREMA,0)); txt(cv,'Chorizo',0,-14,R.guion,66,CREMA); txt(cv,'para el',0,26,R.t7,33,CREMA); txt(cv,'desayuno',0,62,R.t7,36,CREMA); cv.restore()
    k=sello(t,33.35)
    if k: boton(cv,540,1462,k)
    a=tr(t,32.6,32.9)
    if a: contacto(cv,1654,a)
# ---- cartelera de precios
def filas(cv,x,y,w,h,paso,t=99.,t0=0.):
    n=len(PR['filas'])
    for k,(a,b) in enumerate(PR['filas']):
        s=sello(t,t0+k*.35)
        if not s: continue
        Y=y+k*paso; cv.save(); cv.translate(x+w/2,Y+h/2); cv.scale(s,s); cv.translate(-w/2,-h/2); forma(cv,caja(0,0,w,h,14),CREMA,8,dx=7,dy=7); cv.drawPath(caja(10,10,w-20,h-20,8),trazo(3,ROJO,0))
        if 1:
            z=ajusta(b,R.slab,h*.52,w*.40); wb=ancho(b,R.slab,z); txt(cv,b,w-34,h*.5+z*.35,R.slab,z,ROJO,al=1.); za=ajusta(a,R.t7,h*.36,w-wb-34-34-26); txt(cv,a,34,h*.5+za*.34,R.t7,za,CAFE,al=0.)
        cv.restore()
def e_precios(cv,t):
    fondo_lucha(cv,CREMA,NARANJA,ROJO); rayos(cv,540,1200,CREMA,18,.1,a=.3); cv.drawImage(R.vig['crema'],0,0); cv.drawPath(caja(-10,1640,1100,400),pin(CAFE)); d=t-TC
    tit(cv,d,.05,'CARTELERA DE',430,120,CAFE,None); tit(cv,d,.35,'CHORIZOS',640,220,ROJO,CAFE,R.slab,w=950); n=len(PR['filas']); p=min(190,620/n)
    filas(cv,80,730,920,p-26,p,d,.7); chorizo(cv,250,1660,.52,t,'triunfo',cinto=True,animo='feliz'); txt(cv,'Pídelos en el mostrador',690,1560,R.guion,74,CREMA)
def cartel(h=1350,vacia=False):
    rn=lambda alto_: min(204 if h>1400 else 156,(alto_-6)/len(PR['filas']))
    abre(); R.sem=2; alto=h>1400; s=skia.Surface(W,h); o=0 if alto else -104
    with s as cv:
        cv.save(); cv.scale(1,h/H); fondo_lucha(cv,CREMA,NARANJA,ROJO); cv.restore(); rayos(cv,540,h*.62,CREMA,18,.1,a=.3); cv.drawImage(R.vig['crema'],0,h/2-H/2)
        yb=1560 if alto else h-222; cv.drawRect(skia.Rect.MakeXYWH(-10,yb,1100,600),pin(CAFE)); cv.drawRect(skia.Rect.MakeXYWH(-10,yb-8,1100,12),pin(ROJO))
        t1,t2=(430,628) if alto else (290,462); txt(cv,'CARTELERA DE',540,t1,R.anton,112 if alto else 88,CAFE); z=ajusta('CHORIZOS',R.slab,230,940 if alto else 860); txt(cv,'CHORIZOS',540,t2,R.slab,z,ROJO,som=CAFE,d=9)
        if alto: chorizo(cv,232,1552,.94,.3,'triunfo',cinto=True,animo='feliz'); (None if vacia else filas(cv,440,740,580,rn(620)-36,rn(620))); boton(cv,730,1452,.98)
        else: chorizo(cv,204,1122,.74,.3,'triunfo',cinto=True,animo='feliz'); (None if vacia else filas(cv,384,528,646,rn(474)-22,rn(474))); boton(cv,700,1052,.86)
        contacto(cv,1654 if alto else h-140); cv.save(); cv.translate(0,o); logo(cv); cv.restore(); cv.drawPath(caja(22,22,W-44,h-44,26),trazo(5,CAFE,0))
    a=s.toarray(colorType=skia.kRGB_888x_ColorType)[...,:3].astype(np.float32); m=cv2.resize(R.gasto[1],(W,h))[...,None].copy(); m[:300 if alto else 190]=0; m[(700 if alto else 500):]=0
    a+=(np.array(PAPEL,np.float32)-a)*m; a*=R.papel[:h]*cv2.resize(R.marco[...,0],(W,h))[...,None]; return np.clip(a,0,255).round().astype(np.uint8)
def portada():
    abre(); R.sem=3; s=skia.Surface(W,H)
    with s as cv:
        fondo_lucha(cv,CREMA,NARANJA,ROJO); rayos(cv,540,1130,CREMA,20,.08,a=.4); cv.drawImage(R.vig['crema'],0,0); cv.drawRect(skia.Rect.MakeXYWH(-10,1560,1100,500),pin(CAFE)); cv.drawRect(skia.Rect.MakeXYWH(-10,1552,1100,12),pin(ROJO))
        z=ajusta('EL CHORIZO',R.slab,230,950); txt(cv,'EL CHORIZO',540,460,R.slab,z,ROJO,som=CAFE,d=9); z=ajusta('LA COBIJA',R.slab,230,800); txt(cv,'LA COBIJA',540,742,R.slab,z,CAFE); 
        cv.save(); cv.translate(540,556); cv.rotate(-5); forma(cv,P((-230,-50),(230,-50),(200,0),(230,50),(-230,50),(-200,0)),ROJO,8); txt(cv,'contra',0,24,R.guion,92,CREMA); cv.restore()
        cobija(cv,722,1546,.83,1.2,'ruge',brazos=.1,mira=-.8); chorizo(cv,292,1552,1.08,1.,'jarras')
        txt(cv,'Domingo, 9:00 de la mañana',540,1664,R.guion,96,CREMA); txt(cv,'Una sola caída, por el desayuno',540,1736,R.t7,46,NARANJA); logo(cv); cv.drawPath(caja(22,22,W-44,H-44,26),trazo(5,CAFE,0))
    a=s.toarray(colorType=skia.kRGB_888x_ColorType)[...,:3].astype(np.float32); a+=(np.array(PAPEL,np.float32)-a)*R.gasto[2]; a*=R.papel*R.marco; return np.clip(a,0,255).round().astype(np.uint8)
ESC=[(0,e_cama),(4.6,e_ruda),(8.25,e_ring),(12.6,e_refuerzo),(16.3,e_tecnico),(19.75,e_aroma),(22.55,e_jala),(24.5,e_conteo),(27.7,e_campeon),(29.5,e_revancha),(TC,e_fin)]
def dibuja(t):
    abre(); R.sem=int(round(t*12))%4+1; s=skia.Surface(W,H); px=TC<=t<TC+EX; tt=t if t<TC+EX else t-EX
    with s as cv:
        (e_precios if px else [f for a,f in ESC if tt>=a-1e-6][-1])(cv,tt)
        for c in (12.6,TC):
            d=t-c
            if -.34<d<.34: r=1180*(abs(d)/.34)**1.3; p=skia.Path(); p.setFillType(skia.PathFillType.kEvenOdd); p.addRect(skia.Rect.MakeWH(W,H)); p.addCircle(540,1050,r); cv.drawPath(p,pin(CAFE))
        cv.drawPath(caja(22,22,W-44,H-44,26),trazo(5,CREMA if 24.5<=t<27.7 else CAFE,0)); logo(cv)
    a=s.toarray(colorType=skia.kRGB_888x_ColorType)[...,:3].astype(np.float32); m=R.gasto[int(round(t*12))//3%3 if tt<34.4 else 0]
    if t>=TC: m=m.copy(); m[1390 if not px else 700:1790]=0
    a+=(np.array(PAPEL,np.float32)-a)*m; a*=R.papel*R.marco; return np.clip(a,0,255).round().astype(np.uint8)
def cuadro(i): return dibuja((i//2)*2/FPS).tobytes()
if __name__=='__main__':
    m=sys.argv[1]
    if m=='cuadros':
        ts=[float(x) for x in sys.argv[2:]]
        with Pool(4) as p: f=[cv2.resize(np.frombuffer(b,np.uint8).reshape(H,W,3)[...,::-1],(405,720),interpolation=cv2.INTER_AREA) for b in p.map(cuadro,[round(t*FPS) for t in ts],1)]
        n=6; f+=[np.full_like(f[0],128)]*(-len(f)%n); cv2.imwrite('hoja.png',np.vstack([np.hstack(f[k:k+n]) for k in range(0,len(f),n)]))
    elif m=='cartel': cv2.imwrite(sys.argv[2],cartel(1350)[...,::-1])
    elif m=='cartel916': cv2.imwrite(sys.argv[2],cartel(1920)[...,::-1])
    elif m=='portada': cv2.imwrite(sys.argv[2],portada()[...,::-1])
    elif m=='uno': cv2.imwrite(sys.argv[3],dibuja(float(sys.argv[2]))[...,::-1])
    else:
        N=int(DUR*FPS); e=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','21','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart','mudo.mp4'],stdin=subprocess.PIPE)
        with Pool(4) as p:
            for b in p.imap(cuadro,range(0,N,2),4): e.stdin.write(b); e.stdin.write(b)
        e.stdin.close(); print('ffmpeg',e.wait(),N)
