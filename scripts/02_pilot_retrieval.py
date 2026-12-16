"""
scripts/02_pilot_retrieval.py

Run the 50-claim pilot retrieval (Gate G1).
Outputs retrieval stats to experiments/analysis/retrieval_stats.json.

STOP if Gate G1 fails (mean extracted articles per claim < 2).

Usage:
    python scripts/02_pilot_retrieval.py
"""
import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data.pipeline import run_pilot
from src.utils.logging_utils import get_logger

logger = get_logger("pilot_retrieval")


def main():
    stats = run_pilot(n_per_class=25)
    print("\n=== Pilot Retrieval Summary ===")
    print(json.dumps(stats, indent=2))

    if not stats["gate_g1_pass"]:
        print("\n[GATE G1 FAILED] Mean extracted articles < 2. STOP. Report to researcher.")
        sys.exit(1)
    else:
        print("\n[GATE G1 PASSED] Proceed to full retrieval.")


if __name__ == "__main__":
    main()
