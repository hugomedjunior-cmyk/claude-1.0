"""Cafe de cafeteria, en tu casa. Bucle vertical 1080x1920, 12 s, 60 fps.
python3 film.py cuadros 0 1.2 3.4 ...   | python3 film.py video [t0 t1]"""
import sys, math, subprocess, numpy as np, cv2, skia
from multiprocessing import Pool
cv2.setNumThreads(1)
W,H,FPS,DUR=1080,1920,60,12.0
# ------- lo editable -------
PRECIO=dict(leche=34,cafe=26,hielo=44); TOTAL=sum(PRECIO.values())
TEL,DIR,HORA='614 188 7035','Mineral del Oro 4704, Col. Real de Minas','9:00 am - 9:00 pm'
CREMA,ROJO,CAFE,CARAMELO,NARANJA=(253,245,235),(217,35,35),(74,39,24),(183,124,80),(233,145,84)
PISO=1492; S=1.07; OY=PISO+6-920*S; XB,XC=330.,826.     # vaso: centro al preparar y al cerrar
# ------- curvas -------
def cl(x): return 0. if x<0 else 1. if x>1 else float(x)
def tr(t,a,b): return cl((t-a)/(b-a))
def sm(x): x=cl(x); return x*x*(3-2*x)
def out(x,n=3): return 1-(1-cl(x))**n
def inn(x,n=3): return cl(x)**n
def expo(x): x=cl(x); return 1. if x>=1 else (1-2**(-10*x))/(1-2**-10)
def back(x,s=1.7): x=cl(x)-1; return x*x*((s+1)*x+s)+1
def lerp(a,b,x): return a+(b-a)*x
def golpe(t,t0,f=9.,k=9.): d=t-t0; return 0. if d<0 else math.exp(-k*d)*math.cos(2*math.pi*f*d/2)
# ------- recursos -------
W0='recursos/'
def carga(p):
    a=cv2.imread(p,-1) if isinstance(p,str) else p
    if a.shape[2]==3: a=np.dstack([a,np.full(a.shape[:2],255,np.uint8)])
    f=a.astype(np.float32); f[...,:3]*=f[...,3:]/255; return skia.Image.fromarray(np.ascontiguousarray(np.round(f).astype(np.uint8)),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
def nump(a): return skia.Image.fromarray(np.ascontiguousarray(a),colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType,copy=True)
MIP=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
class R: pass
def boca(c,corte,al=13):
    """Frasco sin tapa: agrega la boca de vidrio con el cafe adentro."""
    b=np.zeros((c.shape[0]-corte+al,c.shape[1],4),np.uint8); b[al:]=c[corte:]; xs=np.where(b[al+2,:,3]>128)[0]; m=((int(xs[0])+int(xs[-1]))//2,al); e=((int(xs[-1])-int(xs[0]))//2-1,al-2)
    cv2.ellipse(b,m,e,0,0,360,(236,232,226,255),-1,cv2.LINE_AA); cv2.ellipse(b,m,(e[0]-7,e[1]-3),0,0,360,(20,33,58,255),-1,cv2.LINE_AA); return b
def abre():
    if hasattr(R,'ok'): return
    R.p={k:carga(W0+k+'.webp') for k in ('cafe','leche','hielo')}; R.cubo={k:carga(W0+f'cubo{k}.webp') for k in range(1,7)}
    c=cv2.imread(W0+'cafe.webp',-1); corte=119                       # el frasco se abre: la tapa es otra pieza
    R.p['tapa'],R.p['frasco']=carga(c[:corte].copy()),carga(boca(c,corte))
    R.v={k:carga(f'recursos/c_{k}.png') for k in ('popote','marca','tapa','frente','boton')}
    M='recursos/'; R.logo=carga(M+'logo-minisuper-am.png'); R.cb,R.cf=carga(M+'canasta-fondo.png'),carga(M+'canasta-frente.png')
    R.anton=skia.Typeface.MakeFromFile('recursos/Anton-Regular.ttf'); R.t6=skia.Typeface.MakeFromFile('recursos/is600.ttf'); R.t7=skia.Typeface.MakeFromFile('recursos/is700.ttf')
    R.sim=np.load('cafe11.npy',mmap_mode='r'); P=np.array([[0,251,241,227],[.07,244,226,201],[.2,226,192,150],[.4,182,127,78],[.62,126,72,37],[.85,76,38,17],[1,47,22,11]]); x=np.linspace(0,1,256)
    R.lut=np.stack([np.interp(x,P[:,0],P[:,k]) for k in (3,2,1)],-1).astype(np.uint8); R.ok=1
def pintura(c,a=1.,**k): return skia.Paint(Color=skia.Color(*c,int(255*cl(a))),AntiAlias=True,**k)
def img(cv,im,x,y,k=1.,rot=0.,ax=.5,ay=.5,a=1.,kx=1.,ky=1.):
    if a<=0: return
    cv.save(); cv.translate(x,y); cv.rotate(rot); cv.scale(k*kx,k*ky); cv.drawImage(im,-ax*im.width(),-ay*im.height(),MIP,skia.Paint(AntiAlias=True,Alphaf=cl(a))); cv.restore()
def sombra(cv,x,w,a=.35,y=PISO+3): cv.drawOval(skia.Rect.MakeXYWH(x-w/2,y-9,w,18),pintura((20,8,3),a,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,8)))
def fuente(tf,t): f=skia.Font(tf,t); f.setEdging(skia.Font.Edging.kAntiAlias); f.setSubpixel(True); return f
def ancho(s,tf,t): return fuente(tf,t).measureText(s)
def texto(cv,s,x,y,tf,t,c,a=1.,al=0.):
    f=fuente(tf,t); cv.drawString(s,x-al*f.measureText(s),y,f,pintura(c,a))
# ------- vaso -------
def xl(y): return 42+(y-262)*50/624
FIN=[(4,190,467,0,138),(5,304,483,0,128),(2,233,376,0,146),(6,123,398,0,140),(3,341,388,0,146),(1,221,274,0,150),(5,107,286,0,146),(4,338,281,0,150)]
CAE=[6.80,6.92,7.04,7.22,7.34,7.48,7.62,7.74]
FONDO=[(160,838),(282,842),(150,736),(290,738),(212,640),(300,634),(130,618),(232,540)]
def superficie(t):
    """Altura (coordenada del vaso) de la superficie del liquido."""
    if t<1.25 or t>=9.5: return 262+645*sm(tr(t if t<9.5 else 0,.22,1.12))
    if t<3.08: return 907.
    y=907-437*(lambda p:p+.05*math.sin(math.pi*p))(tr(t,3.08,4.22)); y-=12*sm(tr(t,5.2,6.0))
    return y-sum((196/8)*out((t-k)/.16)-9*golpe(t,k,8,9)*(t>=k) for k in CAE)
def cubos(t):
    r=[]; s=superficie(t)
    for i,(k,x,y,g,w) in enumerate(FIN):
        if t<2.5:
            p=cl((s-262)/645); yy=min(FONDO[i][1],y+(s-262)*1.02); q=sm(p*1.05); r.append((k,lerp(x,FONDO[i][0],q),yy,g+14*math.sin(i*2.1)*q,w))
        elif t>=CAE[i]-.34:
            d=t-CAE[i]
            if d<0: yy=s-60-1500*(-d)-900*d*d; r.append((k,x,yy,g-260*d*(-1)**i,w))
            else: r.append((k,x+7*math.exp(-3*d)*math.sin(9*d+i),y+(s-60-y)*math.exp(-9*d)+34*math.exp(-4*d)*math.sin(15*d),g+18*math.exp(-3.5*d)*math.sin(11*d)*(-1)**i,w))
    return r
def liquido(t,s):
    """Textura del liquido ya estirada a la altura actual. Devuelve capa opaca y capa que tiñe los cubos hundidos."""
    y0,y1=int(s)-14,916; h,w=int((y1-y0)*S),int(360*S); 
    if h<4: return None
    if t<1.25 or t>=9.5: f=np.asarray(R.sim[-1],np.float32)/255
    elif t<4.5: f=np.zeros(R.sim.shape[1:],np.float32)
    else: f=np.asarray(R.sim[min(int(round((t-4.5)*60)),len(R.sim)-1)],np.float32)/255
    n=len(f); q=1. if (t<1.25 or t>=9.5) else sm(tr(t,7.4,9.0)); yy=np.linspace(0,1,n,dtype=np.float32)[:,None]; f=f*(1-.86*q*np.clip((yy-.60)/.15,0,1))
    Y,X=np.mgrid[0:h,0:w].astype(np.float32); ly=y0+Y/S; lx=40+X/S; L=42+(ly-262)*50/624; my=(ly-s)/(912-s)*(n-1); mx=(lx-L)/(440-2*L)*(f.shape[1]-1)
    c=cv2.remap(f,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); g=R.lut[np.clip(c*255,0,255).astype(np.uint8)].astype(np.float32)
    u=np.clip((lx-L)/(440-2*L),0,1); g*=(1-.30*np.clip(1-u/.13,0,1)**1.5-.26*np.clip((u-.82)/.18,0,1)**1.5)[...,None]
    o=np.dstack([g,np.full((h,w),255,np.float32)]); prof=np.clip((ly-s-14)/210,0,1)**.8*.80; m=np.dstack([g*prof[...,None],prof*255])
    return nump(o.round().astype(np.uint8)),nump(m.round().astype(np.uint8)),y0,tuple(int(v) for v in g[min(int(20*S),h-1)].mean(0)[::-1])
def camino_liq(s,inc=0.):
    p=skia.Path(); a,b=xl(s),440-xl(s); r=10; p.moveTo(a,s-inc); p.quadTo(220,s+2*r,b,s+inc)
    p.lineTo(348+0*s,886) if s<880 else p.lineTo(b,max(s,886)); p.quadTo(345,914,318,914); p.lineTo(122,914); p.quadTo(95,914,92,886); p.close(); return p
def vaso(cv,cx,t,liq,tapa=0.,pop=0.,marca=1.,rot=0.,dy=0.,inc=0.,aplasta=0.,temblor=0.,chorro=None,hielo=True):
    cv.save(); cv.translate(cx,PISO+6+dy); cv.rotate(rot); cv.scale(S*(1+.5*aplasta),S*(1-aplasta)); cv.translate(-220,-920)
    if pop is not None: img(cv,R.v['popote'],0,pop,1/2.14,0,0,0)
    cuerpo=skia.Path(); cuerpo.moveTo(32,208); cuerpo.lineTo(85,888); cuerpo.quadTo(89,920,122,920); cuerpo.lineTo(318,920); cuerpo.quadTo(351,920,355,888); cuerpo.lineTo(408,208); cuerpo.close()
    cv.drawOval(skia.Rect.MakeXYWH(32,195,376,26),pintura((255,255,255),.35)); cv.drawPath(cuerpo,pintura((255,255,255),.55))
    s=superficie(t); ok=liq is not None and s<900
    if ok:
        o,m,y0,ct=liq; a,b=xl(s),440-xl(s); e=skia.Path(); e.moveTo(a,s-inc); e.quadTo(220,s-20,b,s+inc); e.quadTo(220,s+20,a,s-inc); e.close(); cl_=camino_liq(s,inc)
        cv.save(); cv.clipPath(cl_,True); cv.drawImageRect(o,skia.Rect.MakeXYWH(40,y0,360,o.height()/S),MIP); cv.restore()
        sup=tuple(int(v+(255-v)*.16) for v in ct); cv.drawPath(e,pintura(sup))
    if chorro: chorro(cv)
    cv.save(); boca=skia.Path(); boca.addPath(cuerpo); boca.addRect(skia.Rect.MakeLTRB(-400,-3000,900,209)); cv.clipPath(boca,True)
    for i,(k,x,y,g,w) in enumerate(cubos(t) if hielo else []): img(cv,R.cubo[k],x+temblor*math.sin(i*1.7+1),y-abs(temblor)*.6*(1+math.sin(i*2.3)),w/R.cubo[k].width(),g+temblor*.5*math.cos(i))
    cv.restore()
    if ok:
        cv.save(); cv.clipPath(cl_,True); cv.drawImageRect(m,skia.Rect.MakeXYWH(40,y0,360,m.height()/S),MIP); cv.restore()
        q=skia.Path(); q.moveTo(a,s-inc); q.quadTo(220,s+20,b,s+inc); cv.drawPath(q,pintura((255,246,232),.55,Style=skia.Paint.kStroke_Style,StrokeWidth=2.5))
    img(cv,R.v['frente'],0,0,1/2.14,0,0,0)
    if marca>0:
        cv.save(); L=marca*2; 
        for j,(y0_,y1_) in enumerate(((690,760),(760,830))):
            r=cl(L-j)
            if r>0: cv.save(); cv.clipRect(skia.Rect.MakeLTRB(60,y0_,85+300*r,y1_+(0 if j else 0)),True); img(cv,R.v['marca'],0,0,1/2.14,0,0,0); cv.restore()
        cv.restore()
    if tapa is None or tapa<-6:
        e=skia.Path(); e.addArc(skia.Rect.MakeXYWH(32,195,376,26),0,180); cv.drawPath(e,pintura((142,119,104),.7,Style=skia.Paint.kStroke_Style,StrokeWidth=9)); cv.drawPath(e,pintura((255,255,255),.95,Style=skia.Paint.kStroke_Style,StrokeWidth=6))
    if tapa is not None: img(cv,R.v['tapa'],0,tapa,1/2.14,0,0,0)
    cv.restore()
# ------- salpicaduras -------
def gotas(cv,t,t0,x,y,col,n=11,seed=0,v=620,ancho_=120):
    d=t-t0
    if not 0<=d<.6: return
    r=np.random.default_rng(seed+int(t0*100))
    for _ in range(n):
        vx,vy,z,x0=r.uniform(-230,230),-r.uniform(.45,1)*v,r.uniform(3,9),r.uniform(-.5,.5)*ancho_; py=y+vy*d+1700*d*d
        px=x+x0+vx*d; lim_=168*(1-.0004*(py-800))
        if py>720: px=min(max(px,XB-lim_+z),XB+lim_-z)
        if py<y+4: cv.drawCircle(px,py,z*(1-.5*d),pintura(col))
# ------- texto rodante y etiqueta de precio -------
PAL=[(2.5,'LECHE',PRECIO['leche'],'1.5 L',CAFE),(4.5,'CAFÉ',PRECIO['cafe'],'soluble en frío',CAFE),(6.5,'HIELO',PRECIO['hielo'],'3 kg',CREMA),(8.0,'LOS 3',TOTAL,'',CAFE)]
def cabeza(cv,t):
    if not 2.5<=t<9.75: return
    sale=inn(tr(t,9.5,9.68),2); cv.save(); cv.translate(-1150*sale,0); i=max(j for j,p in enumerate(PAL) if t>=p[0]); T=212; base=456
    t0,pal,pr,nota,col=PAL[i]; e=expo((t-t0)/.26); alto=225
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(40,250,700,base+14),True); texto(cv,pal,56,base+alto*(1-e),R.anton,T,col)
    if i and e<1: texto(cv,PAL[i-1][1],56,base-alto*e,R.anton,T,PAL[i-1][4])
    cv.restore(); texto(cv,nota,58,528+26*(1-out((t-t0-.10)/.2)),R.t7,54,col,tr(t,t0+.10,t0+.24))
    # etiqueta
    dig=lambda n:str(n); t1=122+6; w=lambda n:ancho('$'+dig(n),R.anton,150)+64; wa=w(pr) if i==0 else lerp(w(PAL[i-1][2]),w(pr),back((t-t0-.04)/.26)); en=back((t-2.56)/.24,2.) if i==0 else 1.; y0,y1=270,464; x1=1026
    pul=1+.07*math.exp(-9*max(0,t-t0-.16))*math.sin(26*max(0,t-t0-.16)); cv.save(); cv.translate(x1-wa/2,(y0+y1)/2); cv.scale(max(en,0.001)*pul,max(en,.001)*pul); cv.rotate(2.2); cv.translate(-(x1-wa/2),-(y0+y1)/2)
    rr=skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x1-wa,y0,x1,y1),26,26); cv.drawRRect(rr,pintura((30,10,4),.28,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,14))); cv.drawRRect(rr,pintura(CREMA)); cv.clipRRect(rr,True); by=432
    new='$'+dig(pr); old='$'+dig(PAL[i-1][2]) if i else new; f=ancho; x=x1-wa+32
    for j,ch in enumerate(new):
        q=expo((t-t0-.05-.05*j)/.30) if i else 1.; oc=old[j] if j<len(old) else ''; xn=x1-wa+32+f(new[:j],R.anton,150)
        if ch==oc: texto(cv,ch,xn,by,R.anton,150,ROJO)
        else:
            texto(cv,ch,xn,by+190*(1-q),R.anton,150,ROJO)
            if oc and q<1: texto(cv,oc,x1-wa+32+f(old[:j],R.anton,150),by-190*q,R.anton,150,ROJO)
    cv.restore(); cv.restore()
