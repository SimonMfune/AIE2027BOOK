# Become an AI Engineer in 2027: companion repository

Code, data and lab files for *Become an AI Engineer in 2027: The AI Engineer's Stack, an Eight-Step Roadmap from Python to Production* by S.S. Mfune (DevDash Innovations, DevDash Professional Series).

Every listing in the book lives here under its listing number, and every "Output" block in the book was captured by running that listing with `tests/run_listings.py`.

## Getting started

```
git clone https://github.com/SimonMfune/aie2027.git
cd aie2027
python -m venv .venv
```

Activate the environment (`source .venv/bin/activate` on macOS and Linux, `.venv\Scripts\activate` on Windows), then install the requirements for the chapter you are reading:

```
pip install -r requirements/ch01.txt
```

The tested Python and library versions are listed in `VERSIONS.md`.

## What is where

| Folder | Contents |
| --- | --- |
| `ch01/` to `ch08/` | Listings, numbered as in the book, with captured outputs in `output/` |
| `labs/` | Lab briefs, starter files, solutions and tests |
| `projects/` | The four Chapter 8 projects |
| `data/` | Cached copies of every lab dataset, so labs work offline |
| `checkpoints/` | Checkpoint questions with answers |
| `prompts/` | Prompt log and Prompt Lab prompts |
| `appendices/` | Cheat sheets and study plan files |
| `requirements/` | Pinned requirements per chapter |
| `tests/` | Listing runner, tests and the test register |

## Reader routes

Software engineers, technical degree holders, self-taught builders, career switchers and adjacent specialists each have a suggested route through the book. See "How to use this book" in the front matter.

## Costs and security

Some labs use paid model APIs or cloud services. Set a budget alert with your provider before you start, and delete cloud resources when you finish. Keep API keys in a `.env` file (copy `.env.example`); `.env` is excluded from Git.

## Licences

Code is under the MIT licence. Text, data and figures are under CC BY 4.0 unless `DATA_LICENCES.md` says otherwise. See `LICENSE.md`.
