# Listing 4.12  Model size and CPU inference time  (ch04/listing_04_12.py)
import time

import torch
from torchvision.models import resnet18

from listing_04_07 import MLP, count_parameters
from listing_04_10 import SmallCNN

torch.set_num_threads(1)  # one core, like a busy server or a cheap phone


def ms_per_image(model, shape, repeats=200):
    model.eval()
    x = torch.randn(1, *shape)  # a single image: the usual case for an API
    with torch.inference_mode():
        for _ in range(10):  # warm up
            model(x)
        start = time.perf_counter()
        for _ in range(repeats):
            model(x)
    return (time.perf_counter() - start) / repeats * 1000


models = [("MLP", MLP(), (1, 28, 28)), ("Small CNN", SmallCNN(), (1, 28, 28)),
          ("ResNet-18", resnet18(num_classes=10), (3, 64, 64))]
print(f"{'model':10} {'parameters':>12} {'size (MB)':>10} {'ms per image':>13}")
for name, model, shape in models:
    n = count_parameters(model)
    print(f"{name:10} {n:>12,} {n * 4 / 1e6:>10.1f} {ms_per_image(model, shape):>13.2f}")
