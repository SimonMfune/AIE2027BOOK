# Listing 4.4  SGD, momentum and Adam on a stretched bowl  (ch04/listing_04_04.py)
from pathlib import Path

import numpy as np
import torch


def loss_fn(p):
    return 0.5 * (p[0] ** 2 + 25 * p[1] ** 2)  # steep in y, shallow in x


def run(make_optimiser, steps=60):
    p = torch.tensor([-4.0, 1.0], requires_grad=True)
    opt = make_optimiser([p])
    path = [p.detach().clone()]
    for _ in range(steps):
        opt.zero_grad()
        loss_fn(p).backward()
        opt.step()
        path.append(p.detach().clone())
    return torch.stack(path), loss_fn(p).item()


optimisers = {
    "SGD": lambda ps: torch.optim.SGD(ps, lr=0.07),
    "SGD with momentum": lambda ps: torch.optim.SGD(ps, lr=0.07, momentum=0.8),
    "Adam": lambda ps: torch.optim.Adam(ps, lr=0.3),
}
paths = {}
for name, make in optimisers.items():
    path, final = run(make)
    paths[name] = path.numpy()
    print(f"{name:18} loss after 60 steps: {final:.5f}")

out = Path(__file__).parent / "output" / "optimiser_paths.npz"  # data for Figure 4.4
out.parent.mkdir(exist_ok=True)
np.savez(out, **{k.replace(" ", "_"): v for k, v in paths.items()})
