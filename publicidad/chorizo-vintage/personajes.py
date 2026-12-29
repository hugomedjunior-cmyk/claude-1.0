"""Personajes nuevos: La Cobija (ruda), El Chorizo (tecnico), cama, sarten, aroma con mano y ring."""
from motor import *
import motor
CHO,CHO2,MANTA,MANTA2=(186,64,34),(138,40,20),(128,66,40),(98,48,28)
def fondo_lucha(cv,arriba,medio,abajo):
    """Degradado de cartel de lucha: varias tintas corridas en la misma pasada."""
    p=skia.Paint(Shader=skia.GradientShader.MakeLinear(points=[skia.Point(0,0),skia.Point(0,H)],colors=[skia.Color(*arriba),skia.Color(*medio),skia.Color(*abajo)],positions=[0,.52,1])); cv.drawRect(skia.Rect.MakeWH(W,H),p)
def estrella(x,y,r,giro=-math.pi/2,q=.44): return P(*[(x+(r if k%2==0 else r*q)*math.cos(giro+math.pi*k/5),y+(r if k%2==0 else r*q)*math.sin(giro+math.pi*k/5)) for k in range(10)])
def tigre(cv,x,y,s,t,animo='malo',mira=0.):
    cv.save(); cv.translate(x,y); cv.scale(s,s)
    for e in (-1,1): forma(cv,elip(e*122,-124,54),NARANJA,9,dx=0,dy=0); cv.drawPath(elip(e*124,-122,27),pin(CAFE))
    forma(cv,P((-162,-40),(-172,-158,0,-164),(172,-158,162,-40),(204,40,168,72),(186,96,140,112),(132,146,92,146),(0,196,-92,146),(-132,146,-140,112),(-186,96,-168,72),(-204,40,-162,-40)),NARANJA,10,dx=4,dy=4)
    for e in (-1,1):                                            # rayas y mechones claros
        cv.drawPath(P((e*166,14),(e*150,48,e*96,40),(e*150,66,e*168,62)),pin(CAFE)); cv.drawPath(P((e*150,96),(e*128,96,e*92,78),(e*122,112,e*138,110)),pin(CAFE)); cv.drawPath(P((e*156,-62),(e*128,-50,e*110,-24),(e*140,-40,e*164,-34)),pin(CAFE))
        cv.drawPath(P((e*60,-156),(e*46,-128,e*22,-112),(e*44,-140,e*36,-162)),pin(CAFE))
        cv.drawPath(elip(e*72,-34,56,50),pin(CREMA))
    cv.drawPath(P((-12,-164),(0,-96),(12,-164)),pin(CAFE)); cv.drawPath(P((-16,-84),(0,-46),(16,-84)),pin(CAFE))
    abre=animo in('malo','ruge','susto')
    if abre:
        h={'malo':46,'ruge':78,'susto':54}[animo]; forma(cv,P((-74,84),(0,104,74,84),(66,100+h,0,104+h),(-66,100+h,-74,84)),CAFE,7,dx=0,dy=0); cv.drawPath(elip(0,96+h,34,14),pin(ROJO))
        if animo!='susto':
            for e in (-1,1): cv.drawPath(P((e*56,86),(e*46,128),(e*30,92)),pin(CREMA)); cv.drawPath(P((e*44,100+h-6),(e*36,72+h),(e*24,102+h)),pin(CREMA))
    forma(cv,P((0,40),(-10,30,-60,34),(-104,48,-86,86),(-60,112,0,86),(60,112,86,86),(104,48,60,34),(10,30,0,40)),CREMA,7,dx=0,dy=0)
    for e in (-1,1):
        for k in range(3): cv.drawCircle(e*(44+k*14),62+(k%2)*14,4,pin(CAFE))
        for k in range(2): cv.drawLine(e*92,66+k*18,e*188,50+k*36,trazo(5,CAFE,0))
    forma(cv,P((-36,16),(0,6,36,16),(24,46,0,52),(-24,46,-36,16)),ROJO,7,dx=0,dy=0)
    if animo=='duerme':
        for e in (-1,1): cv.drawPath(P((e*72-38,-34),(e*72,-6,e*72+38,-34),cierra=False),trazo(11,CAFE,0))
    elif animo=='feliz':
        for e in (-1,1): cv.drawPath(P((e*72-36,-20),(e*72,-62,e*72+36,-20),cierra=False),trazo(12,CAFE,0))
        forma(cv,P((-58,92),(0,112,58,92),(46,156,0,158),(-46,156,-58,92)),CAFE,6,dx=0,dy=0); cv.drawPath(elip(0,140,26,12),pin(ROJO))
    elif animo=='ko':
        for e in (-1,1):
            for d in (-1,1): cv.drawLine(e*72-26,-34-26*d,e*72+26,-34+26*d,trazo(13,CAFE,0))
        forma(cv,P((10,92),(16,150,40,150),(64,150,56,88)),ROJO,6,dx=0,dy=0)
    else:
        for e in (-1,1):
            r=(38,42) if animo=='susto' else (34,30); cv.drawPath(elip(e*72,-34,*r),pin((255,255,250))); cv.drawPath(elip(e*72,-34,*r),trazo(6,CAFE,0)); cv.drawCircle(e*72+mira*16,-30,10 if animo=='susto' else 15,pin(CAFE))
            if animo!='susto': cv.drawPath(P((e*18,-52),(e*118,-104),(e*124,-74),(e*24,-28)),pin(CAFE))
            else: cv.drawPath(P((e*36,-104),(e*72,-122,e*112,-96),cierra=False),trazo(10,CAFE,0))
    cv.restore()
