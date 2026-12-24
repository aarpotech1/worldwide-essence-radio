"""WORLDWIDE ESSENCE RADIO — the house uninstaller.

Removes exactly what install.py placed, by the install record
(.essence-radio-manifest.json in the installed copy) — every listed file,
then the record and the install report, then the folders the
install made once they stand empty. Anything the owner made
afterwards (the radio's own notes, update packages on the shelf, the
shelf record itself) is NOT in the install record and is left
standing, named in the printout, for the owner to judge.

Run from the installed copy:  python3 uninstall.py
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(HERE, ".essence-radio-manifest.json")


def main():
    if not os.path.isfile(MANIFEST):
        print("No install record (.essence-radio-manifest.json) in this folder — "
              "this copy was not placed by install.py, so the uninstaller "
              "will not guess at it. Nothing was removed.")
        return 1
    with open(MANIFEST) as fh:
        manifest = json.load(fh)
    removed = 0
    for entry in manifest.get("files", []):
        path = os.path.join(HERE, entry["path"])
        if os.path.isfile(path):
            os.remove(path)
            removed += 1
    for extra in (".essence-radio-manifest.json", "INSTALL-REPORT.txt"):
        path = os.path.join(HERE, extra)
        if os.path.isfile(path):
            os.remove(path)
            removed += 1
    # Fold away the folders the install made, once they stand empty.
    for root, dirs, _files in os.walk(HERE, topdown=False):
        for d in dirs:
            try:
                os.rmdir(os.path.join(root, d))
            except OSError:
                pass  # not empty — the owner's own files keep it standing
    left = []
    for root, _dirs, files in os.walk(HERE):
        for f in files:
            left.append(os.path.relpath(os.path.join(root, f), HERE))
    print(f"Removed {removed} installed file(s) from {HERE}.")
    if left:
        print("Left standing (not the installer's to take — made after the install):")
        for f in sorted(left):
            print(f"  {f}")
    else:
        try:
            os.rmdir(HERE)
            print("The install folder itself is empty and removed.")
        except OSError:
            print("The install folder stands empty.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
