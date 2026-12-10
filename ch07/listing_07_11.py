# Listing 7.11  A drift check with the KS test  (ch07/listing_07_11.py)
import numpy as np
from scipy.stats import ks_2samp

ALERT = 0.01  # alert when a difference this large would arise by chance under 1%


def simulate(seed=7):
    """Internet use (% of population) sent to the service: training data, then
    eight weeks of requests drifting towards better-connected callers."""
    rng = np.random.default_rng(seed)
    reference = np.clip(rng.normal(45, 25, 2_000), 0, 100)
    weeks = [np.clip(rng.normal(45 + 2.5 * w, 25, 300), 0, 100) for w in range(8)]
    return reference, weeks


def drift_report(reference, weeks):
    rows = []
    for week, sample in enumerate(weeks, start=1):
        test = ks_2samp(reference, sample)  # compares the whole distributions
        rows.append((week, float(np.median(sample)), test.statistic, test.pvalue))
    return rows


if __name__ == "__main__":
    reference, weeks = simulate()
    print(f"Training median {np.median(reference):.1f}")
    print("week  median  KS statistic  p-value  alert")
    for week, median, stat, p in drift_report(reference, weeks):
        shown = f"{p:.4f}" if p >= 0.0001 else "<0.0001"
        flag = "DRIFT" if p < ALERT else ""
        line = f"{week:>4}  {median:>6.1f}  {stat:>12.3f}  {shown:>7}  {flag}"
        print(line.rstrip())
