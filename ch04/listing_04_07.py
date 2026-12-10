# Listing 4.7  A multilayer perceptron as an nn.Module  (ch04/listing_04_07.py)
import torch
from torch import nn


class MLP(nn.Module):
    def __init__(self, hidden: int = 256, dropout: float = 0.2, classes: int = 10):
        super().__init__()
        self.net = nn.Sequential(
            nn.Flatten(),  # (batch, 1, 28, 28) -> (batch, 784)
            nn.Linear(28 * 28, hidden),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden, hidden // 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden // 2, classes),  # raw scores (logits), no softmax here
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


def count_parameters(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


if __name__ == "__main__":
    model = MLP()
    print(model)
    print(f"Trainable parameters: {count_parameters(model):,}")
    logits = model(torch.randn(32, 1, 28, 28))  # a fake batch of 32 images
    print("Output shape:", tuple(logits.shape))
