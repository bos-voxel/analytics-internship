# Quickstart

## Requirements

- Python 3.10+
- pandas

## Setup

```bash
pip install -r requirements.txt
```

## Run

Open `analysis.ipynb` in Jupyter and run all cells. The notebook reads JSON files from `safety-nonsafety/` and writes all output CSVs to the `output/` folder.

```bash
jupyter notebook analysis.ipynb
```

Or run headless:

```bash
jupyter nbconvert --to notebook --execute analysis.ipynb --output analysis.ipynb
```

## Output

All generated files go into `output/`. See `SUBMISSION.md` for what each file contains.
