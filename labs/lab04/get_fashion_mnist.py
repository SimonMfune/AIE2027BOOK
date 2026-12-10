"""Download Fashion-MNIST from Zalando Research's GitHub repository into data/fashion/.

Run once from the repository root:  python labs/lab04/get_fashion_mnist.py
The four files total about 30 MB. Fashion-MNIST is (c) 2017 Zalando SE, MIT licence.
"""
from pathlib import Path

import httpx

BASE = "https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/"
FILES = ["train-images-idx3-ubyte.gz", "train-labels-idx1-ubyte.gz",
         "t10k-images-idx3-ubyte.gz", "t10k-labels-idx1-ubyte.gz"]
OUT = Path(__file__).resolve().parents[2] / "data" / "fashion"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with httpx.Client(follow_redirects=True, timeout=60) as client:
        for name in FILES:
            target = OUT / name
            if target.exists():
                print(f"Already have {name}")
                continue
            response = client.get(BASE + name)
            response.raise_for_status()
            target.write_bytes(response.content)
            print(f"Saved {name} ({len(response.content) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
