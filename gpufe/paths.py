"""Repository paths and external tools (config.json at the repo root)."""
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_c = os.path.join(ROOT, 'config.json')
CFG = json.load(open(_c)) if os.path.exists(_c) else {}          # copy config.example.json
FEBIO = os.environ.get('FEBIO_BIN', CFG.get('febio_bin', 'febio4'))                  # FEBio 4 binary: only the comparison checks need it
MKL = os.environ.get('MKL_LIB', CFG.get('mkl_lib', ''))                             # library path FEBio needs at run time (may be empty)
SNAP = os.path.join(ROOT, 'snapshot')
RESULTS = os.path.join(ROOT, 'results')
