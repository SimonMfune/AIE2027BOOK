# Checkpoint 8: portfolio review checklist

Chapter 8 replaces checkpoint questions with this checklist. Review each project
against it, or ask a friend or colleague to. One item per learning outcome.

| # | Outcome | Check | Done? |
|---|---|---|---|
| 1 | Scope a project | The README states the user, the task and what is out of scope. The build log shows milestones that each worked end to end. | |
| 2 | Project 1: Chat with your PDFs | Deployed, or runs with one command. Answers cite a document and page as links. An unanswerable question is declined. The evaluation gate (`ch08/listing_08_03.py`) runs in CI and its numbers are in the README. | |
| 3 | Project 2: Document analyser | Every accepted field passed every check. Wrong fields among accepted ones are reported, and are zero or explained. The review queue gives the reason for each field. | |
| 4 | Project 3: Recommendation system | Tested on later purchases held out from training. Precision and recall at k against a best-seller baseline, with the ceiling stated. Settings tuned on a validation split, not the test set. A cold-start route. | |
| 5 | Project 4: Tool-using agent | Step and cost limits. Approval before every write. Limits set by the application, not the model. A log of every step. Task success and unsafe-action rates over scripted scenarios, with the failing logs read. | |
| 6 | Presenting your work | A README with every section of Table 8.2, a diagram, a demo of under a minute, and a limits section that names at least one failure and what you learned from it. | |

## Questions a reviewer is likely to ask

- What is your baseline, and how much better are you than it?
- Which of your numbers would change most with a bigger test set?
- What is the worst thing this system can do, and what stops it?
- What would you build next, and why that before anything else?