def renglon(cv,s,x,base,T,col,t,t0,t1=None,dur=.24):
    a=expo((t-t0)/dur); z=inn(tr(t,t1,t1+.16),2) if t1 else 0.
    if a<=0 or z>=1: return
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0,base-T*1.14,W,base+T*.16),True); texto(cv,s,x,base+T*1.2*(1-a)-T*1.3*z,R.anton,T,col); cv.restore()
# ------- banda inferior -------
SUMA=[(2.78,f"${PRECIO['leche']}"),(4.72,f"+ ${PRECIO['cafe']}"),(6.66,f"+ ${PRECIO['hielo']}"),(8.12,f"= ${TOTAL}")]
def banda(cv,t):
    cv.drawRect(skia.Rect.MakeLTRB(-60,PISO,W+60,H+60),pintura(CAFE)); u=t if t>=9.5 else t+DUR; ent=out((u-9.95)/.3); sal=inn(tr(t,2.3,2.5),2) if t<9.5 else 0
    if (t>=9.5 or t<2.5):
        for j,(s,y,T,tf) in enumerate(((TEL,1574,66,R.t7),(DIR,1634,41,R.t6),(HORA,1686,41,R.t6))): e=out((u-9.95-.06*j)/.28); texto(cv,s,56,y+40*(1-e)+30*sal,tf,T,CREMA,e*(1-sal))
    if 2.7<t<9.95:
        T=104; tot=[ancho(s,R.anton,T) for _,s in SUMA]; hu=30; x=(W-sum(tot)-hu*3)/2; z=inn(tr(t,9.6,9.85),2)
        for (tt,s),w in zip(SUMA,tot):
            e=(t-tt)/.22
            if e>0: k=back(e,2.6); cv.save(); cv.translate(x+w/2,1582); cv.scale(k,k); texto(cv,s,-w/2,46,R.anton,T,NARANJA if s[0]=='=' else CREMA,1-z); cv.restore()
            x+=w+hu
