# Listing 4.9  Training, saving and reloading the MLP  (ch04/listing_04_09.py)
from pathlib import Path

import numpy as np
import torch
from torch.utils.data import DataLoader, random_split

from listing_04_06 import FashionMNIST
from listing_04_07 import MLP
from listing_04_08 import evaluate, fit

full_train, test = FashionMNIST("train"), FashionMNIST("test")
train, val = random_split(full_train, [50_000, 10_000],
                          generator=torch.Generator().manual_seed(42))

torch.manual_seed(0)  # fixes the starting weights
model = MLP()
history, seconds = fit(model, train, val, epochs=40, patience=3)
best = min(history, key=lambda row: row[2])
print(f"Best epoch {best[0]} of {len(history)}; training took {seconds:.0f} s")

test_loss, test_acc = evaluate(model, DataLoader(test, batch_size=512))
print(f"Test accuracy: {test_acc:.3f}")

out = Path(__file__).parent / "output"
out.mkdir(exist_ok=True)
np.save(out / "mlp_history.npy", np.array(history))  # data for Figure 4.5
torch.save(model.state_dict(), out / "mlp.pt")  # weights only, not the code

reloaded = MLP()
reloaded.load_state_dict(torch.load(out / "mlp.pt", weights_only=True))
same = evaluate(reloaded, DataLoader(test, batch_size=512))[1] == test_acc
print("Reloaded model gives the same accuracy:", same)
