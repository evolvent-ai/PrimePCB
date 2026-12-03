"""Command-line entry point for the unified PCB verifier."""
import argparse
from pathlib import Path


def verify(spec_path, candidate_path, logs):
    from pcb_verify import verify_board
    return verify_board(spec_path, candidate_path, logs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--logs", type=Path, default=Path("/logs/verifier"))
    args = parser.parse_args()
    return verify(args.spec, args.input, args.logs)


if __name__ == "__main__":
    raise SystemExit(main())
