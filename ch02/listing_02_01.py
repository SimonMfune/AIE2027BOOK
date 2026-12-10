# Listing 2.1  Vectors and the dot product  (ch02/listing_02_01.py)
import numpy as np

# Two farms described by the same three features:
# hectares planted, tonnes harvested, fertiliser bags used.
a = np.array([2.0, 5.0, 8.0])
b = np.array([1.0, 3.0, 4.0])

print("a + b    =", a + b)
print("2 * a    =", 2 * a)

dot_loop = sum(a_i * b_i for a_i, b_i in zip(a, b))  # Equation (2.1) as written
dot_numpy = a @ b  # the same calculation in one operation
print("a . b    =", dot_loop, dot_numpy)