# ------- canasta -------
KB=.70; BX,BYY=-91,820
ITEMS=[('hielo',430,1196,480,2,10.0),('leche',290,1192,424,-2,10.25),('cafe',166,1150,312,-4,10.5)]   # clave, x, base, alto, giro, aterriza
FILA=dict(hielo=(905,470),leche=(795,372),cafe=(668,280))     # formados junto al vaso en "LOS 3"
PRE=dict(cafe=(140,806),leche=(286,732),hielo=(432,690))
def canasta(cv,t):
    u=t if t>=9.5 else t+DUR
    if 1.5<t<9.5: return
    dx=-760*(1-back((u-9.55)/.36,1.2)) if t>=9.5 else -900*inn(tr(t,.92,1.24),2.4); g=sum(golpe(u,z,7,10) for *_,z in ITEMS)
    cv.save(); cv.translate(dx,7*g)
    img(cv,R.cb,BX,BYY,KB,0,0,0)
    for k,x,b,h,rot,z in ITEMS:
        im=R.p[k]; p=tr(u,z-.42,z); x0,h0=FILA[k]
        if u<z-.42 or t<8 and t>1.5: continue
        if p<1: continue
        img(cv,im,x,b+6*golpe(u,z,9,9),h/im.height(),rot,.5,1.,ky=1-.05*golpe(u,z,9,9))
    img(cv,R.cf,BX,BYY,KB,0,0,0); cv.restore()
    for k,x,b,h,rot,z in ITEMS:                       # etiquetas de precio, siempre encima
        e=(u-z-.06)/.22
        if e<=0: continue
        px,py=PRE[k]; q=back(e,2.4); s=f'${PRECIO[k]}'; w=ancho(s,R.anton,62)+38; cv.save(); cv.translate(px+dx,py+7*g); cv.rotate({'cafe':-5,'leche':3,'hielo':-3}[k]); cv.scale(q,q)
        rr=skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w/2,-41,w,82),16,16); cv.drawRRect(rr,pintura((60,25,10),.35,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,9))); cv.drawRRect(rr,pintura((255,255,255))); texto(cv,s,0,27,R.anton,62,ROJO,1,.5); cv.restore()
