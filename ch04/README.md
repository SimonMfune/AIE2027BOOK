# Chapter 4: Deep Learning

Listings are named `listing_04_MM.py` to match the book. Captured outputs are in `output/`.

Before running Listings 4.6 to 4.12, download Fashion-MNIST once from the repository root:

    python labs/lab04/get_fashion_mnist.py

Listings 4.9 to 4.12 import earlier listings by file name. `python ch04/listing_04_09.py`
works from any folder; in a notebook or interactive session, change into `ch04/` first or
add it to `PYTHONPATH`.

Listing 4.11 downloads 44.7 MB of pretrained ResNet-18 weights on its first run, so it is
marked `# requires: network` and the test runner skips it.

`keras_mlp.py` and `keras_fit.py` are the code from the two Framework Sidebars. They need
TensorFlow, so install `requirements/ch04_keras.txt` in a separate virtual environment and
run them from this folder. The test runner does not run them; their outputs in `output/`
were captured by hand.

`make_charts.py` redraws Figures 4.2, 4.4, 4.5 and 4.6 after Listings 4.4 and 4.9 have run.
Training times in the outputs come from a two-core cloud machine and will differ on yours.
