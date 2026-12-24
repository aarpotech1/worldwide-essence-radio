"""WORLDWIDE ESSENCE RADIO — the house installer.

Copies the program from this folder into the owner's chosen home
(default: ~/WorldwideEssenceRadio, or the folder named on the
command line), verifies every copied file's SHA-256 against its
source, and writes the install record (.essence-radio-manifest.json
+ INSTALL-REPORT.txt) into the installed copy. The uninstaller
reads that same record and removes exactly what the installer
placed — nothing else.

Run:  python3 install.py [target-folder]
"""

import hashlib
import json
import os
import shutil
import sys
import time

# Every file the program needs, at its program-relative path. The
# package carries all of its assets — nothing is fetched at install
# time. The only things that come over the wire when she runs are
# live DATA: the station directory (Radio Browser) and the
# stations' own streams.
FILES = [
    "worldwide_essence_radio.py",
    "updater.py",
    "make_update_package.py",
    "install.py",
    "uninstall.py",
    "essence-radio-panel.html",
    "station/channel.json",
    "station/tracks/house-track-1.mp3",
    "station/tracks/house-track-2.mp3",
    "station/tracks/house-track-3.mp3",
    "station/tracks/house-track-4.mp3",
    "station/tracks/sonny-first-words.mp3",
    "updates/index.json",
    "updates/shelf.json",
    "updates/incoming/README.txt",
    "updates/refused/README.txt",
    "addon/essence-radio-addon.html",
    "addon/ADDON-README.txt",
    "invite-SAMPLE.cookie",
    "COOKIE-CONSENT.txt",
    "README.txt",
    "SOUND-DRIVERS.txt",
    "LICENSE.txt",
    "LISTING.txt",
    "MARKETING.txt",
    "BUILD-NOTES.txt",
]

HERE = os.path.dirname(os.path.abspath(__file__))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv):
    target = os.path.abspath(os.path.expanduser(
        argv[1] if len(argv) > 1 else "~/WorldwideEssenceRadio"))
    if os.path.abspath(target) == HERE:
        print("That is the folder the program already stands in — nothing to install.")
        return 0
    placed = []
    for rel in FILES:
        src = os.path.join(HERE, rel)
        if not os.path.isfile(src):
            print(f"MISSING FROM PACKAGE: {rel} — the install stops; nothing half-placed counts.")
            return 1
        dst = os.path.join(target, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        src_sha, dst_sha = sha256_file(src), sha256_file(dst)
        if src_sha != dst_sha:
            print(f"CHECKSUM MISMATCH after copy: {rel} — the install stops.")
            return 1
        placed.append({"path": rel, "sha256": dst_sha})
    manifest = {
        "program": "worldwide-essence-radio",
        "installed_at": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()),
        "target": target,
        "files": placed,
    }
    with open(os.path.join(target, ".essence-radio-manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")
    lines = [
        "WORLDWIDE ESSENCE RADIO — INSTALL REPORT",
        f"Installed: {manifest['installed_at']}",
        f"Target: {target}",
        f"Files placed and checksum-verified: {len(placed)}",
        "",
    ]
    lines += [f"  {p['path']}  {p['sha256'][:16]}…" for p in placed]
    lines += [
        "",
        "Run the core:   python3 worldwide_essence_radio.py",
        "Open the panel: essence-radio-panel.html",
        "Remove her clean:  python3 uninstall.py",
        "Terms: $0.99, once — BUY IT ONCE, IT'S YOURS. Updates free and automatic.",
    ]
    with open(os.path.join(target, "INSTALL-REPORT.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
