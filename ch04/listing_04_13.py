# Listing 4.13  Scaled dot-product attention  (ch04/listing_04_13.py)
import math

import torch
import torch.nn.functional as F

torch.manual_seed(0)


def attention(q, k, v, causal=False):
    scores = q @ k.transpose(-2, -1) / math.sqrt(q.size(-1))  # (tokens, tokens)
    if causal:  # each token may look only at itself and earlier tokens
        n = scores.size(-1)
        future = torch.triu(torch.ones(n, n, dtype=torch.bool), diagonal=1)
        scores = scores.masked_fill(future, float("-inf"))
    weights = torch.softmax(scores, dim=-1)  # each row sums to 1
    return weights @ v, weights


q, k, v = (torch.randn(1, 4, 8) for _ in range(3))  # 1 sequence, 4 tokens, 8 dims
out, weights = attention(q, k, v)
print("Output shape:", tuple(out.shape))
print("Attention weights:\n", weights[0].numpy().round(2))

for causal in (False, True):
    mine, _ = attention(q, k, v, causal=causal)
    builtin = F.scaled_dot_product_attention(q, k, v, is_causal=causal)
    print(f"causal={causal}: largest difference from PyTorch's version "
          f"{(mine - builtin).abs().max().item():.1e}")
