"""WORLDWIDE ESSENCE RADIO — the core.

A worldwide radio by AARPOTECH. She reads the Radio Browser
community directory (free, no key, by link) and hands the listener
a station: the listener's own locals first, then the whole world.
She plays the station's own stream — the stream stays the
station's, and she says so. Nothing of the directory's or any
station's is stored; the directory is reached by link, every time.

She also carries CAPTAIN RICK'S RADIO STATION — the Captain's own
channel, built from his own material in the house library (his
claim-free generated music tracks and his own recordings), standing
first in the lineup, labeled honestly as his. It plays through the
Essence player, like every station in this Radio.

Run:
  python3 worldwide_essence_radio.py                 home locals (as shipped)
  python3 worldwide_essence_radio.py locals [STATE] [CITY ...]
  python3 worldwide_essence_radio.py search NAME
  python3 worldwide_essence_radio.py country COUNTRY
  python3 worldwide_essence_radio.py kind TAG
  python3 worldwide_essence_radio.py top             the world's most-loved
  python3 worldwide_essence_radio.py captain         the Captain's own station
  python3 worldwide_essence_radio.py check URL       does a stream answer?
  python3 worldwide_essence_radio.py --update        check + apply updates

Standard library only. Python 3.
"""

import json
import os
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "WorldwideEssenceRadio/1.0 (AARPOTECH)"}
MIRRORS = [
    "https://de1.api.radio-browser.info",
    "https://de2.api.radio-browser.info",
    "https://nl1.api.radio-browser.info",
]

# Home ground, as shipped: the Captain's ground. The panel asks the
# device for the listener's own place the platform way; this core
# stands on the shipped home ground unless told otherwise.
HOME = {"city": "Lansing", "also": ["East Lansing", "Holt"],
        "state": "Michigan", "country": "United States"}


def fetch(path, timeout=25):
    """Read the directory by link, mirror to mirror, until one answers."""
    last = None
    for base in MIRRORS:
        try:
            req = urllib.request.Request(base + path, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as fh:
                return json.loads(fh.read().decode("utf-8"))
        except Exception as exc:  # try the next mirror
            last = exc
    raise RuntimeError(f"the directory did not answer on any mirror: {last}")


def q(text):
    return urllib.parse.quote(str(text), safe="")


def show(stations, limit=20):
    if not stations:
        print("  (the directory lists none — try another word, town, or kind)")
        return
    for s in stations[:limit]:
        place = ", ".join(x for x in [s.get("state", ""), s.get("country", "")] if x)
        print(f"  {s.get('name', '?')}")
        print(f"      {place} · {s.get('codec', '?')} {s.get('bitrate', 0)}k · "
              f"votes {s.get('votes', 0)}")
        print(f"      {s.get('url_resolved') or s.get('url', '')}")
    if len(stations) > limit:
        print(f"  … and {len(stations) - limit} more in the directory")


def locals_(state=None, cities=None):
    state = state or HOME["state"]
    cities = cities or [HOME["city"]] + HOME["also"]
    print(f"LOCAL STATIONS — {', '.join(cities)} · {state}")
    print("(the directory files stations under their state; your town's")
    print(" own stand first, the rest of the state behind them)")
    stations = fetch(f"/json/stations/bystate/{q(state)}"
                     "?hidebroken=true&order=votes&reverse=true")
    own = [s for s in stations
           if any(c.lower() in s.get("name", "").lower() for c in cities)]
    print(f"\n— your town's own ({len(own)} in the directory) —")
    show(own, limit=30)
    rest = [s for s in stations if s not in own]
    print(f"\n— the rest of {state} ({len(rest)} in the directory) —")
    show(rest, limit=10)
    return 0


def search(name):
    print(f"STATIONS NAMED “{name}” — the whole world")
    show(fetch(f"/json/stations/search?name={q(name)}"
               "&hidebroken=true&order=votes&reverse=true&limit=40"))
    return 0


def country(name):
    print(f"STATIONS IN {name}")
    show(fetch(f"/json/stations/bycountry/{q(name)}"
               "?hidebroken=true&order=votes&reverse=true"), limit=20)
    return 0


def kind(tag):
    print(f"STATIONS OF A KIND — {tag}")
    show(fetch(f"/json/stations/bytag/{q(tag)}"
               "?hidebroken=true&order=votes&reverse=true"), limit=20)
    return 0


def top():
    print("THE WORLD'S MOST-LOVED STATIONS (the directory's own count)")
    show(fetch("/json/stations/topvote/25"))
    return 0


def captain():
    path = os.path.join(HERE, "station", "channel.json")
    with open(path) as fh:
        chan = json.load(fh)
    print(chan["station"].upper())
    print(chan["what"])
    print(f"Player: {chan['player']}")
    print("\n— the rotation in this package —")
    for item in chan["rotation_in_package"]:
        full = os.path.join(HERE, "station", item["file"])
        there = "aboard" if os.path.isfile(full) else "MISSING"
        print(f"  {item['title']} — {item['kind']} [{there}]")
    print("\n— the full shelf, standing in the house library —")
    for name in chan["full_shelf_in_house_library"]:
        print(f"  {name}")
    print("\n" + chan["note"])
    return 0


def check(url):
    """Does the stream answer? A short ranged read, honestly reported."""
    print(f"STREAM CHECK — {url}")
    req = urllib.request.Request(url, headers={**UA, "Range": "bytes=0-8191"})
    try:
        with urllib.request.urlopen(req, timeout=20) as fh:
            head = fh.read(256)
            print(f"  ANSWERS — HTTP {fh.status}, "
                  f"type {fh.headers.get('Content-Type', '?')}, "
                  f"first bytes {len(head)} read")
        return 0
    except Exception as exc:
        print(f"  DID NOT ANSWER — {exc}")
        return 1


def main(argv):
    args = argv[1:]
    if not args:
        return locals_()
    cmd = args[0].lower()
    if cmd == "locals":
        state = args[1] if len(args) > 1 else None
        cities = args[2:] if len(args) > 2 else None
        return locals_(state, cities)
    if cmd == "search" and len(args) > 1:
        return search(" ".join(args[1:]))
    if cmd == "country" and len(args) > 1:
        return country(" ".join(args[1:]))
    if cmd == "kind" and len(args) > 1:
        return kind(" ".join(args[1:]))
    if cmd == "top":
        return top()
    if cmd == "captain":
        return captain()
    if cmd == "check" and len(args) > 1:
        return check(args[1])
    if cmd == "--update":
        import updater
        return updater.main(["updater.py"])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
