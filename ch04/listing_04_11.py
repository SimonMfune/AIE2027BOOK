# Listing 4.11  Fine-tuning a pretrained ResNet  (ch04/listing_04_11.py)
# requires: network
# The first run downloads 44.7 MB of pretrained weights, then caches them.
import torch
import torch.nn.functional as F
from torch import nn
from torch.utils.data import DataLoader, Subset, TensorDataset
from torchvision.models import ResNet18_Weights, resnet18

from listing_04_06 import FashionMNIST
from listing_04_07 import count_parameters
from listing_04_08 import evaluate, fit

IMAGENET_MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
IMAGENET_STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)


def to_imagenet_style(ds, indices):
    """Grey 28 x 28 images -> 3-channel 64 x 64, normalised as ResNet expects."""
    x = torch.stack([ds[i][0] for i in indices]) * 0.353 + 0.286  # back to 0-1
    x = F.interpolate(x, size=64, mode="bilinear").repeat(1, 3, 1, 1)
    y = torch.stack([ds[i][1] for i in indices])
    return TensorDataset((x - IMAGENET_MEAN) / IMAGENET_STD, y)


full_train, test = FashionMNIST("train"), FashionMNIST("test")
order = torch.randperm(60_000, generator=torch.Generator().manual_seed(42))
train = to_imagenet_style(full_train, order[:10_000])  # a 10,000-image subset
val = to_imagenet_style(full_train, order[10_000:12_000])
test = to_imagenet_style(test, range(len(test)))

model = resnet18(weights=ResNet18_Weights.DEFAULT)  # downloads once, then cached
for p in model.parameters():  # 1. freeze every pretrained weight
    p.requires_grad = False
model.fc = nn.Linear(model.fc.in_features, 10)  # 2. new head, trainable by default
print(f"Stage 1 trainable parameters: {count_parameters(model):,}")
history, s1 = fit(model, train, val, epochs=3, lr=1e-3, verbose=False)
print(f"Stage 1 (head only): val acc {history[-1][3]:.3f} in {s1:.0f} s")

for p in model.layer4.parameters():  # 3. unfreeze the last block and fine-tune
    p.requires_grad = True
print(f"Stage 2 trainable parameters: {count_parameters(model):,}")
history, s2 = fit(model, train, val, epochs=3, lr=1e-4, verbose=False)
best_val = max(h[3] for h in history)
print(f"Stage 2 (last block too): val acc {best_val:.3f} in {s2:.0f} s")
print(f"Test accuracy: {evaluate(model, DataLoader(test, batch_size=256))[1]:.3f}")
