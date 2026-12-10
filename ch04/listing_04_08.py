# Listing 4.8  A reusable training loop with early stopping  (ch04/listing_04_08.py)
import copy
import time

import torch
from torch import nn
from torch.utils.data import DataLoader


def evaluate(model, loader, device="cpu"):
    model.eval()  # dropout off, batch norm uses its running statistics
    loss_fn, total_loss, correct, n = nn.CrossEntropyLoss(reduction="sum"), 0.0, 0, 0
    with torch.no_grad():
        for x, y in loader:
            x, y = x.to(device), y.to(device)
            logits = model(x)
            total_loss += loss_fn(logits, y).item()
            correct += (logits.argmax(dim=1) == y).sum().item()
            n += len(y)
    return total_loss / n, correct / n


def fit(model, train_ds, val_ds, epochs=30, lr=1e-3, batch_size=128,
        patience=3, seed=0, device="cpu", verbose=True):
    torch.manual_seed(seed)  # fixes the batch order and the dropout masks
    train_dl = DataLoader(train_ds, batch_size=batch_size, shuffle=True)
    val_dl = DataLoader(val_ds, batch_size=512)
    model.to(device)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    loss_fn = nn.CrossEntropyLoss()
    history, best_loss, best_state, waited = [], float("inf"), None, 0
    start = time.perf_counter()
    for epoch in range(1, epochs + 1):
        model.train()  # dropout on
        running, n = 0.0, 0
        for x, y in train_dl:
            x, y = x.to(device), y.to(device)
            opt.zero_grad()  # clear gradients from the previous batch
            loss = loss_fn(model(x), y)
            loss.backward()
            opt.step()
            running += loss.item() * len(y)
            n += len(y)
        val_loss, val_acc = evaluate(model, val_dl, device)
        history.append((epoch, running / n, val_loss, val_acc))
        if verbose:
            print(f"epoch {epoch:2}  train loss {running / n:.3f}  "
                  f"val loss {val_loss:.3f}  val acc {val_acc:.3f}")
        if val_loss < best_loss:  # improvement: remember these weights
            best_loss, waited = val_loss, 0
            best_state = copy.deepcopy(model.state_dict())
        else:
            waited += 1
            if waited >= patience:
                print(f"Stopped early: no improvement for {patience} epochs")
                break
    model.load_state_dict(best_state)  # go back to the best epoch
    return history, time.perf_counter() - start