def cobija(cv,x,y,s,t,animo='malo',brazos=1.,mira=0.,manta=MANTA):
    """De pie: el piso es y. Las puntas de arriba son sus punos."""
    q=math.sin(t*4.2)*8; cv.save(); cv.translate(x,y); cv.scale(s,s)
    for e in (-1,1): forma(cv,P((e*70,-60),(e*66,-6),(e*170,-6),(e*176,-36,e*130,-60)),MANTA2,8,dx=0,dy=0)
    for e in (-1,1):
        a=[(e*226,-560),(e*(352+q*e),-520-40*brazos),(e*(350+q),-660-90*brazos+q*2)]; brazo(cv,a,78,manta); X,Y=a[-1]; cv.drawPath(P((X-54,Y+42),(X+54,Y+42),cierra=False),trazo(38,CAFE,0)); cv.drawPath(P((X-52,Y+42),(X+52,Y+42),cierra=False),trazo(24,CREMA,0)); forma(cv,elip(X,Y-20,66,60),manta,10,dx=0,dy=0)
        for k in range(3): cv.drawLine(X-26+k*26,Y-62,X-26+k*26,Y-26,trazo(7,CAFE,0))
    w=[(-270,-610),(0,-664+q*.5,270,-610),(296,-430+q,268,-300),(256,-150,284,-52)]
    n=6; x0=284
    for k in range(n): a=x0-(k+1)*568/n; w.append(((a+x0-k*568/n)/2,-14 if k%2 else -76,a,-52))
    w+=[(-256,-150,-268,-300),(-296,-430-q,-270,-610)]
    b=P(*w); forma(cv,b,manta,11,dx=6,dy=6)
    cv.save(); cv.clipPath(b,True)
    for g,c in ((74,CAFE),(60,CREMA),(18,ROJO)): cv.drawPath(b,trazo(g,c,0))
    r=np.random.default_rng(2)
    for k in range(9): u,v=r.uniform(-190,190),r.uniform(-560,-110); cv.drawPath(estrella(u,v,16),pin(CARAMELO,.55))
    cv.restore(); cv.drawPath(b,trazo(11)); tigre(cv,0,-372+q*.4,1.14,t,animo,mira); cv.restore()
