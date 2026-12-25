import numpy as np,wave
R=44100;D=[3.3,3.2,3.7,3.7,3.2,2.6,2.8];T=sum(D);n=int(T*R);o=np.zeros(n+R*2);g=np.random.default_rng(3)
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
db=np.cumsum([0]+D)
for i,t in enumerate(db[:-1]): met(t,boum(),.75);met(max(0,t-.18),souffle(.42),.55)
for t in(db[1]+.25,db[2]+1.45,db[3]+1.05,db[4]+.15): met(t,bip(),.28)
for t in(db[1]+1.2,db[2]+1.6,db[3]+2.0,db[4]+.5): met(t,souffle(.3,900,4200),.35)
for t,d in((.45,1.1),(1.8,1.0),(db[2]+.1,1.2),(db[4]+1.4,1.0),(db[5]+.1,.9),(db[5]+1.17,.8)): met(t,souffle(d,160,900),.35)
for t in(2.75,db[4]+2.45,db[5]+2.0): met(t,clang(),.3)
# pulsation discrète, 100 battements par minute
for k in range(int((T-2.8)/.6)): met(k*.6,boum(70,.3),.20)
t=np.arange(n)/R;o=o[:n]+.035*np.sin(2*np.pi*55*t)*(1+.4*np.sin(2*np.pi*.4*t));o*=np.minimum(1,(T-t)/.6);o=np.tanh(o*1.1);o=o/abs(o).max()*.8
w=wave.open('son.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((o*32767).astype(np.int16).tobytes())
