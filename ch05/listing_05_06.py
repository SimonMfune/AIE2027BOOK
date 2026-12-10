# Listing 5.6  A causal mask stops tokens seeing the future  (ch05/listing_05_06.py)
import torch

torch.manual_seed(0)
n, d = 5, 8
mask = torch.triu(torch.ones(n, n, dtype=torch.bool), diagonal=1)  # above diagonal
print("Allowed to attend (1) or masked (0):")
print((~mask).int())


def causal_attention(x):
    scores = x @ x.T / d ** 0.5
    weights = torch.softmax(scores.masked_fill(mask, float("-inf")), dim=-1)
    return weights @ x


x = torch.randn(n, d)  # five tokens
changed = x.clone()
changed[4] = torch.randn(d)  # change only the last token
diff = (causal_attention(x) - causal_attention(changed)).abs().max(dim=1).values
print("Change in each position's output:", [round(v, 3) for v in diff.tolist()])
