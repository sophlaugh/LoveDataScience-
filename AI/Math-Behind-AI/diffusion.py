"""Learn epsilon on a synthetic 2-D heart; sample via DDPM posterior variance."""
import numpy as np
from optimize import Adam

def heart(n,rng):
    t=rng.uniform(0,2*np.pi,n)
    return np.column_stack((16*np.sin(t)**3,
            13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t)))/12

class Diffusion:
    def __init__(self,T=100,width=64,seed=5):
        self.T=T
        # End close to isotropic noise, with a simple linear beta schedule.
        self.beta=np.linspace(.001,.1,T)
        self.alpha=1-self.beta; self.abar=np.cumprod(self.alpha)
        self.rng=np.random.default_rng(seed)
        self.p={}
        for i,(a,b) in enumerate(((5,width),(width,width),(width,2))):
            self.p[f"W{i}"]=self.rng.normal(0,np.sqrt(2/(a+b)),(a,b))
            self.p[f"b{i}"]=np.zeros(b)
    def corrupt(self,x,t,eps):
        a=self.abar[t,None]
        return np.sqrt(a)*x+np.sqrt(1-a)*eps
    def features(self,x,t):
        u=t/(self.T-1)
        return np.column_stack((x,u,np.sin(np.pi*u),np.cos(np.pi*u)))
    def predict(self,x,t):
        h=self.features(x,t); activ=[h]
        for i in range(3):
            h=h@self.p[f"W{i}"]+self.p[f"b{i}"]
            if i<2: h=np.tanh(h)
            activ.append(h)
        return h,activ
    def loss_grad(self,x,t,eps):
        pred,a=self.predict(self.corrupt(x,t,eps),t)
        loss=np.mean((pred-eps)**2); d=2*(pred-eps)/pred.size
        g={}
        for i in reversed(range(3)):
            g[f"W{i}"]=a[i].T@d; g[f"b{i}"]=d.sum(axis=0)
            if i: d=(d@self.p[f"W{i}"].T)*(1-a[i]**2)
        return float(loss),g
    def train(self,steps=3500,batch=128):
        opt=Adam(self.p,lr=.002); history=[]
        for _ in range(steps):
            x=heart(batch,self.rng); t=self.rng.integers(0,self.T,batch)
            loss,g=self.loss_grad(x,t,self.rng.normal(size=x.shape))
            opt.step(self.p,g); history.append(loss)
        return np.array(history)
    def sample(self,n=800,seed=23,record=False):
        rng=np.random.default_rng(seed); x=rng.normal(size=(n,2)); snapshots=[x.copy()]
        for t in reversed(range(self.T)):
            eps,_=self.predict(x,np.full(n,t))
            mu=(x-self.beta[t]/np.sqrt(1-self.abar[t])*eps)/np.sqrt(self.alpha[t])
            if t:
                variance=self.beta[t]*(1-self.abar[t-1])/(1-self.abar[t])
                x=mu+np.sqrt(variance)*rng.normal(size=x.shape)
            else: x=mu
            if record and (t%25==0): snapshots.append(x.copy())
        return (x,snapshots) if record else x

if __name__=="__main__":
    m=Diffusion(); h=m.train()
    x=m.sample()
    print("Average training MSE",h[:100].mean(),"->",h[-100:].mean())
    print("Generated new points:",x.shape,"finite:",np.isfinite(x).all())
