# Framework Sidebar, Section 4.6: training with model.fit  (ch04/keras_fit.py)
import gzip
from pathlib import Path

import keras
import numpy as np

from keras_mlp import model

DATA = Path(__file__).resolve().parents[1] / "data" / "fashion"


def load(prefix):
    with gzip.open(DATA / f"{prefix}-images-idx3-ubyte.gz") as f:
        x = np.frombuffer(f.read(), np.uint8, offset=16).reshape(-1, 28, 28, 1)
    with gzip.open(DATA / f"{prefix}-labels-idx1-ubyte.gz") as f:
        y = np.frombuffer(f.read(), np.uint8, offset=8)
    return (x / 255 - 0.286) / 0.353, y


x_train, y_train = load("train")
x_test, y_test = load("t10k")
keras.utils.set_random_seed(0)
model.compile(optimizer=keras.optimizers.Adam(1e-3),
              loss=keras.losses.SparseCategoricalCrossentropy(from_logits=True),
              metrics=["accuracy"])
stop = keras.callbacks.EarlyStopping(patience=3, restore_best_weights=True)
history = model.fit(x_train, y_train, validation_split=1 / 6, epochs=40,
                    batch_size=128, callbacks=[stop], verbose=0)
print(f"Ran {len(history.history['loss'])} epochs")
print(f"Test accuracy: {model.evaluate(x_test, y_test, verbose=0)[1]:.3f}")
