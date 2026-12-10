# Listing 4.5  Tensors and autograd  (ch04/listing_04_05.py)
import torch

torch.manual_seed(0)


def show(t):
    return [round(v, 2) for v in t.tolist()]


a = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
b = torch.ones(2, 2)
print("a @ b =", (a @ b).tolist(), " dtype:", a.dtype, " device:", a.device)
print("From NumPy and back:", torch.from_numpy(a.numpy() * 2).tolist())

device = "cuda" if torch.cuda.is_available() else "cpu"  # use a GPU when present
print("Using device:", device)

w = torch.randn(3, requires_grad=True, device=device)  # track operations on w
x = torch.tensor([1.0, 2.0, 3.0], device=device)
y = (w * x).sum() ** 2  # y = (w . x)^2, so dy/dw = 2 (w . x) x
y.backward()
print("Autograd gradient:", show(w.grad))
print("By the formula:   ", show((2 * (w * x).sum() * x).detach()))

y = (w * x).sum() ** 2
y.backward()  # gradients add up until you reset them
print("After a second backward():", show(w.grad))
w.grad.zero_()
print("After zero_():", w.grad.tolist())
