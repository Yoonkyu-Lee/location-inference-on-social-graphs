# Location Inference on Social Graphs

Archived privacy-inference case study showing how relational metadata can leak sensitive location information.

## Problem
This archived project studies how social graph structure and partially shared home coordinates can be used to infer private user locations.

## Approach
- Parse anonymized friendship edges and partially observed home locations.
- Compute dataset-level privacy and coverage statistics.
- Implement two location inference strategies: a simple friend-average baseline and a more aggressive iterative inference pass.

## Results
- This codebase is retained as a private/archive artifact rather than a flagship public project.
- It is still useful as a case study in privacy leakage, social-graph inference, and geospatial estimation from relational data.

## Security Relevance
The project is best framed as privacy inference research rather than product-facing security engineering. It demonstrates how seemingly harmless social metadata can reveal sensitive attributes.

## How to Run
- Development environment used for local validation:
  - Python `3.10.11`
  - Python `3.14.3`
  - Core CLI workflow uses only the Python standard library
  - `plot.py` additionally requires `matplotlib` and `basemap` if you want to generate map visualizations
- Create a project-local virtual environment from this repository root if you want an isolated interpreter:

```powershell
python -m venv .venv
```

- Example:

```powershell
.\.venv\Scripts\python.exe main.py stats .\dataset1\homes.txt .\dataset1\friends.txt
.\.venv\Scripts\python.exe main.py infer .\dataset1\homes.txt .\dataset1\friends.txt
```
