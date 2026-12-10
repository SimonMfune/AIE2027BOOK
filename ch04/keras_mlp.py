# Framework Sidebar, Section 4.5: Listing 4.7 in Keras  (ch04/keras_mlp.py)
import keras
from keras import layers

model = keras.Sequential([
    keras.Input(shape=(28, 28, 1)),  # Keras puts channels last
    layers.Flatten(),
    layers.Dense(256, activation="relu"),
    layers.Dropout(0.2),
    layers.Dense(128, activation="relu"),
    layers.Dropout(0.2),
    layers.Dense(10),  # logits, as in PyTorch
])
if __name__ == "__main__":
    print(f"Trainable parameters: {model.count_params():,}")
