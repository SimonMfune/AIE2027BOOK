# Listing 4.10  A small CNN for Fashion-MNIST  (ch04/listing_04_10.py)
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, random_split

from listing_04_06 import FashionMNIST
from listing_04_07 import count_parameters
from listing_04_08 import evaluate, fit


class SmallCNN(nn.Module):
    def __init__(self, classes: int = 10):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=3, padding=1),  # 32 maps of 28 x 28
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d(2),  # -> 32 x 14 x 14
            nn.Conv2d(32, 64, kernel_size=3, padding=1),  # 64 maps of 14 x 14
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.MaxPool2d(2),  # -> 64 x 7 x 7
        )
        self.head = nn.Sequential(
            nn.Flatten(), nn.Dropout(0.3), nn.Linear(64 * 7 * 7, classes)
        )

    def forward(self, x):
        return self.head(self.features(x))


if __name__ == "__main__":
    full_train, test = FashionMNIST("train"), FashionMNIST("test")
    train, val = random_split(full_train, [50_000, 10_000],
                              generator=torch.Generator().manual_seed(42))
    torch.manual_seed(0)  # fixes the starting weights
    model = SmallCNN()
    print(f"Trainable parameters: {count_parameters(model):,}")
    history, seconds = fit(model, train, val, epochs=15, patience=3, verbose=False)
    best = min(history, key=lambda row: row[2])
    print(f"Best epoch {best[0]} of {len(history)}; training took {seconds:.0f} s")
    test_acc = evaluate(model, DataLoader(test, batch_size=512))[1]
    print(f"Test accuracy: {test_acc:.3f}")
    out = Path(__file__).parent / "output"
    out.mkdir(exist_ok=True)
    torch.save(model.state_dict(), out / "cnn.pt")
    np.save(out / "cnn_history.npy", np.array(history))
