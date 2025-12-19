#!/usr/bin/env python3
import argparse
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def run_once(args, round_idx: int):
    repo = Path(__file__).resolve().parent
    # keep per-round dirs when looping to avoid clobbering
    if args.output_dir and args.loop:
        out_dir = Path(args.output_dir) / f"run_{round_idx:02d}"
    elif args.output_dir:
        out_dir = Path(args.output_dir)
    else:
        out_dir = repo / f"autorule_hpdv3_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{round_idx:02d}"
    out_dir.mkdir(parents=True, exist_ok=True)

    autorule_cmd = [
        sys.executable,
        str(repo / "autorule.py"),
        "--dataset_type",
        "hpdv3",
        "--hpdv3_num_examples",
        str(args.num_examples),
        "--num_proc",
        str(args.num_proc),
        "--output_dir",
        str(out_dir),
    ]
    print(">>", " ".join(autorule_cmd), file=sys.stderr)
    subprocess.run(autorule_cmd, check=True)

    merged_json = out_dir / "merged_rules.json"
    sink = Path(args.rules_out) if args.rules_out else out_dir / "merged_rules.txt"
    sink.parent.mkdir(parents=True, exist_ok=True)
    with sink.open("w", encoding="utf-8") as out_f:
        subprocess.run(
            [sys.executable, str(repo / "j2t.py"), str(merged_json)],
            check=True,
            stdout=out_f,
        )
    print(f"[round {round_idx}] rules written to {sink}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(
        description="Run autorule on HPDv3 and write merged rules to a file or pipe."
    )
    parser.add_argument(
        "--num-examples",
        type=int,
        default=128,
        help="HPDv3 examples to process.",
    )
    parser.add_argument(
        "--num-proc",
        type=int,
        default=8,
        help="Processes to hand autorule.py.",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Base output dir; defaults to a timestamped folder per round.",
    )
    parser.add_argument(
        "--rules-out",
        type=str,
        default=None,
        help="Where to write merged rules (file or FIFO). Defaults to <output-dir>/merged_rules.txt.",
    )
    parser.add_argument(
        "--loop",
        action="store_true",
        help="Keep producing batches; writes each batch to the same sink path.",
    )
    args = parser.parse_args()

    round_idx = 1
    while True:
        run_once(args, round_idx)
        if not args.loop:
            break
        round_idx += 1


if __name__ == "__main__":
    main()
