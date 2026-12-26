"""Musica y efectos originales hechos por codigo, alineados a film.py. 120 pulsos/min; los compases empiezan en 0.5, 2.5, 4.5... para que cada producto caiga en el primer tiempo."""
import numpy as np, wave, sys
from scipy.signal import butter,sosfilt,lfilter,fftconvolve
SR=48000; D=12.0; N=int(SR*D); rng=np.random.default_rng(9)
T=lambda d:np.arange(int(d*SR))/SR; Z=lambda d:rng.standard_normal(int(d*SR))
def F(x,lo=None,hi=None,o=2): return sosfilt(butter(o,[lo,hi] if lo and hi else lo or hi,'band' if lo and hi else 'high' if lo else 'low',fs=SR,output='sos'),x)
class Pista:
    def __init__(s): s.b=np.zeros((N,2))
    def pon(s,t,x,g=1.,pan=0.):
        i=(int(round(t*SR))+np.arange(len(x)))%N; np.add.at(s.b[:,0],i,x*g*np.cos((pan+1)*np.pi/4)*1.414); np.add.at(s.b[:,1],i,x*g*np.sin((pan+1)*np.pi/4)*1.414)
M,E=Pista(),Pista(); X=lambda x:(x-540)/540*.65; XB,XP,XC=X(330),X(815),X(826)
# ---- musica: guitarra y bajo de cuerda pulsada (Karplus-Strong)
def cuerda(m,d,br=.5,dec=.996,suave=3500):
    f=440*2**((m-69)/12); P=SR/f; n=int(P-1.0); fr=P-1.0-n+.0; h=np.convolve([.5,.5],[1-fr,fr])*dec; a=np.zeros(n+3); a[0]=1; a[n:n+3]-=h
    ex=F(rng.uniform(-1,1,n+1),None,suave,1); x=np.zeros(int(d*SR)); x[:len(ex)]=ex-ex.mean(); k=max(1,int(n*.18)); x2=x.copy(); x2[k:]-=.6*x[:-k]; y=lfilter([1],a,x2); y=y/np.abs(y).max(); y*=np.minimum(T(d)/.0015,1)*np.minimum((d-T(d))/.04,1); return y
def acorde(t,ns,d,g,des=.011):
    for j,m in enumerate(ns): M.pon(t+des*j,cuerda(m,d,dec=.9935),g*(.9+.2*rng.random()),-.25+.12*j)
def bajo(t,m,d,g=.5): x=cuerda(m,d,dec=.9975,suave=900); M.pon(t,F(x,None,1400)+.35*np.sin(2*np.pi*440*2**((m-69)/12)*T(d))*np.exp(-3*T(d)),g)
def huevo(t,g,d=.05): x=F(Z(d),5200,13000)*np.minimum(T(d)/.012,1)*np.exp(-T(d)*55); M.pon(t,x,g,.35)
def aro(t,g): d=.07; x=(np.sin(2*np.pi*1720*T(d))+.6*np.sin(2*np.pi*2480*T(d))+.3*F(Z(d),1500,6000))*np.exp(-T(d)*85); M.pon(t,x,g,-.3)
def chasquido(t,g): d=.12; x=F(Z(d),1400,4200)*(np.exp(-T(d)*70)+.6*np.exp(-np.abs(T(d)-.011)*420)); M.pon(t,x,g,.1)
Dm,G,Em,A,C=[53,57,60,64],[53,57,59,64],[52,55,59,62],[55,58,61,66],[52,55,59,62]
C=[52,59,62,67]
B=.25   # corchea
def comp(t0,ch,raiz,quinta,n=8,g=.20):
    pat=[0,1.5,3,5,6.5][:5]
    for p in pat:
        if p<n: acorde(t0+p*B,ch,.55 if p!=5 else .4,g*(1.12 if p==0 else .9))
    for p,m in ((0,raiz),(3,quinta),(4,quinta),(7,raiz)):
        if p<n: bajo(t0+p*B,m,.62,.46 if p in(0,4) else .30)
for k,(ch,r,q) in enumerate(((Dm,38,45),(G,43,38))): comp(2.5+2*k,ch,r,q)
comp(6.5,Em,40,47,4); comp(7.5,A,45,40,4); comp(8.5,Dm,38,45,4); comp(9.5,G,43,38,4)
acorde(10.5,C,2.0,.24,.02); bajo(10.5,36,1.9,.52); acorde(11.25,[55,59,64,67],1.4,.13,.03); acorde(0.0,[52,55,59,62],.5,.13); bajo(0.5,36,.6,.34); acorde(.5,C,.6,.17)
for i in range(32):
    t=2.5+i*B
    huevo(t,.20 if i%2 else .11); 
    if i%8 in (0,3,6): aro(t,.13)
    if i%4==2: chasquido(t,.22)
