"""Sons synthétisés et mixage de la voix, communs à toutes les vidéos"""
import numpy as np,soundfile as sf
R=44100;g=np.random.default_rng(3)
tt=lambda d:np.arange(int(d*R))/R
def boum(f=95,d=.7): t=tt(d);return np.sin(2*np.pi*(38*t+(f-38)/9*(1-np.exp(-9*t))))*np.exp(-5.5*t)
def souffle(d=.5,a=300,b=2600):
    t=tt(d);x=g.standard_normal(len(t));y=np.zeros_like(x);lp=0;bp=0
    fc=a+(b-a)*np.sin(np.pi*t/d)**2
    for i in range(len(x)):
        k=2*np.sin(np.pi*fc[i]/R);lp+=k*bp;hp=x[i]-lp-.7*bp;bp+=k*hp;y[i]=bp
    return y*np.sin(np.pi*t/d)**1.6*.35
def bip(f=1250,d=.35): t=tt(d);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.5*t))*np.exp(-16*t)*.5
def clang(): t=tt(.5);return sum(np.sin(2*np.pi*f*t)*np.exp(-k*t) for f,k in((523,13),(1187,17),(1931,22),(2750,26)))*.18
def mixe(T,effets,voix,sortie):
    """effets : [(temps,son,volume)] ; voix : [(fichier,temps)]"""
    n=int(T*R);o=np.zeros(n+R*2);V=np.zeros(n);t=np.arange(n)/R
    for q,s,v in effets:i=int(max(0,q)*R);s=s[:len(o)-i];o[i:i+len(s)]+=s*v
    o=o[:n]+.03*np.sin(2*np.pi*55*t)*(1+.4*np.sin(2*np.pi*.4*t))
    for f,q in voix:a,_=sf.read(f);a=a/np.sqrt(np.mean(a[abs(a)>.03]**2))*.17;i=int(q*R);a=a[:n-i];V[i:i+len(a)]+=a;print(f,round(q,2),round(q+len(a)/R,2))
    env=np.convolve(abs(V),np.ones(8000)/8000,'same');m=np.tanh(o*1.05)*.42*(1-.6*np.clip(env/.05,0,1))+V*1.55;m*=np.minimum(1,(T-t)/.5);m=np.tanh(m*1.1);sf.write(sortie,m/abs(m).max()*.89,R)
