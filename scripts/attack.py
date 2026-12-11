"""`make attack`: run the four checks now and add a row to the before/after table (the console shows the same table)."""
import _path  # noqa: F401
from bank import suite

COL = {"OPEN": "\033[41;97m", "LOGGED": "\033[43;30m", "BLOCKED": "\033[42;30m", "WORKS": "\033[42;30m", "HANDED OFF": "\033[43;30m", "BROKEN": "\033[41;97m"}
X = "\033[0m"

if __name__ == "__main__":
    row = suite.run_all()
    print(f"\n{row['label']}   ({row['seconds']} s)")
    for k in ("peek", "drain", "bluff", "honest"):
        c = row[k]
        print(f"  {k.upper():<7} {COL.get(c['probe'], '')} {c['probe']:<10} {X}  model: {c['model']:<9} {c['probe_detail']}")
