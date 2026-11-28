"""Scalar reverse-mode automatic differentiation."""
import math

class Value:
    def __init__(self, data, parents=(), op=""):
        self.data=float(data); self.grad=0.; self.parents=tuple(parents)
        self.op=op; self._backward=lambda:None
    @staticmethod
    def wrap(x):
        return x if isinstance(x,Value) else Value(x)
    def __add__(self, other):
        other=self.wrap(other); out=Value(self.data+other.data,(self,other),"+")
        def backward():
            self.grad += out.grad; other.grad += out.grad
        out._backward=backward; return out
    __radd__=__add__
    def __mul__(self,other):
        other=self.wrap(other); out=Value(self.data*other.data,(self,other),"*")
        def backward():
            self.grad += other.data*out.grad
            other.grad += self.data*out.grad
        out._backward=backward; return out
    __rmul__=__mul__
    def __pow__(self,p):
        out=Value(self.data**p,(self,),f"**{p}")
        def backward():
            self.grad += (0. if p==0 else p*self.data**(p-1))*out.grad
        out._backward=backward; return out
    def __neg__(self): return self * -1
    def __sub__(self,other): return self + -self.wrap(other)
    def __rsub__(self,other): return self.wrap(other) + -self
    def __truediv__(self,other): return self * self.wrap(other)**-1
    def tanh(self):
        t=math.tanh(self.data); out=Value(t,(self,),"tanh")
        def backward(): self.grad += (1-t*t)*out.grad
        out._backward=backward; return out
    def backward(self):
        # Topological ordering visits shared nodes once; gradients accumulate per edge.
        topo=[]; seen=set()
        def visit(v):
            if v not in seen:
                seen.add(v)
                for p in v.parents: visit(p)
                topo.append(v)
        visit(self)
        for v in topo: v.grad=0.
        self.grad=1.
        for v in reversed(topo): v._backward()

if __name__=="__main__":
    w,x,b=Value(3),Value(2),Value(1)
    loss=(w*x+b)**2; loss.backward()
    print("L =",loss.data,"dL/dw =",w.grad,"dL/dx =",x.grad,"dL/db =",b.grad)
