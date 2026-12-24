class Value:
    def __init__(self, data, parents=()):
        self.data = float(data)
        self.parents = parents
        self.grad = 0.0
        self._backward = lambda: None

    def __add__(self, other):
        out = Value(self.data + other.data, (self, other))
        def backward():
            self.grad += out.grad
            other.grad += out.grad
        out._backward = backward
        return out

    def __mul__(self, other):
        out = Value(self.data * other.data, (self, other))
        def backward():
            self.grad += other.data * out.grad
            other.grad += self.data * out.grad
        out._backward = backward
        return out

    def backward(self):
        order, visited = [], set()
        def visit(node):
            if node not in visited:
                visited.add(node)
                for parent in node.parents:
                    visit(parent)
                order.append(node)
        visit(self)
        for node in order:
            node.grad = 0.0
        self.grad = 1.0
        for node in reversed(order):
            node._backward()

q, rate, setup = Value(4), Value(3), Value(5)
total = q*rate + setup
total.backward()
print(total.data, q.grad, rate.grad, setup.grad)
assert (total.data,q.grad,rate.grad,setup.grad) == (17,3,4,1)
x = Value(2)
z = x*x+x
z.backward()
print(z.data, x.grad)
assert (z.data,x.grad) == (6,5)
