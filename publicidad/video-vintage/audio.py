"""Voz (ElevenLabs, Marisol) + musica y efectos originales hechos por codigo, alineados a film.py. 120 pulsos/min."""
import numpy as np, wave, subprocess
from scipy.signal import butter,sosfilt,lfilter,fftconvolve
SR=48000; D=32.5; N=int(SR*D); rng=np.random.default_rng(9)
T=lambda d:np.arange(int(d*SR))/SR; Z=lambda d:rng.standard_normal(int(d*SR))
def F(x,lo=None,hi=None,o=2): return sosfilt(butter(o,[lo,hi] if lo and hi else lo or hi,'band' if lo and hi else 'high' if lo else 'low',fs=SR,output='sos'),x)
class Pista:
    def __init__(s): s.b=np.zeros((N+4*SR,2))
    def pon(s,t,x,g=1.,pan=0.):
        i=int(round(t*SR)); x=x[:len(s.b)-i]; s.b[i:i+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4)*1.414; s.b[i:i+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)*1.414
M,E=Pista(),Pista(); Hz=lambda m:440*2**((m-69)/12)
def cuerda(m,d,dec=.996,suave=3500):
    P=SR/Hz(m); n=int(P-1.0); fr=P-1.0-n; h=np.convolve([.5,.5],[1-fr,fr])*dec; a=np.zeros(n+3); a[0]=1; a[n:n+3]-=h
    ex=F(rng.uniform(-1,1,n+1),None,suave,1); x=np.zeros(int(d*SR)); x[:len(ex)]=ex-ex.mean(); k=max(1,int(n*.18)); x2=x.copy(); x2[k:]-=.6*x[:-k]; y=lfilter([1],a,x2); y/=np.abs(y).max(); return y*np.minimum(T(d)/.0015,1)*np.minimum((d-T(d))/.04,1)
def acorde(t,ns,d,g,des=.012):
    for j,m in enumerate(ns): M.pon(t+des*j,cuerda(m,d,.9935),g*(.9+.2*rng.random()),-.25+.12*j)
def bajo(t,m,d=.6,g=.5): x=cuerda(m,d,.9975,900); M.pon(t,F(x,None,1400)+.35*np.sin(2*np.pi*Hz(m)*T(d))*np.exp(-3*T(d)),g)
def marimba(t,m,g=.2,d=.7): f=Hz(m); x=(np.sin(2*np.pi*f*T(d))*np.exp(-T(d)*7)+.35*np.sin(2*np.pi*f*3.93*T(d))*np.exp(-T(d)*26)+.1*np.sin(2*np.pi*f*9.5*T(d))*np.exp(-T(d)*60))*np.minimum(T(d)/.001,1); M.pon(t,x,g,.25)
def guiro(t,d,g): x=F(Z(d),2400,7500)*(np.sin(2*np.pi*(34+26*T(d)/d)*T(d))>.1)*np.sin(np.pi*T(d)/d)**.5; M.pon(t,x,g,-.35)
def escobilla(t,g,d=.09): M.pon(t,F(Z(d),3500,11000)*np.minimum(T(d)/.01,1)*np.exp(-T(d)*38),g,.3)
def bloque(t,f=1500,g=.2): d=.08; E.pon(t,(np.sin(2*np.pi*f*T(d))+.5*np.sin(2*np.pi*f*1.47*T(d)))*np.exp(-T(d)*75),g,0)
B=.5
CH=dict(Am=([57,60,64,67],33,40),Dm=([57,60,62,65],38,45),E7=([56,59,62,64],40,47),C=([55,60,64,67],36,43),A7=([55,58,61,64],33,40),G7=([55,59,62,65],43,38),F=([57,60,65,69],41,36),C6=([57,60,64,67],36,43))
def compas(t0,c,g=.17,n=4,lleno=True):
    ns,r,q=CH[c]
    for p in (0,1.5,2.5,3): 
        if p<n: acorde(t0+p*B,ns,.42,g*(1.1 if p==0 else .85))
    for p,m in ((0,r),(1.5,q),(2,q),(3,r)):
        if p<n: bajo(t0+p*B,m,.55,.42 if p in(0,2) else .28)
    if lleno:
        for p in range(n): guiro(t0+p*B,.16 if p%2==0 else .07,.10); escobilla(t0+(p+.5)*B,.13)
        if n==4: escobilla(t0+3*B,.2); escobilla(t0+3.5*B,.2)
