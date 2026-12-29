# Genera las pistas de efectos de los dos motion graphics, con los mismos tiempos que motion.html
import numpy as np, wave, os
SR=48000; rng=np.random.default_rng(7); D=os.path.dirname(os.path.abspath(__file__))
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def band(x,lo,hi):
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); m=1/(1+(lo/np.maximum(f,1))**6)/(1+(f/hi)**6); return np.fft.irfft(F*np.sqrt(m),len(x))
def bell(f=1180,d=.9):          # campanita de la puerta
    n=int(SR*2.2); t=np.arange(n)/SR
    return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/(d*q)) for r,a,q in [(1,1,1),(2.01,.5,.6),(2.76,.42,.45),(5.4,.2,.2),(1.004,.6,.9)])*np.minimum(t/.002,1)*.3
def coin(f=3900):
    n=int(SR*.5); t=np.arange(n)/SR
    return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/q) for r,a,q in [(1,1,.09),(1.48,.7,.07),(2.13,.5,.04)])*np.minimum(t/.001,1)*.3
def tick():                     # un golpe de la impresora de tickets
    n=int(SR*.05); return band(rng.normal(size=n),1500,5200)*env(n,.001,.009)*.8
def thud():
    n=int(SR*1.6); t=np.arange(n)/SR; f=38+75*np.exp(-t/.07)
    return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.42)+band(rng.normal(size=n),60,900)*np.exp(-t/.05)*.5)*np.minimum(t/.002,1)
class Mix:
    def __init__(s,dur): s.b=np.zeros((int(SR*dur),2))
    def add(s,x,t,g=1,pan=0):
        i=int(t*SR); 
        if i<0: x=x[-i:]; i=0
        m=min(len(x),len(s.b)-i)
        if m>0: s.b[i:i+m,0]+=x[:m]*g*np.cos((pan+1)*np.pi/4)*1.2; s.b[i:i+m,1]+=x[:m]*g*np.sin((pan+1)*np.pi/4)*1.2
    def save(s,name):
        b=s.b/ max(1e-9,np.abs(s.b).max())*10**(-3/20); n=int(.05*SR); b[-n:]*=np.linspace(1,0,n)[:,None]
        w=wave.open(os.path.join(D,name),'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((b*32767).astype('<i2').tobytes()); w.close()
A=Mix(10.8)
for b,y,d in [(1.2,1,1.1),(4.8,2,.55),(5.4,3,.55),(6,4,.55),(6.6,5,.9)]:
    A.add(bell(),b,.55); A.add(coin(3700+y*90),b+.24,.45,-.7); A.add(coin(4300+y*90),b+.34,.3,-.6)
    for k in range(12): A.add(tick(),b+.05+k*d/12,.25+.09*y,.7)
A.add(thud(),7.5,.55,.2)          # el ticket topa con el borde de la pantalla
A.save('MG-1-escena-4.wav')
B=Mix(11.4)
for i in range(5):
    b=.3+.3*i; B.add(bell(),b,.42); B.add(coin(4100+i*120),b+.2,.45,-.7)
C,P=3.6,.6; HIT=C+5*P
for i in range(1,6): B.add(bell(1180*1.0595**i,.5),C+P*i,.4,.2)
for m in range(1,61): B.add(tick(),C+P*m/12,.3+.6*(m/60)**2,.6)     # doce golpes por año
n=int(SR*(HIT-C)); t=np.arange(n)/n
r=np.zeros(n); N=rng.normal(size=n)
for lo in range(8):
    c=(lo+.5)/8; r+=band(N,250*2**(4*c)*.8,250*2**(4*c)*1.4)*np.exp(-((t-c)/.11)**2)
B.add(r*(t**1.7)*.9,C,.55); f=70*2**(2.2*t); B.add(np.sin(2*np.pi*np.cumsum(f)/SR)*t**2*.5,C,.5)
B.b[int((HIT-.07)*SR):int(HIT*SR)]*=np.linspace(1,0,int(HIT*SR)-int((HIT-.07)*SR))[:,None]**2   # hueco antes del golpe
B.add(thud(),HIT,1.25)
n=int(SR*1.2); t=np.arange(n)/n; B.add(band(rng.normal(size=n),200,1600)*np.sin(np.pi*t)**2,8.4,.35)
B.add(coin(3600),9.6,.4,-.7)
B.save('MG-2-escena-6.wav')