for t in (1.25,1.75): chasquido(t,.34)
# ---- efectos
def barre(d,lo=250,hi=2600,c=.5):
    t=T(d); n=Z(d); o=np.zeros_like(n)
    for k in range(7): fc=lo*(hi/lo)**(k/6); o+=F(n,fc*.7,fc*1.4)*np.exp(-((t/d-(.15+.7*k/6))/.17)**2)
    return o*np.sin(np.pi*np.minimum(t/d,1)**(.7/c*.5+.3))**1.2
def golpe(f=95,d=.28,r=.35): t=T(d); return (np.sin(2*np.pi*(f*t+.6*(1-np.exp(-t*30))))*np.exp(-t*19)+r*F(Z(d),None,1100)*np.exp(-t*48))*np.minimum(t/.0015,1)
def vidrio(f,d=.35): t=T(d); return sum(a*np.sin(2*np.pi*f*m*t+p)*np.exp(-t*k) for m,a,k,p in ((1,1,15,0),(2.32,.5,24,1),(4.1,.28,38,2),(5.9,.12,55,.4)))*np.minimum(t/.0008,1)
def pop(a=330,b=900,d=.09): t=T(d); return np.sin(2*np.pi*np.cumsum(a+(b-a)*np.minimum(t/.05,1))/SR)*np.exp(-t*42)*np.minimum(t/.002,1)
def plop(f=520,d=.16): t=T(d); return np.sin(2*np.pi*np.cumsum(f*(.55+1.3*(t/d)**1.5))/SR)*np.exp(-t*26)*np.minimum(t/.002,1)
def clic(d=.03,lo=1800,hi=9000): return F(Z(d),lo,hi)*np.exp(-T(d)*190)
def frota(d,f0,f1): t=T(d); f=f0+(f1-f0)*t/d; return (F(Z(d),2200,7000)*.8+.22*np.sin(2*np.pi*np.cumsum(f*(1+.012*np.sin(2*np.pi*70*t)))/SR))*np.sin(np.pi*t/d)**.6
# popote
d=.98; t=T(d); am=.5+.5*np.sign(np.sin(2*np.pi*np.cumsum(17+16*t/d)/SR))*np.abs(np.sin(2*np.pi*np.cumsum(17+16*t/d)/SR))**.6; sorbo=F(Z(d),350,900)*(1-t/d)+F(Z(d),700,2100)*(t/d)**.8+.5*F(Z(d),2500,5200)*(t/d)**2; E.pon(.20,sorbo*(.35+.65*am*np.clip((t-.25)/.4,0,1)+.0)*np.minimum(t/.08,1)*np.minimum((d-t)/.05,1),.42,XC)
E.pon(.92,barre(.36),.42,X(250))
R=np.random.default_rng(3)
for a,g in ((1.5,1),(1.75,.85),(2.0,1)):
    for j in range(6): E.pon(a+.018*j+R.uniform(0,.03),vidrio(R.uniform(2300,4300),.16),.10*g,XC+R.uniform(-.1,.1))
    E.pon(a,F(Z(.09),500,3000)*np.exp(-T(.09)*45),.20*g,XC)
E.pon(2.18,barre(.32,300,3200),.55,.5)
E.pon(2.5,golpe(150,.2,.5),.50,XB); E.pon(2.5,clic(.04,900,4000),.4,XB)
E.pon(2.72,golpe(78,.34),.75,XP); E.pon(2.80,pop(),.22,-.3)
d=1.22; t=T(d); res=np.zeros_like(t); n=Z(d); K=10
for k in range(K): fc=330*(1050/330)**(k/(K-1)); res+=F(n,fc*.86,fc*1.16)*np.exp(-((t/d-k/(K-1))/.11)**2)
bur=sum((lambda y:np.pad(y,(int(a*SR),0))[:len(t)] if True else 0)(np.pad(plop(R.uniform(380,900),.07),(0,len(t)))) for a in np.sort(R.uniform(.02,1.05,26)))
E.pon(3.04,(res*1.0+.16*F(Z(d),1800,6500)+.10*bur)*np.minimum(t/.05,1)*np.minimum((d-t)/.12,1),.34,XB)
E.pon(4.24,plop(760),.16,XB)
E.pon(4.34,barre(.24),.30,.4)
E.pon(4.58,golpe(118,.2,.3),.55,XP); E.pon(4.58,vidrio(1180,.22),.16,XP); E.pon(4.68,pop(420,1300,.08),.36,XP)
E.pon(4.74,barre(.2,400,2400),.22,.2)
for a in (4.90,5.15,5.40,5.65):
    x=F(Z(.13),2600,9500)*np.exp(-np.abs(T(.13)-.035)*42); E.pon(a-.03,x,.42,0); 
    q=np.zeros(int(.34*SR)); 
    for u in R.uniform(0,.24,60): i=int(u*SR); c=clic(.006,2500,11000); q[i:i+len(c)]+=c*R.uniform(.2,.8)
    E.pon(a+.27,q,.20,XB); E.pon(a+.34,plop(R.uniform(500,700),.12),.10,XB)
