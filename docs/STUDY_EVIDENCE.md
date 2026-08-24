# Study Evidence and Demonstration Checklist

Created: 24 August 2026

This project can support an explanation of current engagement with Computer Science and agentic AI. It is strongest when paired with a short screen recording in which the student runs the program, explains the code and answers questions.

## Computer Science skills demonstrated

| Area | Evidence in repository |
| --- | --- |
| Programming fundamentals | Functions, loops, conditions, exceptions and data structures in `core.py` |
| Software design | Pure planning functions separated from filesystem side effects |
| Algorithms | Sorting photos by metadata and frequency-scored extractive summarisation |
| Data processing | CSV parsing, numeric validation, totals, averages and ranking |
| File systems | Safe paths, folder creation, copying, moving and collision detection |
| Cybersecurity awareness | Secret exclusions, explicit approval, SHA-256 fingerprints, bounded network timeout |
| Testing | Seven automated unit tests using temporary isolated directories |
| Version control | Meaningful commits and a documented improvement history |
| Technical communication | README, docstrings, type hints and decision log |

## Five-minute demonstration

1. Show the repository structure and explain the safety-first goal.
2. Run `python -m unittest discover -s tests -v`.
3. Run the prompt builder and identify its five inputs.
4. Analyse `examples/sales.csv` and inspect the generated result.
5. Run folder organisation without `--approve` and explain why nothing moves.
6. Open one test and explain how it proves the original is preserved.

## Reflection prompts

- Why is planning separated from execution?
- What is the difference between a unit test and manually trying a command?
- Why does the watcher store a hash instead of the whole page?
- What limitations does frequency-based summarisation have?
- How would a graphical interface call the existing core functions?

Only make claims you can demonstrate and explain. Repository activity shows when files were committed; it does not independently prove work before those dates.

