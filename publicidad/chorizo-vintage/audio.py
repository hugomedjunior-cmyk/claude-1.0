"""Voz (ElevenLabs, Juan Pablo) + musica surf de pelicula de luchadores, publico y efectos hechos por codigo. 144 pulsos/min."""
import numpy as np, wave, subprocess, json
from scipy.signal import butter,sosfilt,lfilter,fftconvolve
PR=json.load(open('precios.json')); EX=4.5 if all('[' not in a+b for a,b in PR['filas']) else 0.; TC=31.9
SR=48000; D=35.5+EX; N=int(SR*D); rng=np.random.default_rng(9)
T=lambda d:np.arange(int(d*SR))/SR; Z=lambda d:rng.standard_normal(int(d*SR))
def F(x,lo=None,hi=None,o=2): return sosfilt(butter(o,[lo,hi] if lo and hi else lo or hi,'band' if lo and hi else 'high' if lo else 'low',fs=SR,output='sos'),x)
class Pista:
    def __init__(s): s.b=np.zeros((N+5*SR,2))
    def pon(s,t,x,g=1.,pan=0.):
        i=int(round(t*SR)); x=x[:len(s.b)-i]; s.b[i:i+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4)*1.414; s.b[i:i+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)*1.414
M,E,G=Pista(),Pista(),Pista(); Hz=lambda m:440*2**((m-69)/12); X=lambda t:t+EX if t>=TC else t
def cuerda(m,d,dec=.996,suave=3500):
    P=SR/Hz(m); n=int(P-1.0); fr=P-1.0-n; h=np.convolve([.5,.5],[1-fr,fr])*dec; a=np.zeros(n+3); a[0]=1; a[n:n+3]-=h
    ex=F(rng.uniform(-1,1,n+1),None,suave,1); x=np.zeros(int(d*SR)); x[:len(ex)]=ex-ex.mean(); k=max(1,int(n*.18)); x2=x.copy(); x2[k:]-=.6*x[:-k]; y=lfilter([1],a,x2); y/=np.abs(y).max(); return y*np.minimum(T(d)/.0015,1)*np.minimum((d-T(d))/.04,1)
def surf(t,m,d=.4,g=.3): x=cuerda(m,d,.9965,5200); G.pon(t,np.tanh(1.8*x)/1.4*(1+.22*np.sin(2*np.pi*6.4*T(d))),g,-.2)
def bajo(t,m,d=.3,g=.42): x=cuerda(m,d,.9975,900); M.pon(t,F(x,None,1400)+.35*np.sin(2*np.pi*Hz(m)*T(d))*np.exp(-3*T(d)),g)
def acorde(t,ns,d=.16,g=.13): [M.pon(t+.008*j,cuerda(m,d,.992),g,.25+.1*j) for j,m in enumerate(ns)]
def marimba(t,m,g=.2,d=.9): f=Hz(m); x=(np.sin(2*np.pi*f*T(d))*np.exp(-T(d)*6)+.35*np.sin(2*np.pi*f*3.93*T(d))*np.exp(-T(d)*26))*np.minimum(T(d)/.001,1); M.pon(t,x,g,.25)
def bombo(t,g=.5): x=T(.22); M.pon(t,np.sin(2*np.pi*(58*x+2.2*(1-np.exp(-x*38))))*np.exp(-x*17),g)
def caja(t,g=.22): x=T(.16); M.pon(t,(F(Z(.16),1200,8500)*np.exp(-x*26)+.6*np.sin(2*np.pi*190*x)*np.exp(-x*32))*np.minimum(x/.001,1),g,.1)
def platillo(t,g=.05,d=.06): M.pon(t,F(Z(d),6500,14000)*np.exp(-T(d)*60),g,.35)
def cencerro(t,g=.06): x=T(.13); M.pon(t,(np.sin(2*np.pi*587*x)+np.sin(2*np.pi*845*x))*np.exp(-x*30),g,-.4)
B=60/144
CH=dict(Em=([64,67,71],40),Am=([64,69,72],45),B7=([63,66,69],35),G=([62,67,71],43),C=([64,67,72],36),D=([62,66,69],38),E=([64,68,71],40),A=([64,69,73],45))
def compas(t0,c,n=4,g=1.,mitad=False):
    ns,r=CH[c]
    for k in range(int(n*2)): bajo(t0+k*B/2,r+(0,0,12,0,7,0,12,7)[k%8],.2,.34*g); platillo(t0+k*B/2,.05*g)
    for k in range(int(n)):
        if k%2==0: bombo(t0+k*B,.42*g)
        else: caja(t0+k*B,.2*g); acorde(t0+k*B,ns,.16,.12*g); (caja(t0+(k+.5)*B,.12*g) if k%4==1 else None)
        if not mitad: cencerro(t0+k*B,.05*g)