# noche: menor y quieta
for k,c in enumerate(('Am','Dm')): 
    ns,r,q=CH[c]; bajo(.0+2*k,r,1.4,.45); acorde(.5+2*k,ns,1.4,.13,.05); bajo(1.0+2*k,q,.8,.3); escobilla(1.5+2*k,.1)
for t,m in ((1.,76),(1.25,75),(1.5,76),(3.,77),(3.25,76),(3.5,74)): marimba(t,m,.10)
acorde(4.,CH['E7'][0],.5,.15,.03)
# el reloj: tictac y bajo que camina
for i in range(4): bajo(4.5+i*B,[33,33,36,33][i],.4,.36)
acorde(6.5,[45,51,57,60],1.2,.26,.0); bajo(6.5,33,1.2,.6)
for i in range(7): bajo(7.+i*B,[33,34,35,36,37,38,39][i],.4,.42)
i,t=0,6.5
while t<10.35: bloque(t,1750 if i%2==0 else 1250,.20); i+=1; t+=B if t<8. else B/2 if t<9.5 else B/4
# la tienda: mayor y con todo
for k,c in enumerate(('C','A7','Dm','G7','C','A7','Dm','G7','F','C6')):
    t=10.5+2*k
    if t<28.4: compas(t,c)
mel=[(0,76),(.5,79),(1.,81),(1.5,79),(2.5,76),(3.,72), (4,73),(4.5,76),(5.,79),(5.5,76),(7,73), (8,77),(8.5,81),(9,84),(9.5,81),(10.5,77),(11,74), (12,71),(12.5,74),(13,77),(13.5,74),(15,71)]
for p,m in mel:
    marimba(10.5+p*B,m,.13)
    if 18.5+p*B<26.4: marimba(18.5+p*B,m,.13)
for p,m in ((0,81),(.5,84),(1.5,81),(2,77),(3,81),(4,79),(4.5,76),(5.5,72)): marimba(26.5+p*B,m,.12)
compas(30.5-.0,'C',n=0); acorde(28.5,CH['F'][0],.8,.17); bajo(28.5,41,.8,.45); acorde(29.5,CH['G7'][0],.8,.18); bajo(29.5,43,.8,.45); guiro(29.5,.16,.1); guiro(30.,.16,.1)
acorde(30.5,[48,55,60,64,69],2.,.24,.02); bajo(30.5,36,2.,.55); marimba(30.5,84,.16); marimba(30.75,88,.12); marimba(31.,91,.12,1.2)
# ---- efectos
def golpe(f=95,d=.28,r=.35): t=T(d); return (np.sin(2*np.pi*(f*t+.6*(1-np.exp(-t*30))))*np.exp(-t*19)+r*F(Z(d),None,1100)*np.exp(-t*48))*np.minimum(t/.0015,1)
def sellar(t,g=.4): E.pon(t+.12,golpe(120,.2,.7),g); E.pon(t+.12,F(Z(.05),900,5000)*np.exp(-T(.05)*110),g*.45)
def barre(d,lo=250,hi=2600):
    t=T(d); n=Z(d); o=np.zeros_like(n)
    for k in range(7): fc=lo*(hi/lo)**(k/6); o+=F(n,fc*.7,fc*1.4)*np.exp(-((t/d-(.15+.7*k/6))/.17)**2)
    return o*np.sin(np.pi*np.minimum(t/d,1))**.8
