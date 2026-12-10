# Checkpoint 2 answers

Chapter 2: The Mathematics Behind AI. Try the questions before reading these.

1. **Order in matrix multiplication (Outcome 1)** Matrix multiplication needs the inner sizes to match. `X @ W` with shapes (4, 3) and (3, 2) works because 3 matches 3, while `W @ X` asks for (3, 2) times (4, 3) and 2 does not match 4. Even when both orders work, for example with two square matrices, each entry of the result combines different rows and columns, so the results are usually different.

2. **Cosine similarity (Outcome 2)** It measures how closely two vectors point in the same direction, as the cosine of the angle between them. It divides the dot product by both lengths, so making a vector longer or shorter does not change the result. Two documents with the same mix of words score 1 even if one is ten times longer.

3. **Base rate (Outcome 3)** The base rate is how common something is before any evidence is considered. When the thing a detector looks for is rare, even a small false-alarm rate on the large number of normal cases produces more false alerts than true ones, so most alerts can be wrong even when the detector catches almost every real case.

4. **Learning rate (Outcome 5)** It sets the size of each step against the gradient. Too large, and each step overshoots the minimum by more than the last, so the loss grows instead of shrinking and can explode to infinity. Too small, and training is very slow.

5. **Shapes (Outcome 1)** **XW** has shape (64, 50). Adding a bias of shape (50,) broadcasts across the 64 rows, so the result is still (64, 50). **W** holds 300 × 50 = 15,000 numbers.

6. **Cosine by hand (Outcome 2)** Dot product = 1 × 0 + 0 × 1 + 1 × 1 = 1. Both lengths are √2. Cosine similarity = 1 ÷ (√2 × √2) = 1 ÷ 2 = 0.5.

7. **Fault detector (Outcome 3)** Per 1,000 parts: 20 are faulty and 18 of them are flagged (90%); 980 are good and 49 of them are flagged (5%). Of 67 flagged parts, 18 are faulty: 18 ÷ 67 ≈ 0.27, so about 27%. By Bayes' rule: 0.9 × 0.02 ÷ (0.9 × 0.02 + 0.05 × 0.98) = 0.018 ÷ 0.067 ≈ 0.27.

8. **A larger test set (Outcome 4)** Four times as many examples halves the standard error, so the interval is about half as wide: roughly ±0.015 instead of ±0.030, or about 0.847 to 0.877. The standard error is √(0.862 × 0.138 ÷ 2,000) ≈ 0.0077, and 1.96 × 0.0077 ≈ 0.015.

9. **Wrong sign (Outcome 5)** The weight would move with the gradient instead of against it, which is uphill. Each step would increase the loss, and the fit would get steadily worse.

10. **Musonda's feature (Outcome 2)** Use cosine similarity, or normalise every product vector to length 1 and then use the dot product, which gives the same ranking. Before shipping, check the new ranking on a sample of real searches, especially searches where long descriptions used to win; confirm that short, relevant products now rank first; and compare with a few rankings that a person has judged as correct.
