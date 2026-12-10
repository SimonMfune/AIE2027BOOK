# Listing 4.14  A Transformer block  (ch04/listing_04_14.py)
import torch
from torch import nn


class TransformerBlock(nn.Module):
    """Attention and a feed-forward layer, each wrapped in a residual connection
    followed by layer normalisation, as in the original Transformer."""

    def __init__(self, d_model=64, heads=4, d_ff=256, dropout=0.1):
        super().__init__()
        self.attn = nn.MultiheadAttention(d_model, heads, dropout=dropout,
                                          batch_first=True)
        self.ff = nn.Sequential(nn.Linear(d_model, d_ff), nn.ReLU(),
                                nn.Linear(d_ff, d_model))
        self.norm1, self.norm2 = nn.LayerNorm(d_model), nn.LayerNorm(d_model)
        self.drop = nn.Dropout(dropout)

    def forward(self, x):
        attended, _ = self.attn(x, x, x)  # queries, keys and values all come from x
        x = self.norm1(x + self.drop(attended))  # residual, then normalise
        return self.norm2(x + self.drop(self.ff(x)))


block = TransformerBlock()
x = torch.randn(2, 10, 64)  # 2 sequences of 10 tokens, 64 numbers per token
print("Input shape: ", tuple(x.shape))
print("Output shape:", tuple(block(x).shape))
mine = sum(p.numel() for p in block.parameters())
builtin = nn.TransformerEncoderLayer(64, 4, dim_feedforward=256, batch_first=True)
theirs = sum(p.numel() for p in builtin.parameters())
print(f"Parameters: {mine:,} (PyTorch's TransformerEncoderLayer: {theirs:,})")
