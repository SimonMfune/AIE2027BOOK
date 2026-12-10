# Checkpoint 1 answers

Chapter 1: Python for AI Engineering. Try the questions before reading these.

1. **Dataclass or dictionary? (Outcome 1)** A dataclass fixes the field names and types, so a typo such as `obs.yaer` fails immediately instead of silently creating a new key. It can also validate values when the object is created (`__post_init__`), be made read-only with `frozen=True`, and gives editors and type checkers enough information to catch mistakes. A dictionary is fine for loose, short-lived data such as a parsed JSON response before cleaning.

2. **Pinning versions (Outcome 2)** Exact pins (`pandas==3.1.1`) mean everyone who installs the application gets the same versions, so a new release cannot change its behaviour or break it without warning. `pip freeze` lists the versions installed in the active environment.

3. **503 and 404 (Outcome 3)** Retry the 503 (Service Unavailable): the server is temporarily unable to respond, so a later attempt may succeed. Do not retry the 404 (Not Found): the address is wrong or the resource does not exist, and asking again will give the same answer.

4. **Tidy data (Outcome 5)** Tidy data has one row per observation and one column per variable. In Listing 1.14, `pivot_table` turned long records (one row per country, year and indicator) into one row per country and year with one column per indicator.

5. **Mutable default (Outcome 1)** It prints `1 2 3`. The default list is created once, when the function is defined, so every call that uses the default appends to the same list.

6. **Broadcasting (Outcome 4)** Shapes `(3, 4)` and `(3,)` are compared from the right: 4 against 3 does not match and neither is 1, so NumPy raises a `ValueError`. Reshape `b` to a column, `b[:, None]` or `b.reshape(3, 1)`, giving shape `(3, 1)`, which broadcasts to `(3, 4)` and adds `b[i]` to every value in row `i`.

7. **Inner merge (Outcome 5)** With `how="inner"`, only countries present in both tables are kept, so the table would have two rows, AAA and BBB. The regional averages would show only Sub-Saharan Africa, at 60.2. South Asia would disappear because its only country, CCC, would have been dropped. This is why the chapter uses `how="left"` and checks for missing metadata explicitly.

8. **Reading a key (Outcome 3)** One possible answer:

   ```python
   import os


   def get_api_key() -> str:
       """Return the API key from the environment, or explain how to set it."""
       key = os.environ.get("API_KEY")
       if not key:
           raise RuntimeError(
               "API_KEY is not set. Add it to your .env file or set it in your shell."
           )
       return key
   ```

9. **Vectorising a loop (Outcome 4)** `out = (x - x.mean()) ** 2`. It also computes the mean once instead of once per item.

10. **Restructuring the notebook (Outcome 2)** A good answer includes: a project folder with a virtual environment and a pinned `requirements.txt`; a `README.md` explaining how to run the report; a `.env.example` naming the API key variable, with the real key in an ignored `.env`; a package under `src/` with separate modules for fetching data, cleaning it and producing the report; paths built with `pathlib` relative to the project, never to one person's desktop; vectorised pandas or NumPy code in place of the slow loop; logging in place of print statements; and a `tests/` folder with tests for the cleaning steps, including the renamed column that broke the notebook.