def saltos(cv,t):
    """Los tres productos: formados en 'LOS 3' y luego brincan a la canasta por encima del vaso."""
    if not 7.9<=t<10.5: return
    for k,x,b,h,rot,z in ITEMS:
        x0,h0=FILA[k]; im=R.p[k]; a=z-.42; p=tr(t,a,z); ent={'hielo':7.96,'leche':8.04,'cafe':8.12}[k]
        if p>=1: continue
        if p<=0:
            e=(t-ent)/.18; y=PISO+4-900*(1-inn(e,2)) if e<1 else PISO+4; q=golpe(t,ent+.18,9,10); ant=sm(tr(t,a-.12,a)); sombra(cv,x0,h0*.5,.4*cl(e)); img(cv,im,x0,y,h0/im.height(),0,.5,1.,ky=1-.06*q-.09*ant,kx=1+.04*q+.05*ant)
        else:
            y=lerp(PISO,b,p)-4*430*p*(1-p); img(cv,im,lerp(x0,x,p),y,lerp(h0,h,p)/im.height(),lerp(0,rot,p)-24*math.sin(math.pi*p),.5,1.)
# ------- productos que sirven -------
def suelo(cv,k,t,t0,x,h,t_out,rot=0.,dy=0.,q2=0.):
    im=R.p[k]; e=(t-t0+.16)/.16
    if e<=0: return
    q=golpe(t,t0,9,10) if e>=1 else 0; y=PISO+4-1100*(1-inn(e,2)) if e<1 else PISO+4; z=inn(tr(t,t_out,t_out+.18),2); X=x+640*z
    sombra(cv,X,im.width()*h/im.height()*.95,.45*cl(e)); img(cv,im,X,y+dy,h/im.height(),rot+16*z,.5,1.,ky=1-.07*q-q2,kx=1+.05*q)
