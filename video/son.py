import numpy as np,soundfile as sf
R=44100;D=[3.1,3.35,2.95,4.75,4.6,3.9];T=sum(D);n=int(T*R);o=np.zeros(n+R*2);g=np.random.default_rng(3)
def met(t,s,v=1): i=int(t*R);o[i:i+len(s)]+=s*v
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
db=np.cumsum')].replace('D=[3.3,3.2,3.7,3.7,3.2,2.6,2.8]','D=[3.1,3.35,2.95,4.75,4.6,3.9]'))
db=np.cumsum([0]+D)
for i,t in enumerate(db[:-1]):met(t,boum(),.6);met(max(0,t-.18),souffle(.42),.45)
met(.15,souffle(.8,160,900),.3);met(1.45,boum(60,.5),.5)
met(db[1]+.7,bip(330,.4),.35);met(db[1]+1.25,souffle(.6,160,900),.3);met(db[1]+1.95,bip(),.3)
met(db[2]+.55,bip(),.25);met(db[2]+1.3,souffle(.3,900,4200),.3)
for k in range(3):met(db[3]+.1+k*.72,bip(900+180*k,.2),.3);met(db[3]+.1+k*.72,souffle(.7,160,900),.3);met(db[3]+.1+k*.72,boum(80,.25),.3)
met(db[3]+2.51,boum(110,.8),.8);met(db[3]+2.51,clang(),.6);met(db[3]+2.55,bip(1600,.5),.3)
met(db[4],souffle(.55,300,2200),.5);met(db[4]+1.75,souffle(.5,500,3000),.4);met(db[4]+2,bip(),.25);met(db[4]+3,bip(1500),.25);met(db[5]+.7,bip(1700,.5),.2)
for k in range(int(T/.6)):met(k*.6,boum(70,.3),.22)
t=np.arange(n)/R;o=o[:n]+.03*np.sin(2*np.pi*55*t)*(1+.4*np.sin(2*np.pi*.4*t))
V=np.zeros(n)
for k,q in(('1a',.12),('1b',2.0),('2',db[1]+.15),('3',db[2]+.15),('4a',db[3]+.1),('4b',db[3]+2.2),('5a',db[4]+.12),('5b',db[4]+1.85),('6',db[5]+.2)):
    a,_=sf.read(f'voix/{k}.wav');a=a/np.sqrt(np.mean(a[abs(a)>.03]**2))*.17;i=int(q*R);a=a[:n-i];V[i:i+len(a)]+=a;print(k,round(q,2),round(q+len(a)/R,2))
env=np.convolve(abs(V),np.ones(8000)/8000,'same');duck=1-.6*np.clip(env/.05,0,1);m=np.tanh(o*1.05)*.42*duck+V*1.55;m*=np.minimum(1,(T-t)/.5);m=np.tanh(m*1.1);m=m/abs(m).max()*.89;sf.write('son.wav',m,R)