C4=4*B                                                       # 1.667 s por compas
# manana quieta: cajita de musica desafinada por el sueno
for k,(m,q) in enumerate(((76,0),(79,.5),(83,1.),(79,1.5),(81,2.2),(78,2.7),(74,3.2),(71,3.7))): marimba(.2+q,m,.10,1.4); 
for t,m in ((.2,52),(2.2,47)): bajo(t,m,1.6,.3)
# riff rudo (Em) 4.6 -> 12.6
def riff(t0,notas,g=.26): [surf(t0+p*B,m,d*B+.12,g) for p,m,d in notas]
R1=[(0,52,.5),(.5,52,.5),(1,55,.5),(1.5,52,.5),(2,57,.5),(2.5,52,.5),(3,58,.5),(3.5,57,.5)]; R2=[(0,55,.5),(.5,52,.5),(1,50,.5),(1.5,52,2.2)]
R3=[(0,57,.5),(.5,57,.5),(1,60,.5),(1.5,57,.5),(2,62,.5),(2.5,57,.5),(3,63,.5),(3.5,62,.5)]; R4=[(0,59,1),(1,57,.5),(1.5,55,.5),(2,54,.5),(2.5,51,1.2)]
for k,(c,r) in enumerate((('Em',R1),('Em',R2),('Am',R3),('B7',R4))): t=4.6+k*C4; compas(t,c); riff(t,r)
compas(4.6+4*C4,'Em',3)
# el vecino: baja la bateria, mayor
for k,c in enumerate(('G','D')): t=12.75+k*C4; compas(t,c,4,.62,True)
for p,m in ((0,79),(1,83),(1.5,81),(2,79),(3,74),(4,78),(5,81),(5.5,79),(6,78)): marimba(12.75+p*B,m,.12)
# redoble y riff del tecnico (E mayor)
for k in range(14): caja(16.42+k*B/4,.05+.012*k)
S1=[(0,64,.5),(.5,68,.5),(1,71,.5),(1.5,68,.5),(2,73,.5),(2.5,71,.5),(3,68,.5),(3.5,71,.5)]; S2=[(0,69,.5),(.5,73,.5),(1,76,.5),(1.5,73,.5),(2,74,.5),(2.5,73,.5),(3,69,.5),(3.5,68,.5)]
compas(17.98,'E',4); riff(17.98,S1)
# aroma: sigiloso
for k in range(11): bajo(19.8+k*B,(40,43,45,46,47,46,45,43,40,43,46)[k],.3,.38); platillo(19.8+k*B,.05); platillo(19.8+(k+.66)*B,.035)
for p,m in ((3.4,71),(3.9,74),(4.4,76),(4.9,79),(5.4,78),(5.9,76)): marimba(19.8+p*B,m,.09)
x=T(.7); gl=np.sin(2*np.pi*np.cumsum(420+900*(x/.7)**2)/SR)*np.sin(np.pi*x/.7)**.6; E.pon(23.12,gl*(1+.3*np.sin(2*np.pi*9*x)),.06,.2)     # silbato de tubo
# final: campeon
for k,(c,r) in enumerate((('E',S1),('A',S2))): t=27.9+k*C4; compas(t,c); riff(t,r)
compas(27.9+2*C4,'B7',2,.8); riff(27.9+2*C4,[(0,71,.5),(.5,69,.5),(1,66,.4)])
t=X(32.0)
if EX: 
    for k,(c,r) in enumerate((('E',S1),('A',S2),('B7',[(0,71,1),(1,69,1),(2,66,1),(3,63,1)]))): 
        compas(TC+.1+k*C4*.9,c,3,.7) if k<2 else compas(TC+.1+k*C4*.9,c,3,.7); riff(TC+.1+k*C4*.9,[q for q in r if q[0]<3],.18)
