"""Retrieve provisional PubChem candidates; never automatically approve chemical identity."""
import csv
import time
from pathlib import Path
from urllib.parse import quote
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from rdkit import Chem

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "02_COMPOUNDS"
API = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
OUT = BASE / "SDF"
OUT.mkdir(parents=True, exist_ok=True)
QC = BASE / "Quality_Control"
QC.mkdir(parents=True, exist_ok=True)
session = requests.Session()
session.mount("https://", HTTPAdapter(max_retries=Retry(total=4, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504], allowed_methods=["GET"])))

def get(path):
    time.sleep(0.3)
    response = session.get(API + path, timeout=45)
    response.raise_for_status()
    return response

with (BASE / "TaCDA1_Compounds.csv").open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
seen = {}
for row in rows:
    ident = row["compound_id"]
    name = row["compound_name"]
    row.update(candidate_cids="", retrieval_note="", pubchem_cid="", isomeric_smiles="", inchikey="")
    row["qc_status"] = "Pending manual identity verification"
    try:
        cids = get("/compound/name/" + quote(name, safe="") + "/cids/JSON").json()["IdentifierList"]["CID"]
        row["candidate_cids"] = ";".join(map(str, cids))
        if len(cids) != 1:
            row["retrieval_note"] = "Ambiguous name; manual CID selection required"
            continue
        cid = cids[0]
        sdf = get(f"/compound/cid/{cid}/SDF?record_type=2d").text
        mol = Chem.MolFromMolBlock(sdf.split("$$$$")[0], sanitize=True, removeHs=False)
        if mol is None:
            raise ValueError("RDKit could not parse SDF")
        key = Chem.MolToInchiKey(mol)
        row.update(pubchem_cid=str(cid), isomeric_smiles=Chem.MolToSmiles(mol, isomericSmiles=True), inchikey=key)
        mol.SetProp("_Name", ident)
        mol.SetProp("CompoundName", name)
        mol.SetProp("PubChemCID", str(cid))
        mol.SetProp("QC", "PROVISIONAL")
        with Chem.SDWriter(str(OUT / f"{ident}.sdf")) as writer:
            writer.write(mol)
        notes = ["2D record; compare structure and stereochemistry to primary paper"]
        if key in seen:
            notes.append("Possible duplicate of " + seen[key])
        seen[key] = ident
        if any(label == "?" for _, label in Chem.FindMolChiralCenters(mol, includeUnassigned=True)):
            notes.append("Unassigned tetrahedral stereochemistry")
        row["retrieval_note"] = "; ".join(notes)
    except (requests.RequestException, ValueError, KeyError) as exc:
        row["retrieval_note"] = str(exc)
    print(ident, name, row["retrieval_note"], flush=True)

with (QC / "TaCDA1_PubChem_candidates.csv").open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
print("Retrieved", sum(bool(r["pubchem_cid"]) for r in rows), "of", len(rows), "provisional records; manual verification mandatory.")
