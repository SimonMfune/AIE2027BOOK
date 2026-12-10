# Listing 4.6  A Dataset for Fashion-MNIST from local files  (ch04/listing_04_06.py)
import gzip
from pathlib import Path

import numpy as np
import torch
from torch.utils.data import Dataset

DATA = Path(__file__).resolve().parents[1] / "data" / "fashion"
CLASSES = ["T-shirt/top", "Trouser", "Pullover", "Dress", "Coat",
           "Sandal", "Shirt", "Sneaker", "Bag", "Ankle boot"]


def read_idx(path: Path, offset: int) -> np.ndarray:
    """Read a gzipped IDX file; skip 16 header bytes for images, 8 for labels."""
    with gzip.open(path, "rb") as f:
        return np.frombuffer(f.read(), dtype=np.uint8, offset=offset)


class FashionMNIST(Dataset):
    def __init__(self, split: str = "train"):
        prefix = "train" if split == "train" else "t10k"
        if not (DATA / f"{prefix}-images-idx3-ubyte.gz").exists():
            raise FileNotFoundError(f"No Fashion-MNIST files in {DATA}. From the "
                                    "repository root, run: "
                                    "python labs/lab04/get_fashion_mnist.py")
        images = read_idx(DATA / f"{prefix}-images-idx3-ubyte.gz", 16)
        labels = read_idx(DATA / f"{prefix}-labels-idx1-ubyte.gz", 8)
        x = torch.tensor(images, dtype=torch.float32).reshape(-1, 1, 28, 28) / 255
        self.x = (x - 0.286) / 0.353  # mean and std of the training pixels
        self.y = torch.tensor(labels, dtype=torch.long)

    def __len__(self) -> int:
        return len(self.y)

    def __getitem__(self, i: int):
        return self.x[i], self.y[i]


if __name__ == "__main__":
    train, test = FashionMNIST("train"), FashionMNIST("test")
    image, label = train[0]
    print(f"Training images: {len(train):,}  Test images: {len(test):,}")
    print("One image:", tuple(image.shape), " label:", label.item(), CLASSES[label])
    print("Images per class in training:", torch.bincount(train.y).tolist())
