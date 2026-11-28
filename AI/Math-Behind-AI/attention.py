"""Single-head causal next-token decoder, manually differentiated NumPy."""
import numpy as np
from optimize import Adam

def softmax(x):
    e=np.exp(x-np.max(x,axis=-1,keepdims=True))
    return e/e.sum(axis=-1,keepdims=True)

def attention(Q,K,V,causal=True):
    scores=Q@np.swapaxes(K,-1,-2)/np.sqrt(Q.shape[-1])
    if causal:
        mask=np.triu(np.ones(scores.shape[-2:],dtype=bool),1)
        scores=np.where(mask,-np.inf,scores)
    A=softmax(scores)
    return A@V,A

class Decoder:
    """One head, residual, learned positions and output projection; no MLP/layer norm."""
    def __init__(self,vocab,context=6,d=16,seed=7):
        self.vocab=vocab; self.context=context; self.d=d
        rng=np.random.default_rng(seed)
        self.p={k:rng.normal(0,.15,shape) for k,shape in {
            "E":(vocab,d),"P":(context,d),"Q":(d,d),"K":(d,d),
            "V":(d,d),"O":(d,vocab)}.items()}
    def forward(self,ids):
        p=self.p
        X=p["E"][ids]+p["P"][:ids.shape[1]]
        Q,K,V=(X@p[k] for k in ("Q","K","V"))
        Y,A=attention(Q,K,V)
        H=X+Y; logits=H@p["O"]
        return logits,(X,Q,K,V,A,H)
    def loss_grad(self,ids,targets):
        logits,(X,Q,K,V,A,H)=self.forward(ids); p=self.p
        prob=softmax(logits)
        logp=logits-np.max(logits,axis=-1,keepdims=True)
        logp-=np.log(np.exp(logp).sum(axis=-1,keepdims=True))
        loss=-np.take_along_axis(logp,targets[...,None],axis=-1).mean()
        dl=prob.copy()
        dl[np.arange(ids.shape[0])[:,None],np.arange(ids.shape[1])[None,:],targets]-=1
        dl/=ids.size
        def flat(v): return v.reshape(-1,v.shape[-1])
        grads={"O":flat(H).T@flat(dl)}
        dh=dl@p["O"].T
        dA=dh@V.swapaxes(-1,-2); dV=A.swapaxes(-1,-2)@dh
        ds=A*(dA-(dA*A).sum(axis=-1,keepdims=True))
        dQ=ds@K/np.sqrt(self.d)
        dK=ds.swapaxes(-1,-2)@Q/np.sqrt(self.d)
        dx=dh.copy()
        for name,g in (("Q",dQ),("K",dK),("V",dV)):
            grads[name]=flat(X).T@flat(g)
            dx+=g@p[name].T
        grads["E"]=np.zeros_like(p["E"])
        np.add.at(grads["E"],ids,dx)
        grads["P"]=np.zeros_like(p["P"])
        grads["P"][:ids.shape[1]]=dx.sum(axis=0)
        return float(loss),grads
    def generate(self,ids,n=8):
        ids=list(ids)
        for _ in range(n):
            logits,_=self.forward(np.array([ids[-self.context:]]))
            ids.append(int(np.argmax(logits[0,-1])))
        return ids

def example(steps=350,seed=7):
    sentence="i love data science we love math and art".split()
    words=list(dict.fromkeys(sentence))
    # Synthetic repeating token stream, separate windows; not a language benchmark.
    stream=np.tile([words.index(w) for w in sentence],200)
    rng=np.random.default_rng(seed)
    model=Decoder(len(words),context=6,seed=seed)
    opt=Adam(model.p,lr=.02)
    def batch():
        idx=rng.integers(0,len(stream)-7,32)[:,None]+np.arange(7)
        seq=stream[idx]; return seq[:,:-1],seq[:,1:]
    x,y=batch(); initial=model.loss_grad(x,y)[0]
    for _ in range(steps):
        x,y=batch(); _,g=model.loss_grad(x,y); opt.step(model.p,g)
    final=model.loss_grad(x,y)[0]
    return model,words,initial,final

if __name__=="__main__":
    model,words,a,b=example()
    print("Cross-entropy",a,"->",b)
    print("Generated:", " ".join(words[i] for i in model.generate([0])))
