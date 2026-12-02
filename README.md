# TA-MOD

Computational study of chitin deacetylase 1 (TaCDA1) from the tomato leafminer, *Tuta absoluta* (GenBank KAJ2953570.1).

The candidate inventory contains 31 literature-curated compounds. Their reported activity concerns other insect chitin-metabolising enzymes or whole-insect toxicity; none is established as a TaCDA1 inhibitor. TargetMol general-library screening is excluded.

## Setup
Run `08_SCRIPTS/setup_project.ps1` in PowerShell to initialise local working directories. Install Python dependencies with `python -m pip install -r requirements.txt`. Run `python 08_SCRIPTS/retrieve_pubchem.py` to retrieve candidate identities and 2D SDFs. These are provisional records requiring comparison with original publications before docking. No model or docking results are claimed yet.

## Data policy
Do not commit licensed article PDFs, credentials or large MD trajectories to this public repository. Record literature DOIs and provenance instead.