E.pon(6.13,golpe(120,.16,.2),.28,XP); E.pon(6.13,vidrio(1180,.18),.08,XP); E.pon(6.3,barre(.24),.28,.4)
def cruje(d,k): q=np.zeros(int(d*SR)); [q.__setitem__(slice(i:=int(u*SR*.6),i+len(c:=vidrio(R.uniform(1500,4200),.05))),q[i:i+len(c)]+c*R.uniform(.1,.5)*np.exp(-6*u)) for u in R.uniform(0,d,k)]; return q
for a,g in ((6.62,1.),(6.98,.55),(7.42,.55)): E.pon(a,golpe(62,.4,.5),.95*g,XP); E.pon(a,cruje(.34,34),.17*g,XP)
esc=[76,79,83,86,81,85,88,93]
for a,m,p in zip((6.80,6.92,7.04,7.22,7.34,7.48,7.62,7.74),esc,(-.55,-.2,-.45,-.6,-.25,-.4,-.6,-.2)): E.pon(a,vidrio(440*2**((m-69)/12),.4),.20,p); E.pon(a+.012,plop(R.uniform(300,520)),.34,XB); E.pon(a+.02,F(Z(.16),1500,7000)*np.exp(-T(.16)*30),.07,XB)
E.pon(7.99,clic(.05,700,5000),.75,XB); E.pon(8.0,golpe(170,.15,.4),.45,XB)
E.pon(8.0,vidrio(1318.5,.7),.13,.35); E.pon(8.12,vidrio(1975.5,.9),.13,.4)
for a,g in ((8.14,.55),(8.22,.45),(8.30,.4)): E.pon(a,golpe(96,.2),g*.7,.4)
E.pon(8.17,barre(.14,700,3500),.25,XB); E.pon(8.3,golpe(210,.09,.6),.40,XB); E.pon(8.295,clic(.03),.4,XB)
for a,dd,f0,f1 in ((8.50,.09,1500,1900),(8.60,.07,1900,1600),(8.70,.10,1450,2000),(8.81,.06,2000,1700),(8.92,.07,1600,2050),(9.01,.09,1950,1500),(9.12,.06,1500,1900),(9.20,.10,1700,2150)): E.pon(a,frota(dd,f0,f1),.13,XB)
E.pon(9.42,barre(.42,220,2400),.55,-.2)
for a,f in ((10.0,72),(10.25,88),(10.5,102)): E.pon(a-.36,barre(.3,500,2600),.20,.1); E.pon(a,golpe(f,.3),.80,X(290)); E.pon(a,F(Z(.08),700,2600)*np.exp(-T(.08)*60),.28,X(290)); E.pon(a+.07,pop(520,1200,.07),.22,X(290))
E.pon(10.5,vidrio(1180,.2),.08,X(166)); E.pon(10.5,cruje(.2,10),.06,X(430))
E.pon(10.76,pop(),.34,X(320))
# ---- sala corta y mezcla
ir=Z(.5)*np.exp(-T(.5)*11); ir=np.stack([F(ir,300,6000),F(Z(.5)*np.exp(-T(.5)*11),300,6000)],1); ir/=np.sqrt((ir**2).sum(0))
def sala(b,w): L=np.concatenate([b,b]); r=np.stack([fftconvolve(L[:,k],ir[:,k])[:len(L)] for k in (0,1)],1)[N:]; return b+w*r
m=sala(M.b,.20); e=sala(E.b,.10); env=np.abs(e).max(1); env=np.maximum(lfilter([.0006],[1,-.9994],env),0); duck=1/(1+2.2*env/ max(env.max(),1e-6)); m*=duck[:,None]
gm=float(sys.argv[1]) if len(sys.argv)>1 else .62; gt=float(sys.argv[2]) if len(sys.argv)>2 else 1.2
def guarda(n,x): x=np.clip(x,-1,1); w=wave.open(n,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
mix=(gm*m+e)*gt; lim=lambda x:.86*np.tanh(x/.86); guarda('mezcla.wav',lim(mix)); guarda('efectos.wav',lim(e*gt)); guarda('musica.wav',lim(gm*m*gt))
print('pico',np.abs(lim(mix)).max().round(3),'rms musica/efectos',np.sqrt((gm*m*gt)**2).mean().round(4),np.sqrt((e*gt)**2).mean().round(4),'salto del bucle',np.abs(mix[0]-mix[-1]).max().round(4))