def chorro_leche(t):
    a,b=tr(t,2.98,3.08),tr(t,4.12,4.22)
    if a<=0 or b>=1: return None
    def f(cv):
        s=superficie(t); x0,y0,x1=262,192,214; ya,yb=lerp(y0,s,inn(b,2)),lerp(y0,s,inn(a,1.6)); p=skia.Path(); n=26
        for j in range(n+1):
            y=lerp(ya,yb,j/n); q=cl((y-y0)/(720)); x=x1+(x0-x1)*(1-q**.5)+3*math.sin(y*.02-t*30)*q; p.moveTo(x,y) if j==0 else p.lineTo(x,y)
        for c,w,al,ox in (((206,170,132),31,.55,2),((251,243,230),26,1,0),((255,255,255),8,.9,-5)): cv.save(); cv.translate(ox,0); cv.drawPath(p,pintura(c,al,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join)); cv.restore()
        if a>=1:
            for j in range(3): q=((t*3.1+j/3)%1); cv.drawOval(skia.Rect.MakeXYWH(x1-20-95*q,s-3-9*q,40+190*q,6+18*q),pintura((214,180,144),.6*(1-q),Style=skia.Paint.kStroke_Style,StrokeWidth=2.5))
    return f
def carton(cv,t):
    if not 2.3<t<4.75: return
    im=R.p['leche']; h=570; w=im.width()*h/im.height(); p=sm(tr(t,2.86,3.04))*(1-sm(tr(t,4.2,4.4)))
    if p<=0: return suelo(cv,'leche',t,2.72,815,h,4.42)
    x=lerp(815-w/2,XB+48,p); y=lerp(PISO+4-h,706+5*math.sin(t*19),p)-60*math.sin(math.pi*p); sombra(cv,815,w,.4*(1-p)); img(cv,im,x,y,h/im.height(),-101*p-2.5*math.sin(t*15)*p,0,0)
