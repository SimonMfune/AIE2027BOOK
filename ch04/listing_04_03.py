# Listing 4.3  Checking hand-worked gradients with autograd  (ch04/listing_04_03.py)
import torch

x = torch.tensor([1.0, 2.0])
y = torch.tensor(1.5)

W1 = torch.tensor([[0.5, 0.25], [-0.5, 0.5]], requires_grad=True)  # one row per unit
b1 = torch.zeros(2, requires_grad=True)
w2 = torch.tensor([1.0, -2.0], requires_grad=True)
b2 = torch.tensor(0.5, requires_grad=True)

z = W1 @ x + b1  # forward pass, exactly as in the Worked Example
h = torch.relu(z)
y_hat = w2 @ h + b2
loss = (y_hat - y) ** 2

loss.backward()  # autograd runs the backward pass

print(f"z = {z.tolist()}, h = {h.tolist()}")
print(f"y_hat = {y_hat.item()}, loss = {loss.item()}")
print("dL/dW1 =", W1.grad.tolist())
print("dL/db1 =", b1.grad.tolist())
print("dL/dw2 =", w2.grad.tolist())
print("dL/db2 =", b2.grad.item())

with torch.no_grad():  # one gradient-descent step with learning rate 0.01
    for p in (W1, b1, w2, b2):
        p -= 0.01 * p.grad
    new_y_hat = w2 @ torch.relu(W1 @ x + b1) + b2
print(f"After one step: y_hat = {new_y_hat.item():.4f}, "
      f"loss = {((new_y_hat - y) ** 2).item():.4f}")