compas(t,'A',3,.8); riff(t,[(0,69,.5),(.5,73,.5),(1,76,.5),(1.5,73,.5),(2,71,1)],.2); compas(t+3*B,'E',2,.7)
tf=t+5*B
for j,m in enumerate((40,52,59,64,68,71)): G.pon(tf+.02*j,cuerda(m,1.5,.997,4000),.2,-.2+.08*j)
bajo(tf,40,1.4,.5); bombo(tf,.5); caja(tf,.2); G.pon(tf+.25,cuerda(76,1.2,.997,5200),.12)
# ---- efectos
def golpe(f=95,d=.28,r=.35): t=T(d); return (np.sin(2*np.pi*(f*t+.6*(1-np.exp(-t*30))))*np.exp(-t*19)+r*F(Z(d),None,1100)*np.exp(-t*48))*np.minimum(t/.0015,1)
def sellar(t,g=.26): E.pon(t+.12,golpe(120,.2,.7),g); E.pon(t+.12,F(Z(.05),900,5000)*np.exp(-T(.05)*110),g*.45)
def barre(d,lo=250,hi=2600):
    t=T(d); n=Z(d); o=np.zeros_like(n)
    for k in range(7): fc=lo*(hi/lo)**(k/6); o+=F(n,fc*.7,fc*1.4)*np.exp(-((t/d-(.15+.7*k/6))/.17)**2)
    return o*np.sin(np.pi*np.minimum(t/d,1))**.8
def campana(t,g=.13): x=T(1.8); E.pon(t,sum(a*np.sin(2*np.pi*f*x)*np.exp(-x*k) for f,a,k in ((1046,1,3),(1571,.6,4.5),(2510,.5,6),(3820,.25,11)))*np.minimum(x/.001,1),g,.1)
def publico(t,d,g,sube=.25):
    x=T(d); o=np.zeros(len(x))
    for f,w,a in ((520,260,1.),(1050,420,.8),(2300,900,.35)): o+=a*F(Z(d),f-w/2,f+w/2)
    o*=1+.35*F(Z(d),None,9)*40/3; e=np.minimum(x/sube,1)*np.minimum((d-x)/(d*.55),1); E.pon(t,o*np.clip(e,0,1),g,-.25); E.pon(t+.013,F(Z(d),380,1900)*np.clip(e,0,1),g*.6,.3)
def loza(f,d=.4): t=T(d); return sum(a*np.sin(2*np.pi*f*m*t+p)*np.exp(-t*k) for m,a,k,p in ((1,1,13,0),(2.32,.5,22,1),(4.1,.25,36,2)))*np.minimum(t/.0008,1)
for t in (.75,2.25,4.8,6.02,8.4,10.24,10.98,13.1,14.2,16.4,17.05,19.94,21.22,22.62,23.3,28.35,29.6): sellar(t)
for t in (6.72,17.96): E.pon(t+.1,golpe(64,.45,.6),.85); E.pon(t+.1,F(Z(.5),2500,11000)*np.exp(-T(.5)*9),.12,.2)
for t in (0,1.1,2.2,3.3):                                                      # despertador que nadie apaga
    c=T(.62); E.pon(t,(np.sin(2*np.pi*2310*c)+.7*np.sin(2*np.pi*3170*c))*(np.sin(2*np.pi*24*c)>-.2)*np.minimum((.62-c)/.03,1),.022,.55)