BAT=[4.90,5.15,5.40,5.65]
def frasco(cv,t):
    if not 4.3<t<6.7: return
    im,tp=R.p['frasco'],R.p['tapa']; k=500/694.; h=im.height()*k; p=sm(tr(t,4.72,4.88))*(1-sm(tr(t,5.95,6.15))); X=815; e=(t-4.58+.16)/.16; z=inn(tr(t,6.3,6.48),2)
    if e<=0: return
    q=golpe(t,4.58,9,10) if e>=1 else 0; yb=PISO+4-1100*(1-inn(e,2)) if e<1 else PISO+4; sac=sum(math.exp(-((t-b)/.045)**2) for b in BAT)
    d=t-4.68                                       # la tapa sale volando
    if d<=0: img(cv,tp,X+640*z,yb-h*(1-.06*q)+3,k,0,.5,1.)
    elif d<.9: img(cv,tp,X+330*d,yb-h-1150*d+2300*d*d,k,430*d,.5,.6)
    if p<=0: sombra(cv,X+640*z,250,.45*cl(e)); img(cv,im,X+640*z,yb,k,16*z,.5,1.,ky=1-.06*q,kx=1+.05*q); return
    a=-107*p; x=lerp(X,XB+62,p); y=lerp(PISO+4-h,612+34*sac,p)-70*math.sin(math.pi*p); sombra(cv,X,250,.4*(1-p)); img(cv,im,x,y,k,a+9*sac,.5,0)