def chorizo(cv,x,y,s,t,pose='jarras',cinto=False,capa=True,busto=False,animo='firme'):
    q=math.sin(t*5.)*6; cv.save(); cv.translate(x,y); cv.scale(s,s)
    if capa:
        o=math.sin(t*6)*16; forma(cv,P((-84,-410),(-190,-300,-236+o,-60),(-160,-20,-120+o,-64),(-60,-10,0,-60),(60,-10,120+o,-64),(170,-20,236+o,-60),(190,-300,84,-410)),CREMA,9,dx=5,dy=5)
        cv.drawPath(P((-206+o,-96),(-150,-62,-112+o,-100),(-56,-52,0,-98),(56,-52,112+o,-100),(160,-62,206+o,-96),cierra=False),trazo(16,ROJO,0))
    if not busto:
        for e in (-1,1):
            brazo(cv,[(e*44,-150),(e*60,-96),(e*62,-60)],46,CHO); forma(cv,P((e*34,-92),(e*92,-92),(e*92,-34),(e*128,-20,e*124,0),(e*34,0)),CREMA,8,dx=0,dy=0)
            for k in range(3): cv.drawLine(e*46,-78+k*18,e*80,-72+k*18,trazo(6,ROJO,0))
    # brazos de atras
    def mano(X,Y,ang=0): forma(cv,elip(X,Y,34,31),CHO,8,dx=0,dy=0)
    A={'jarras':[[(e*86,-350),(e*196,-300),(e*112,-206)] for e in(-1,1)],
       'triunfo':[[(e*86,-370),(e*186,-440-q),(e*170,-580-q*2)] for e in(-1,1)],
       'musculo':[[(e*86,-360),(e*210,-360),(e*200,-486+q*e)] for e in(-1,1)],
       'izq':[[(-86,-370),(-186,-440-q),(-176,-590-q)],[(86,-350),(196,-300),(112,-206)]]}[pose]
    for a in A:
        brazo(cv,a,44,CHO); X,Y=a[-1]; x2,y2=a[-2]; L=math.hypot(X-x2,Y-y2); ux,uy=(X-x2)/L,(Y-y2)/L; cv.drawLine(X-ux*44,Y-uy*44,X-ux*30,Y-uy*30,trazo(62,CAFE,0) if 0 else skia.Paint(Color=skia.Color(*CAFE),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=66)); cv.drawLine(X-ux*42,Y-uy*42,X-ux*32,Y-uy*32,skia.Paint(Color=skia.Color(*CREMA),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=58)); mano(X,Y)
    # cuerpo: un chorizo con sus nudos
    b=P((-108,-440),(-116,-576,0,-580),(116,-576,108,-440),(130,-290,106,-176),(94,-108,0,-106),(-94,-108,-106,-176),(-96,-300,-108,-440))
    forma(cv,P((-16,-570),(-46,-630,-22,-634),(0,-616),(22,-634),(46,-630,16,-570)),CHO,8,dx=0,dy=0); cv.drawPath(P((-26,-582),(0,-574,26,-582),cierra=False),trazo(12,CREMA,0))
    forma(cv,b,CHO,10,dx=5,dy=5); cv.save(); cv.clipPath(b,True)
    cv.drawPath(P((60,-590),(130,-590),(140,-90),(20,-90),(96,-200,84,-430)),pin(CHO2,.8))
    r=np.random.default_rng(11)
    for k in range(42): u,v=-96+(k%7)*32+(k//7%2)*16+r.uniform(-9,9),-372+(k//7)*32+r.uniform(-9,9); cv.save(); cv.translate(u,v); cv.rotate(r.uniform(0,180)); z=r.uniform(4,10); cv.drawOval(skia.Rect.MakeXYWH(-z*1.5,-z*.7,3*z,1.4*z),pin(CREMA if k%3 else NARANJA,.9)); cv.restore()
    # mascara
    m=P((-140,-600),(140,-600),(140,-404),(70,-392,48,-372),(20,-398,0,-364),(-20,-398,-48,-372),(-70,-392,-140,-404)); cv.drawPath(m,pin(CREMA)); cv.drawPath(m,trazo(9,CAFE,0))
    for e in (-1,1): cv.drawPath(P((e*16,-490),(e*30,-552,e*96,-566),(e*84,-540),(e*122,-530),(e*92,-508),(e*124,-484),(e*92,-476),(e*104,-446,e*60,-444),(e*14,-444,e*16,-490)),pin(ROJO))
    cv.drawPath(estrella(0,-540,22),pin(NARANJA)); cv.restore(); cv.drawPath(b,trazo(10))
    for e in (-1,1):
        g=P((e*24,-476),(e*40,-520,e*88,-512),(e*92,-470,e*58,-462),(e*34,-458,e*24,-476)); cv.drawPath(g,pin((255,255,250))); cv.drawPath(g,trazo(6,CAFE,0))
        if animo=='feliz': cv.drawPath(g,pin(ROJO)); cv.drawPath(P((e*56-26,-476),(e*56,-508,e*56+26,-476),cierra=False),trazo(9,CAFE,0))
        else: cv.drawCircle(e*54,-484,11,pin(CAFE))
    cv.drawPath(P((-42,-428),(0,-392,42,-428),(0,-416,-42,-428)),pin(CAFE)); cv.drawPath(P((-44,-430),(0,-392,44,-430),cierra=False),trazo(8,CAFE,0))
    if not busto:
        c=P((-106,-206),(0,-190,108,-206),(96,-104,40,-108),(0,-140),(-40,-108,-96,-104,-106,-206)) if 0 else P((-108,-214),(0,-196,110,-214),(104,-106,34,-104),(0,-138),(-34,-104),(-102,-106,-108,-214)); forma(cv,c,CREMA,8,dx=0,dy=0); cv.drawPath(P((-108,-206),(0,-188,110,-206),cierra=False),trazo(14,ROJO,0))
        if cinto: forma(cv,elip(0,-204,60,44),NARANJA,8,dx=0,dy=0); cv.drawPath(estrella(0,-204,30),pin(ROJO)); [forma(cv,elip(e*88,-210,24,22),NARANJA,7,dx=0,dy=0) for e in(-1,1)]
    if capa: cv.drawPath(P((-96,-398),(0,-348,96,-398),cierra=False),trazo(20,CAFE,0)); cv.drawPath(P((-96,-398),(0,-348,96,-398),cierra=False),trazo(9,ROJO,0)); forma(cv,elip(0,-368,20),NARANJA,6,dx=0,dy=0)
    cv.restore()
def pie(cv,x,y,s,rot):
    cv.save(); cv.translate(x,y); cv.rotate(rot); cv.scale(s,s); forma(cv,P((-28,34),(-44,-20,-40,-44),(0,-58,40,-44),(44,-20,28,34)),PIEL,8,dx=0,dy=0)
    for x_,y_,a_ in ((-31,-60,15),(-3,-66,12),(21,-62,11),(41,-52,10)): cv.drawPath(elip(x_,y_,a_+5),pin(CAFE)); cv.drawPath(elip(x_,y_,a_),pin(PIEL))
    cv.drawPath(elip(0,-34,34,16),pin(PIEL))
    cv.restore()
def cama_atras(cv):
    forma(cv,P((90,1180),(90,930),(300,850,475,850),(650,850,860,930),(860,1180)),CARAMELO,11)
    for k in range(1,6): cv.drawLine(90+k*128,1180,90+k*128,900 if k in(1,5) else 872,trazo(5))
    for e in (90,860): forma(cv,caja(e-24,900,48,690,14),CARAMELO,10); forma(cv,elip(e,890,34),NARANJA,9)
    for x in (230,475,720): forma(cv,caja(x-112,1060,224,130,46),CREMA,9)
def manta_cama(cv,t,animo,dx=0.,rot=0.,k=1.):
    b=math.sin(t*2.6)*11; cv.save(); cv.translate(dx,0); cv.translate(475,1350); cv.rotate(rot); cv.scale(k,1); cv.translate(-475,-1350)
    p=P((78,1560),(70,1300,96,1176),(150,1096-b,236,1100-b),(330,1104-b,356,1150),(400,1076-b*1.4,476,1076-b*1.4),(556,1076-b*1.4,600,1150),(630,1104-b,716,1100-b),(806,1096-b,856,1176),(884,1300,874,1560),(800,1534,742,1560),(680,1586,608,1560),(540,1534,475,1560),(410,1586,342,1560),(270,1534,208,1560),(140,1586,78,1560))
    forma(cv,p,MANTA,11,dx=6,dy=6); cv.save(); cv.clipPath(p,True)
    for g,c in ((80,CAFE),(66,CREMA),(20,ROJO)): cv.drawPath(p,trazo(g,c,0))
    r=np.random.default_rng(6)
    for _ in range(12): cv.drawPath(estrella(r.uniform(160,800),r.uniform(1190,1500),17),pin(CARAMELO,.6))
    cv.restore(); cv.drawPath(p,trazo(11)); tigre(cv,475,1300-b*.5,1.0,t,animo); cv.restore()
def buro(cv,t,suena=0.):
    forma(cv,caja(906,1330,150,250,8),CARAMELO,10); cv.drawLine(906,1440,1056,1440,trazo(6)); cv.drawCircle(981,1475,9,pin(CAFE)); forma(cv,caja(892,1312,178,26,6),NARANJA,8)
    cv.save(); cv.translate(981+math.sin(t*80)*4*suena,1238); reloj(cv,0,0,.225,t,9.0,0.); cv.restore()
def disco(cv,x,y,r,c=CHO):
    forma(cv,elip(x,y,r,r*.52),c,6,dx=0,dy=0); g=np.random.default_rng(int(abs(x*7)+50))
    for _ in range(7): a,d=g.uniform(0,6.3),g.uniform(0,.72)*r; cv.drawOval(skia.Rect.MakeXYWH(x+d*math.cos(a)-5,y+d*.5*math.sin(a)-2.5,10,5),pin(CREMA))
def sarten(cv,x,y,s,t):
    cv.save(); cv.translate(x,y); cv.scale(s,s)
    for k in range(7): h=70+26*math.sin(t*15+k*1.7); X=-186+k*62; forma(cv,P((X-26,236),(X-34,190,X,236-h),(X+34,190,X+26,236)),NARANJA if k%2 else ROJO,6,dx=0,dy=0)
    brazo(cv,[(330,6),(470,-20),(640,-60)],40,CAFE); cv.drawLine(400,-8,600,-50,trazo(10,CARAMELO,0))
    forma(cv,P((-350,0),(-330,120,-210,128),(210,128),(330,120,350,0)),(58,32,22),10,dx=0,dy=0); forma(cv,elip(0,0,352,112),(58,32,22),11,dx=0,dy=0); cv.drawPath(elip(0,6,314,92),pin((36,18,12)))
    for (u,v,r) in ((-150,4,1.),(70,-26,.92)):
        q=1+.02*math.sin(t*17+u); forma(cv,P((u-104*r,v),(u-110*r,v-44*r,u-30*r,v-46*r),(u+40*r,v-66*r,u+92*r,v-22*r),(u+128*r,v+14*r,u+50*r,v+42*r),(u-10*r,v+60*r,u-60*r,v+38*r),(u-108*r,v+34*r,u-104*r,v)),CREMA,7,dx=0,dy=0); forma(cv,elip(u,v-8,40*r*q,26*r*q),NARANJA,6,dx=0,dy=0); cv.drawOval(skia.Rect.MakeXYWH(u-20*r,v-24*r,18*r,8*r),pin(CREMA))
    for k,(u,v) in enumerate(((-260,-14),(-30,44),(200,20),(226,-34),(-20,-62),(140,58),(-210,52))): disco(cv,u,v+4*abs(math.sin(t*13+k*2)),42)
    cv.restore()
def bez(p,u): a,b,c,d=p; v=1-u; return tuple(v**3*a[i]+3*v*v*u*b[i]+3*v*u*u*c[i]+u**3*d[i] for i in(0,1))
def aroma(cv,p,t,av=1.,g=64,agarra=0.,rot=0.,onda=20):
    """Humo que camina por una curva y termina en una mano que llama."""
    pts=[]
    for k in range(41):
        u=k/40*av; x,y=bez(p,u); x2,y2=bez(p,min(1,u+.01)) if u<.99 else (x,y); x1,y1=bez(p,u-.01) if u>=.01 else (x,y); L=math.hypot(x2-x1,y2-y1) or 1; o=onda*math.sin(u*11-t*7)*min(1,6*u)*(1-.8*u); pts.append((x-(y2-y1)/L*o,y+(x2-x1)/L*o))
    q=skia.Path(); q.moveTo(*pts[0]); [q.lineTo(*z) for z in pts[1:]]
    cv.drawPath(q,trazo(g+20,CAFE,0)); cv.drawPath(q,trazo(g,CREMA,0)); cv.save(); cv.translate(-g*.2,g*.16); cv.drawPath(q,trazo(g*.16,NARANJA,0)); cv.restore()
    (x,y),(xa,ya)=pts[-1],pts[-5]; a=math.degrees(math.atan2(y-ya,x-xa)); cv.save(); cv.translate(x,y); cv.rotate(a+rot); cv.scale(g/64,g/64)
    def dedos(w,c):
        for k,(v,l) in enumerate(((-46,96),(-16,112),(16,108),(44,90))):
            f=agarra if agarra else (.5+.5*math.sin(t*9)) if k==0 else .1; brazo_(cv,[(52,v),(52+l*.62,v*1.08),(52+l*(1-.62*f),v*1.12+(52*f))],w,c)
        brazo_(cv,[(6,44),(16,92),(62,104+14*math.sin(t*9)*(1-agarra))],w,c)
    dedos(54,CAFE); cv.drawPath(elip(30,0,76,72),pin(CAFE)); dedos(34,CREMA); cv.drawPath(elip(30,0,66,62),pin(CREMA)); cv.restore()
def brazo_(cv,pts,g,c): cv.drawPath(P(*pts,cierra=False),trazo(g,c,0))
def ring(cv,t,y=1180):
    for e in (110,970): forma(cv,caja(e-26,y-330,52,360,12),CAFE,0); forma(cv,caja(e-38,y-300,76,70,14),NARANJA,8)
    for k,c in enumerate((ROJO,CREMA,ROJO)): Y=y-280+k*92; cv.drawPath(P((-20,Y-34),(110,Y,cierra_x(110),Y) if 0 else (110,Y),(540,Y+16+5*math.sin(t*9+k),970,Y),(1100,Y-34),cierra=False),trazo(26,CAFE,0)); cv.drawPath(P((-20,Y-34),(110,Y),(540,Y+16+5*math.sin(t*9+k),970,Y),(1100,Y-34),cierra=False),trazo(14,c,0))
    b=1742; forma(cv,P((-40,b),(90,y),(990,y),(1120,b)),CREMA,10,dx=0,dy=0); cv.drawRect(skia.Rect.MakeXYWH(-10,b,1100,300),pin(CAFE)); cv.drawRect(skia.Rect.MakeXYWH(-10,b,1100,20),pin(ROJO)); cv.drawLine(-10,b,1090,b,trazo(9,CAFE,0))
def cobija_ko(cv,x,y,s,t,golpe=0.):
    cv.save(); cv.translate(x,y); cv.scale(s*(1+golpe*.06),s*(1-golpe*.18)); p=P((-450,0),(-470,-60,-360,-92),(-300,-170,-170,-150),(-60,-196,60,-160),(190,-190,290,-120),(420,-110,452,-40),(470,10,380,8),(300,34,200,10),(90,36,0,12),(-110,38,-210,10),(-330,36,-450,0))
    forma(cv,p,MANTA,11,dx=5,dy=5); cv.save(); cv.clipPath(p,True)
    for g,c in ((66,CAFE),(52,CREMA),(16,ROJO)): cv.drawPath(p,trazo(g,c,0))
    cv.restore(); cv.drawPath(p,trazo(11)); cv.save(); cv.translate(196,-96); cv.rotate(14); cv.scale(1,.74); tigre(cv,0,0,.86,t,'ko'); cv.restore()
    for k in range(4): a=t*4.4+k*math.pi/2; cv.drawPath(estrella(196+190*math.cos(a),-262+34*math.sin(a),24),pin(NARANJA)); cv.drawPath(estrella(196+190*math.cos(a),-262+34*math.sin(a),24),trazo(5,CAFE,0))
    cv.restore()

def ristra(cv,x,y,n,t,s=1.,fase=0.):
    """Chorizos amarrados, colgados del toldo."""
    q=math.sin(t*1.7+fase)*3; cv.save(); cv.translate(x,y); cv.rotate(q); cv.scale(s,s); cv.drawLine(0,-60,0,6,trazo(7,CREMA,0))
    for k in range(n):
        Y=k*112; cv.save(); cv.translate(0,Y); cv.rotate((-9,8)[k%2]); b=P((-13,4),(-42,14,-40,56),(-40,104,-10,110),(10,110),(40,104,40,56),(42,14,13,4)); forma(cv,b,CHO,7,dx=3,dy=3)
        g=np.random.default_rng(k+int(x))
        for j in range(9): u,v=(j%3-1)*20+g.uniform(-5,5),30+(j//3)*24+g.uniform(-5,5); cv.drawOval(skia.Rect.MakeXYWH(u-6,v-3,12,6),pin(CREMA if j%2 else NARANJA))
        cv.restore(); cv.drawCircle(0,Y+2,10,pin(CREMA)); cv.drawCircle(0,Y+2,10,trazo(5,CAFE,0))
    cv.restore()
def silueta(cv,c): cv.saveLayer(None,skia.Paint(ColorFilter=skia.ColorFilters.Blend(skia.Color(*c),skia.BlendMode.kSrcIn)))
def almohadazo(cv,x,y,s,pelo,t,animo='feliz',ropa=CREMA): 
    cv.save(); cv.translate(x,y); cv.scale(s,s); forma(cv,P((-104,210),(-100,110,-40,96),(40,96),(100,110,104,210)),ropa,8,dx=0,dy=0); cabeza(cv,0,0,1.,pelo,animo,mira=.3); cv.restore()
