import unittest
import numpy as np
from logistic import sigmoid, loss_and_grad, dataset, train
from optimize import trajectory, objective, Adam
from autograd import Value
from attention import attention, Decoder, example
from diffusion import Diffusion, heart

def numerical(f,p,index,h=1e-5):
    old=p[index]
    try:
        p[index]=old+h; hi=f()
        p[index]=old-h; lo=f()
    finally: p[index]=old
    return (hi-lo)/(2*h)

class CourseTests(unittest.TestCase):
    def test_sigmoid_extremes(self):
        np.testing.assert_allclose(sigmoid([-1000,0,1000]),[0,.5,1])
    def test_logistic_gradient(self):
        X,y=dataset(); w=np.array([.3,-.2]); b=.4
        l,g,db=loss_and_grad(X,y,w,b)
        for i in range(2):
            self.assertAlmostEqual(g[i],numerical(lambda:loss_and_grad(X,y,w,b)[0],w,i),places=7)
        self.assertAlmostEqual(db,(loss_and_grad(X,y,w,b+1e-5)[0]-loss_and_grad(X,y,w,b-1e-5)[0])/2e-5,places=7)
    def test_classifier_learns(self):
        X,y=dataset(); w,b,h=train(X[:240],y[:240])
        self.assertLess(h[-1],h[0]); self.assertGreater(np.mean((sigmoid(X[240:]@w+b)>=.5)==y[240:]),.85)
    def test_optimizers(self):
        for method in ("gd","momentum","adam"):
            p=trajectory(method)
            self.assertLess(objective(p[-1]),.01*objective(p[0]))
    def test_adam_first_step(self):
        p={"x":np.array([2.,-3.])}; Adam(p,lr=.1).step(p,{"x":np.array([4.,-6.])})
        np.testing.assert_allclose(p["x"],[1.9,-2.9])
    def test_autograd_exact(self):
        w,x,b=Value(3),Value(2),Value(1); L=(w*x+b)**2; L.backward()
        self.assertEqual((L.data,w.grad,x.grad,b.grad),(49,28,42,14))
    def test_shared_graph(self):
        x=Value(3); z=x*x; f=z+z; f.backward(); self.assertEqual(x.grad,12)
        f.backward(); self.assertEqual(x.grad,12)
    def test_autograd_numeric(self):
        x=Value(.7); y=(x*x+2*x).tanh(); y.backward()
        f=lambda v:np.tanh(v*v+2*v)
        self.assertAlmostEqual(x.grad,(f(.70001)-f(.69999))/2e-5,places=7)
    def test_causal_attention(self):
        x=np.random.default_rng(1).normal(size=(4,3)); y,a=attention(x,x,x)
        np.testing.assert_allclose(a.sum(axis=-1),1)
        np.testing.assert_allclose(np.triu(a,1),0)
        changed=x.copy(); changed[-1]+=100
        np.testing.assert_allclose(attention(changed,changed,changed)[0][:-1],y[:-1])
    def test_decoder_gradient(self):
        m=Decoder(4,context=3,d=4); x=np.array([[0,1,2],[2,1,0]]); y=(x+1)%4
        _,g=m.loss_grad(x,y)
        for key,p in m.p.items():
            for idx in [tuple(0 for _ in p.shape),tuple(s-1 for s in p.shape)]:
                self.assertAlmostEqual(g[key][idx],numerical(lambda:m.loss_grad(x,y)[0],p,idx),places=6,msg=key)
    def test_decoder_learns(self):
        m,words,a,b=example(steps=180)
        self.assertLess(b,.2*a)
        self.assertEqual(" ".join(words[i] for i in m.generate([0])),"i love data science we love math and art")
    def test_diffusion_forward(self):
        m=Diffusion(T=20,width=8); x=np.ones((3,2)); t=np.array([0,4,19]); eps=np.zeros_like(x)
        np.testing.assert_allclose(m.corrupt(x,t,eps),np.sqrt(m.abar[t,None])*x)
        self.assertTrue(np.all(np.diff(m.abar)<0))
    def test_diffusion_gradients(self):
        m=Diffusion(T=20,width=8); rng=np.random.default_rng(4)
        x=heart(8,rng); t=rng.integers(0,20,8); eps=rng.normal(size=x.shape)
        _,g=m.loss_grad(x,t,eps)
        for key,p in m.p.items():
            idx=tuple(0 for _ in p.shape)
            self.assertAlmostEqual(g[key][idx],numerical(lambda:m.loss_grad(x,t,eps)[0],p,idx),places=7,msg=key)
    def test_diffusion_training_and_sampling(self):
        m=Diffusion(width=32); h=m.train(steps=500)
        self.assertLess(h[-50:].mean(),h[:50].mean())
        a=m.sample(32); b=m.sample(32)
        self.assertEqual(a.shape,(32,2)); self.assertTrue(np.isfinite(a).all())
        np.testing.assert_array_equal(a,b)
        self.assertGreater(a.std(),.1)

if __name__=="__main__": unittest.main()