def granos(cv,t):
    s=(superficie(t)*S+OY); 
    for j,b in enumerate(BAT):
        r=np.random.default_rng(60+j); n=120
        for _ in range(n):
            tb=b+r.uniform(-.02,.09); vx,vy=r.uniform(-250,40),r.uniform(120,560); x0,y0,z,c=XB+40+r.uniform(-14,14),650+r.uniform(-44,44),r.uniform(3,7.5),r.uniform(.6,1.25); d=t-tb
            if d<=0: continue
            y=y0+vy*d+1900*d*d; x=x0+vx*d
            if x<XB-155: x=2*(XB-155)-x
            if y<s: cv.drawRect(skia.Rect.MakeXYWH(x-z/2,y-z/2,z,z*r.uniform(.6,1.1)),pintura((int(70*c),int(33*c),int(17*c))))
            elif y<s+60: cv.drawCircle(x,s+r.uniform(-6,6),z*.45,pintura((58,27,13),.9))
def bolsa(cv,t):
    if not 6.2<t<8.1: return
    dy=0; q2=0
    for a in (6.98,7.42): p=tr(t,a-.22,a); dy-=4*74*p*(1-p); q2+=.05*golpe(t,a,9,10)
    suelo(cv,'hielo',t,6.62,822,690,7.84,rot=3*math.sin(t*14)*(dy<0),dy=dy,q2=q2)