def loza(f,d=.4): t=T(d); return sum(a*np.sin(2*np.pi*f*m*t+p)*np.exp(-t*k) for m,a,k,p in ((1,1,13,0),(2.32,.5,22,1),(4.1,.25,36,2)))*np.minimum(t/.0008,1)
for t in (0,1.75,4.5,5.75,8.,9.5,10.6,12.6,14.05,15.3,16.35,17.9,19.7,21.,22.05,23.1,23.9,25.,26.25,27.2,28.3,28.55,29.5): sellar(t,.26)
for t in np.arange(.1,4.1,.383): E.pon(t,golpe(170,.07,1.2),.13,-.6+.13*t)
for t in np.arange(25.1,28.3,.499): E.pon(t,golpe(170,.07,1.2),.12,.2)
E.pon(6.1,barre(.22,700,3500),.4); E.pon(6.38,golpe(58,.5,.5),.7)
c=T(.9); campana=(np.sin(2*np.pi*2310*c)+.7*np.sin(2*np.pi*3170*c))*(np.sin(2*np.pi*24*c)>-.2)*np.exp(-c*3.2); E.pon(6.5,campana,.06); E.pon(8.02,campana[:int(.5*SR)],.05); E.pon(8.17,golpe(110,.25),.45,.5)
E.pon(10.08,barre(.32,2600,250),.4); E.pon(10.42,barre(.32),.4); E.pon(10.62,barre(.4,400,1800),.2)
for t,f in ((10.75,1760),(10.93,2217)): E.pon(t,loza(f,.8),.10,-.4)          # campanita de la puerta
E.pon(12.5,barre(.25,400,2000),.22); E.pon(14.28,barre(.22,2400,300),.3,.3); E.pon(14.5,golpe(66,.4,.6),.85,.3); E.pon(14.5,F(Z(.25),2500,9000)*np.exp(-T(.25)*22),.10,.3)
h=T(3.1); her=F(Z(3.1),250,900)*.5+F(Z(3.1),3000,8000)*.12; bur=np.zeros(len(h))
for u in rng.uniform(0,2.9,46): q=T(.07); i=int(u*SR); b=np.sin(2*np.pi*(rng.uniform(260,620)*q+900*q*q))*np.exp(-q*40); bur[i:i+len(b)]+=b*rng.uniform(.3,1)
E.pon(17.8,(her+.5*bur)*np.minimum(h/.1,1)*np.minimum((3.1-h)/.2,1),.15)
for j in range(4): E.pon(20.95+j*.09+.1,loza(1050+j*130,.35),.13,(-.4,.4)[j%2]); E.pon(20.95+j*.09+.1,golpe(150,.12),.25,(-.4,.4)[j%2])
for u in np.sort(rng.uniform(22.3,23.6,17)): E.pon(u,loza(rng.uniform(2100,3600),.14),.05,rng.uniform(-.5,.5))
for j in range(4): E.pon(23.9+j*.05,loza(1500+j*220,.5),.07,(-.4,.4)[j%2])
E.pon(28.3,barre(.3),.3,-.3); E.pon(29.1,golpe(72,.35,.5),.8); E.pon(30.1,golpe(300,.1),.3); E.pon(30.13,loza(2640,.6),.06)
# ---- mezcla: la musica suena a disco viejo, la voz limpia encima
mu=M.b[:N]; mono=mu.mean(1,keepdims=True); mu=.6*mono+.4*mu; mu=np.stack([np.tanh(1.6*F(F(mu[:,k],150,None),None,6200))/1.6 for k in (0,1)],1)
w=np.arange(N)+SR*.0009*np.sin(2*np.pi*.55*np.arange(N)/SR); mu=np.stack([np.interp(w,np.arange(N),mu[:,k]) for k in (0,1)],1)
cr=np.zeros(N); i=rng.integers(0,N,330); cr[i]=rng.uniform(-1,1,330)**3; cr=F(cr,900,7000)*1.1+F(rng.standard_normal(N),500,5000)*.0016
v=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i','voz1.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
FR=[(0,3.62,.35),(4.44,7.42,4.6),(7.76,10.2,8.),(10.57,14.02,10.6),(14.42,17.68,14.2),(18.02,20.68,17.9),(21.05,22.9,21.),(23.14,24.7,23.1),(25.05,28.14,25.1),(28.49,31.05,28.5)]
vo=np.zeros(N)
for a,b,t in FR: x=v[int(a*SR):int(b*SR)].copy(); f=int(.012*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); i=int(t*SR); vo[i:i+len(x)]+=x
vo=F(vo,85,None); vo=vo/np.sqrt((vo[np.abs(vo)>.01]**2).mean())*.15; vo=vo+.18*F(vo,2500,6000)
env=lfilter([.0004],[1,-.9996],np.abs(vo)); du=1/(1+2.3*np.minimum(env/.06,1)); e2=E.b[:N]; de=1/(1+.7*np.minimum(env/.06,1))
fin=np.minimum((D-np.arange(N)/SR)/.35,1)[:,None]
mix=(1.05*mu*du[:,None]+.62*e2*de[:,None]+cr[:,None]*.5+vo[:,None]*1.25)*fin
def lim(x): p=.86; return p*np.tanh(x/p)
for n,x in (('mezcla',mix),('solo_voz',np.repeat(vo[:,None]*1.25,2,1)),('fondo',(1.05*mu*du[:,None]+.62*e2*de[:,None]+cr[:,None]*.5)*fin)):
    x=lim(x*1.12); f=wave.open(n+'.wav','wb'); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes()); f.close()
