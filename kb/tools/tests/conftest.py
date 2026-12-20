"""Makes the model_pick modules importable as normal package modules (kb.tools.model_pick_run / kb.tools.model_pick_report),
so coverage and mutmut see them. Repo root goes on sys.path (kb/ and kb/tools/ are namespace packages); model_pick_report does
`from model_pick_run import ...`, so the same module object is also registered under the bare name (one module, not two)."""
import sys
from pathlib import Path

ROOT = str(Path(__file__).resolve().parents[3])
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from kb.tools import model_pick_run  # noqa: E402

sys.modules.setdefault('model_pick_run', model_pick_run)