for t in (.9,2.9): x=T(1.1); E.pon(t,F(Z(1.1),110,620)*np.sin(np.pi*x/1.1)**1.5*(1+.8*np.sign(np.sin(2*np.pi*27*x))),.10,-.2)    # ronquido
campana(4.55); campana(4.8,.10); campana(16.28); campana(16.52,.10); [campana(27.62+k*.2,.12) for k in range(3)]
publico(6.8,1.6,.10); publico(18.05,1.8,.13); publico(27.7,2.4,.15); publico(30.7,1.3,.10)
E.pon(9.06,barre(.12,900,3000),.3); E.pon(9.12,golpe(80,.4,.8),.9,-.2); c=T(.7); E.pon(9.13,(np.sin(2*np.pi*2310*c)+.7*np.sin(2*np.pi*3170*c))*np.exp(-c*6),.05,-.5); E.pon(9.67,golpe(150,.2,1.),.4,-.6)
E.pon(11.47,barre(.12,900,3000),.3); E.pon(11.55,golpe(80,.4,.8),.9); E.pon(11.56,F(Z(.35),1500,9000)*np.exp(-T(.35)*12),.16); E.pon(12.1,barre(.35,2400,300),.2)
for c0 in (12.6,X(TC)): E.pon(c0-.32,barre(.32,2600,250),.35); E.pon(c0+.02,barre(.32),.35)
for t,f in ((13.0,1760),(13.18,2217)): E.pon(t,loza(f,.8),.10,-.4)
E.pon(14.75,barre(.3,2400,300),.3,.3); E.pon(15.05,golpe(66,.4,.6),.8,.3); E.pon(16.4,barre(.3,2400,300),.35); E.pon(16.72,golpe(58,.5,.6),.95)
d=2.85; h=T(d); her=F(Z(d),2600,9000)*.55+F(Z(d),500,1500)*.12; pop=np.zeros(len(h))
for u in rng.uniform(0,d-.05,70): i=int(u*SR); q=T(.012); pop[i:i+len(q)]+=rng.uniform(.4,1.6)*np.sin(2*np.pi*rng.uniform(1800,5200)*q)*np.exp(-q*420)
E.pon(19.7,(her+pop)*np.minimum(h/.06,1)*np.clip(1-.5*(h-1.4)/.4,.5,1)*np.minimum((d-h)/.15,1),.15)
E.pon(21.3,barre(.9,300,1500),.16); E.pon(22.95,golpe(170,.15,1.),.4,.2); E.pon(23.3,barre(.35,300,2600),.45)
for k,c in enumerate((24.6,25.5,26.4)): E.pon(c+.06,golpe(74,.45,.9),1.); E.pon(c+.06,F(Z(.2),700,4500)*np.exp(-T(.2)*24),.3); publico(c+.1,.75,.06+.035*k,.1)
for t in np.arange(27.7+np.pi/7,29.45,np.pi/7): E.pon(t,golpe(110,.14,.8),.25)
for k in range(2): E.pon(30.68+k*.05,loza(1500+k*320,.6),.10,(-.5,.5)[k]); 
for t in np.arange(30.95,31.7,.24): E.pon(t,golpe(130,.14,1.),.3)
if EX: [sellar(TC+t) for t in (.05,.35,.7,1.05,1.4)]
for t in (31.95,32.3,33.05): sellar(X(t))
E.pon(X(31.95),barre(.3),.3,-.3); E.pon(X(32.55),barre(.3,300,2000),.3); E.pon(X(32.83),golpe(72,.35,.5),.7); E.pon(X(33.35),golpe(300,.1),.3); E.pon(X(33.38),loza(2640,.6),.06)
# ---- mezcla: resorte en la guitarra, disco viejo en la musica, voz limpia encima
n=int(1.3*SR); ir=np.zeros((n,2)); q=np.arange(n)/SR
for k in (0,1): ir[:,k]=F(rng.standard_normal(n),500,4200)*np.exp(-q*4.6)*(1+.5*np.sin(2*np.pi*(17+k*2)*q)); ir[:,k]/=np.sqrt((ir[:,k]**2).sum())
g=G.b; mojado=np.stack([fftconvolve(g[:,k],ir[:,k])[:len(g)] for k in (0,1)],1); mu=(M.b+g+.38*mojado)[:N]
mono=mu.mean(1,keepdims=True); mu=.5*mono+.5*mu; mu=np.stack([np.tanh(1.5*F(F(mu[:,k],70,None),None,7600))/1.5 for k in (0,1)],1)
w=np.arange(N)+SR*.0007*np.sin(2*np.pi*.55*np.arange(N)/SR); mu=np.stack([np.interp(w,np.arange(N),mu[:,k]) for k in (0,1)],1)
cr=np.zeros(N); i=rng.integers(0,N,330); cr[i]=rng.uniform(-1,1,330)**3; cr=F(cr,900,7000)*1.1+F(rng.standard_normal(N),500,5000)*.0016
v=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i','voz1.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
FR=[(0,2.15,0),(2.2,4.08,2.2),(4.68,7.95,4.68),(8.34,12.3,8.34),(12.64,15.0,12.64),(15.3,18.25,16.3),(18.52,20.9,19.82),(21.27,22.0,24.52),(22.07,22.95,25.42),(23.1,23.95,26.32),(24.08,27.7,27.83),(27.9,30.19,X(32.0))]
vo=np.zeros(N)
for a,b,t in FR: x=v[int(a*SR):int(b*SR)].copy(); f=int(.012*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); i=int(t*SR); vo[i:i+len(x)]+=x[:len(vo)-i]
vo=F(vo,85,None); vo=vo/np.sqrt((vo[np.abs(vo)>.01]**2).mean())*.15; vo=vo+.18*F(vo,2500,6000)
env=lfilter([.0004],[1,-.9996],np.abs(vo)); du=1/(1+2.2*np.minimum(env/.06,1)); e2=E.b[:N]; de=1/(1+.8*np.minimum(env/.06,1))
fin=np.minimum((D-np.arange(N)/SR)/.35,1)[:,None]
fo=1.0*mu*du[:,None]+.62*e2*de[:,None]+cr[:,None]*.5
def lim(x): p=.86; return p*np.tanh(x/p)
for n_,x in (('mezcla',(fo+vo[:,None]*1.25)*fin),('solo_voz',np.repeat(vo[:,None]*1.25,2,1)),('fondo',fo*fin)):
    x=lim(x*1.12); f=wave.open(n_+'.wav','wb'); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes()); f.close()
