"""Entry point for the final CineMatch portfolio."""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def execute(*args, cwd=ROOT):
    subprocess.run([sys.executable, *map(str, args)], cwd=cwd, check=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["demo", "verify"])
    args, extra = parser.parse_known_args()
    alpha = ROOT / "lab13-alpha-cinematch"
    if args.mode == "demo":
        execute(alpha / "alpha.py", *extra, cwd=alpha)
    else:
        if extra:
            parser.error("verify does not accept additional arguments")
        for lab in ["lab07-baseline-cinematch", "lab11-module-cinematch",
                    "lab12-knowledge-cinematch", "lab13-alpha-cinematch"]:
            execute("-m", "unittest", "discover", "-v", cwd=ROOT / lab)
        execute(alpha / "record_demo.py", cwd=alpha)

if __name__ == "__main__":
    main()
