import numpy as np

x = np.random.default_rng(42).choice([(1, 2), (2, 4)])

print(tuple(x, dtype=int))