# ------- cuadro -------
FONDOS=[(2.5,CARAMELO,(XB,PISO)),(4.5,NARANJA,(815,PISO)),(6.5,ROJO,(822,PISO)),(8.0,NARANJA,(XB,730)),(9.5,CREMA,(XB,1100))]
def pinta(cv,t,liq):
    cv.clear(skia.Color(*CREMA))
    if t>=2.5:
        for t0,c,o in FONDOS:
            if t>=t0:
                e=expo((t-t0)/.42); r=2100*e
                if e<1: cv.drawCircle(*o,r+34*(1-e)+14,pintura(CREMA if c!=CREMA else ROJO))
                cv.drawCircle(*o,r,pintura(c)) if e<1 else cv.drawPaint(pintura(c))
    sac=13*(golpe(t,2.52,11,11)+golpe(t,2.72,11,11)+golpe(t,4.58,11,11)*.8+golpe(t,6.62,11,9)*1.7+golpe(t,6.98,11,11)*.8+golpe(t,7.42,11,11)*.8+golpe(t,8.0,11,12))
    cv.save(); cv.translate(0,sac); banda(cv,t); u=t if t>=9.5 else t+DUR
    # titulares
    if t>=9.5 or t<1.4:
        z=1.07+DUR if t<9.5 else None; renglon(cv,'CAFÉ DE CAFETERÍA,',56,416,137.5,CAFE,u,9.62,z); renglon(cv,'EN TU CASA.',56,566,137.5,ROJO,u,9.80,z)
    cabeza(cv,t); canasta(cv,t)
    ec=back((u-10.75)/.26,2.)*(1-inn(tr(t,.98,1.22),2) if t<9.5 else 1)
    if ec>0 and (t>=9.5 or t<1.3): img(cv,R.v['boton'],56+265,1396,.5*max(ec,.001))
    carton(cv,t) if t<4.55 else None
    # vaso
    if t<2.5:
        cx=XC; v=tr(t,.22,1.1); tem=0.; dx=0.
        for a in (1.5,1.75,2.0): dx+=30*math.exp(-9*max(0,t-a))*math.sin(25*max(0,t-a)); tem+=20*math.exp(-8*max(0,t-a))*math.sin(25*max(0,t-a))
        z=tr(t,2.2,2.44); an=math.sin(math.pi*cl(z/.35))*(z<.35); fx=760*inn((z-.3)/.7,2)-26*an
        sombra(cv,cx+dx+fx,300,.4); vaso(cv,cx+dx+fx,t,liq,0,-10*math.sin(math.pi*v)*(1+.5*math.sin(t*60)),1.,rot=dx*.12+20*inn((z-.3)/.7,1.5),temblor=tem,inc=2*math.sin(t*50)*math.sin(math.pi*v))
    if t>=2.3:
        e=(t-2.5+.18)/.18; dy=-1300*(1-inn(e,2)) if e<1 else 0; ap=.06*golpe(t,2.5,8,9)+.045*golpe(t,8.0,9,11)+.02*golpe(t,8.3,9,11); m=sm(tr(t,9.5,9.95)); cx=lerp(XB,XC,m)
        lid=None if t<7.7 else -700*(1-inn(tr(t,7.78,8.0),2)); pp=None if t<8.05 else (-900*(1-inn(tr(t,8.12,8.3),2)) -16*abs(golpe(t,8.3,6,12))*(t>8.3))
        mk=0. if t<8.45 else (.5*tr(t,8.5,8.86)+.5*tr(t,8.92,9.3)); sl=11*math.sin(math.pi*tr(t,9.5,9.95))-9*golpe(t,9.95,4.5,4)*(t>9.95) if t>9.5 else 0.
        if t>11.4: sl=0.
        sombra(cv,cx,300,.4*cl(e)); vaso(cv,cx,t,liq,lid,pp,mk if t<9.5 else 1.,rot=6*math.sin(math.pi*m),dy=dy,inc=sl,aplasta=ap,chorro=chorro_leche(t),hielo=t>=2.6)
    if t>=4.55: carton(cv,t)
    granos(cv,t) if 4.8<t<6.3 else None; frasco(cv,t); bolsa(cv,t); saltos(cv,t)
    if t>2.9:
        for i,k in enumerate(CAE): gotas(cv,t,k,XB+(FIN[i][1]-220)*S,superficie(k)*S+OY,(196,140,92) if i%2 else (120,66,32),9,i)
        if 3.1<t<4.3:
            for j in range(7): gotas(cv,t,3.1+.15*j,XB,superficie(3.1+.15*j)*S+OY,(255,250,242),4,40+j,360,40)
    if t>=2.5 and t<9.75: cabeza(cv,t)
    # segundo titular
    if 1.2<t<2.6:
        for j,(x,b,c,a) in enumerate((('¿YA SE',500,CAFE,1.25),('ACABÓ?',724,CAFE,1.31),('HAZTE',1050,ROJO,1.75),('OTRO.',1274,ROJO,1.81))): renglon(cv,x,56,b,196,c,t,a,2.30+.03*j)
    cv.restore()
    # logo: siempre fijo, sobre tarjeta crema
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(30,126,508,238),24,24),pintura(CREMA)); img(cv,R.logo,56,142,408/R.logo.width(),0,0,0)
RAPIDO=[(.92,1.5),(2.2,2.78),(2.84,3.1),(4.18,5.0),(5.93,6.18),(6.28,6.66),(6.75,7.12),(7.2,8.4),(9.5,10.55),(10.72,10.9)]
def cuadro(i):
    abre(); t=(i%int(DUR*FPS))/FPS; s=superficie(t); liq=liquido(t,s) if s<900 else None; n=6 if any(a<=t<=b for a,b in RAPIDO) else 1
    sup=skia.Surface.MakeRaster(skia.ImageInfo.Make(W,H,skia.kRGBA_8888_ColorType,skia.kPremul_AlphaType)); ac=None
    for q in range(n):
        with sup as cv: pinta(cv,t+(q/n-.4)*.5/FPS*(n>1),liq)
        a=sup.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3]
        if n==1: return a.tobytes()
        ac=a.astype(np.uint16) if ac is None else ac+a
    return ((ac+n//2)//n).astype(np.uint8).tobytes()
def codifica(sal,wav=None): 
    vf='scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    return ['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-']+(['-i',wav] if wav else [])+['-vf',vf,'-c:v','libx264','-preset','medium','-crf','16','-profile:v','high','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-movflags','+faststart']+(['-c:a','aac','-b:a','256k'] if wav else [])+[sal]
if __name__=='__main__':
    if sys.argv[1]=='cuadros':
        ts=[float(x) for x in sys.argv[2:]]
        with Pool(4) as p: r=p.map(cuadro,[round(t*FPS) for t in ts],1)
        im=[cv2.resize(np.frombuffer(b,np.uint8).reshape(H,W,3)[...,::-1],(432,768),interpolation=cv2.INTER_AREA) for b in r]
        for j,t in enumerate(ts): cv2.putText(im[j],f'{t:.2f}',(330,30),0,.8,(255,0,255),2)
        k=6; im+= [np.zeros_like(im[0])]*((-len(im))%k); cv2.imwrite('hoja.png',np.vstack([np.hstack(im[j:j+k]) for j in range(0,len(im),k)]))
    else:
        a,b=(float(sys.argv[2]),float(sys.argv[3])) if len(sys.argv)>3 else (0,DUR); pr=subprocess.Popen(codifica('mudo.mp4'),stdin=subprocess.PIPE)
        with Pool(4) as p:
            for f in p.imap(cuadro,range(round(a*FPS),round(b*FPS)),4): pr.stdin.write(f)
        pr.stdin.close(); print('ffmpeg',pr.wait())
