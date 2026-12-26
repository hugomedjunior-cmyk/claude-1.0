"""Cafe soluble que cae en leche fria: fluido 2D (vorticidad y funcion de corriente) con flotabilidad. Una textura por cuadro, 60 fps."""
import numpy as np, cv2, sys
from scipy.fft import dstn, idstn
W,H=224,400; T0,T1=4.5,9.6; FPS=60; SUB=2
rng=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 5)
X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
kx=2*np.cos(np.pi*(np.arange(W-2)+1)/(W-1))-2; ky=2*np.cos(np.pi*(np.arange(H-2)+1)/(H-1))-2; L=kx[None]+ky[:,None]
dx=lambda f:cv2.Sobel(f,cv2.CV_32F,1,0,ksize=3,scale=.125); dy=lambda f:cv2.Sobel(f,cv2.CV_32F,0,1,ksize=3,scale=.125)
def vel(w):
    p=np.zeros((H,W),np.float32); p[1:-1,1:-1]=idstn(dstn(-w[1:-1,1:-1],type=1)/L,type=1); return dy(p),-dx(p)
def adv(f,u,v,dt):
    u2=cv2.remap(u,X-.5*dt*u,Y-.5*dt*v,1,borderMode=1); v2=cv2.remap(v,X-.5*dt*u,Y-.5*dt*v,1,borderMode=1); return cv2.remap(f,X-dt*u2,Y-dt*v2,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
SAC=[5.2,5.45,5.7,5.95]; HIELO=[(6.80,.24),(6.92,.76),(7.04,.5),(7.22,.2),(7.34,.8),(7.48,.5),(7.62,.35),(7.74,.7)]
w=np.zeros((H,W),np.float32); c=w.copy(); n=int(round((T1-T0)*FPS)); out=np.zeros((n,H,W),np.uint8); dt=1/SUB
R=cv2.GaussianBlur(rng.standard_normal((H,W)).astype(np.float32),(0,0),6); R/=R.std(); G=2.6
for i in range(n):
  for q in range(SUB):
    t=T0+(i+q/SUB)/FPS
    for k,s in enumerate(SAC):
        if s<=t<s+.14:
            for j in range(3):
                x0=W*(.13+.74*((k*.37+j*.31+.09)%1)); r=5+3.5*((k+2*j)%3); c=np.maximum(c,np.exp(-((X-x0)**2/(2*r*r)+(Y-5)**2/30)))
    if t>5.3: top=np.clip((t-5.3)/.7,0,1)*(.5+.5*np.cos(np.pi*np.clip(Y[:60]/(38+9*R[:60]).clip(14,60),0,1)))*(1. if t<7.8 else 0.); c[:60]=np.maximum(c[:60],top)
    g=G*(1. if t<7.6 else max(0,1-(t-7.6)/1.1)); w+=dt*g*.030*dx(c)*8
    for th,xh in HIELO:
        if th<=t<th+.09: w+=dt*.055*dx(np.exp(-((X-W*xh)**2/(2*15**2)+(Y-22)**2/(2*20**2))))*8
    u,v=vel(w); m=float(np.hypot(u,v).max()); 
    w=adv(w,u,v,dt); c=np.clip(adv(c,u,v,dt),0,1)
    w=w*(.996 if t<7.8 else .965)**dt; w=w+.10*dt*(cv2.GaussianBlur(w,(0,0),1.)-w); c=c+(.05 if t<7.6 else .22)*dt*(cv2.GaussianBlur(c,(0,0),1.)-c)
    piso=np.clip((Y-H*.66)/(H*.16),0,1); w*=1-.10*dt*piso
  b=cv2.GaussianBlur(c[:,::-1],(0,0),9); d=1-(1-.90*c)*(1-.62*b*np.clip((t-5.25)/1.2,0,1)); out[i]=np.round(np.clip(d,0,1)*255)
  if i%60==0: print(i,round(m,2),end=' | ')
np.save(f'cafe{sys.argv[1]}.npy',out)
P=np.array([[0,251,241,227],[.07,244,226,201],[.2,226,192,150],[.4,182,127,78],[.62,126,72,37],[.85,76,38,17],[1,47,22,11]])
def tinta(c): return np.stack([np.interp(c,P[:,0],P[:,k]) for k in (3,2,1)],-1).astype(np.uint8)
