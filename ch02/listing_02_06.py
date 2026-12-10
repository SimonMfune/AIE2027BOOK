# Listing 2.6  Simulating fraud alerts to check Bayes' rule  (ch02/listing_02_06.py)
import numpy as np

rng = np.random.default_rng(seed=7)
n = 1_000_000
p_fraud = 0.001  # assumed: 1 transaction in 1,000 is fraudulent
recall = 0.99  # the detector flags 99% of fraud
false_alarm = 0.02  # and wrongly flags 2% of genuine transactions

is_fraud = rng.random(n) < p_fraud
flag_chance = np.where(is_fraud, recall, false_alarm)
flagged = rng.random(n) < flag_chance

simulated = is_fraud[flagged].mean()
bayes = recall * p_fraud / (recall * p_fraud + false_alarm * (1 - p_fraud))

print(f"Transactions flagged: {flagged.sum():,}")
print(f"Share of flags that are fraud (simulated): {simulated:.3f}")
print(f"Share of flags that are fraud (Bayes' rule): {bayes:.3f}")
