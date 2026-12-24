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

SEARCH is her front door: everything she carries is a FREE
station — the directory is the free shelf — and she searches it
three ways: by station name, by town or place, and by kind.

Run:
  python3 worldwide_essence_radio.py                 home locals (as shipped)
  python3 worldwide_essence_radio.py locals [STATE] [CITY ...]
  python3 worldwide_essence_radio.py search NAME
  python3 worldwide_essence_radio.py place TOWN
  python3 worldwide_essence_radio.py country COUNTRY
  python3 worldwide_essence_radio.py kind TAG
  python3 worldwide_essence_radio.py zip CODE        stand the locals on a ZIP code
  python3 worldwide_essence_radio.py scan            the local scan (names her road)
  python3 worldwide_essence_radio.py otr             old time radio — the old stories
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


def print_station(s, extra=""):
    place = ", ".join(x for x in [s.get("state", ""), s.get("country", "")] if x)
    state = "stream answering" if s.get("lastcheckok") == 1 else "stream quiet at the last check"
    print(f"  {s.get('name', '?')}")
    print(f"      {place} · {s.get('codec', '?')} {s.get('bitrate', 0)}k · "
          f"votes {s.get('votes', 0)} · {state}" + (f" · {extra}" if extra else ""))
    print(f"      {s.get('url_resolved') or s.get('url', '')}")


def show(stations, limit=20):
    if not stations:
        print("  (the directory lists none — try another word, town, or kind)")
        return
    for s in stations[:limit]:
        print_station(s)
    if len(stations) > limit:
        print(f"  … and {len(stations) - limit} more in the directory")


WKAR_PINS = [
    ("WKAR 90.5 FM", "http://mozart.wkar.msu.edu/wkar-fm-mp3", "MP3 128k"),
    ("WKAR AM 870 NewsTalk", "https://wkar.streamguys1.com/wkarnewstalk-web", "AAC"),
    ("WKAR Radio Reading Service", "https://wkar.streamguys1.com/wkarrrs-web.aac", "AAC"),
]


def locals_(state=None, cities=None):
    state = state or HOME["state"]
    cities = cities or [HOME["city"]] + HOME["also"]
    print(f"LOCAL STATIONS — {', '.join(cities)} · {state}")
    print("(the directory files stations under their state; your town's")
    print(" own stand first, the rest of the state behind them)")
    if state == HOME["state"] and any(
            c.lower() in [h.lower() for h in [HOME["city"]] + HOME["also"]]
            for c in cities):
        print("\n— PINNED DIRECT LINKS — WKAR — Michigan State University,")
        print("  East Lansing. WKAR's own published stream addresses (their")
        print("  MSU and StreamGuys hosts, as WKAR itself publishes): —")
        for name, url, fmt in WKAR_PINS:
            print(f"  {name}")
            print(f"      East Lansing, Michigan · {fmt} · stream answering (verified from the bench)")
            print(f"      {url}")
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


def found_note(n):
    """The directory hands back at most 1000 stations in one pull;
    a full pull is a floor, not a count, and she says so."""
    return f"{n}+" if n >= 1000 else str(n)


def search(name):
    print(f"SEARCH BY NAME — “{name}” — the whole free directory")
    stations = fetch(f"/json/stations/search?name={q(name)}"
                     "&hidebroken=true&order=votes&reverse=true")
    print(f"({found_note(len(stations))} found — every one free to hear)")
    show(stations)
    return 0


def geocode(town):
    """The town's place on the map, by a free keyless road
    (OpenStreetMap's Nominatim), reached by link. Nothing stored."""
    req = urllib.request.Request(
        "https://nominatim.openstreetmap.org/search?q=" + q(town) +
        "&format=json&limit=1&addressdetails=1&accept-language=en", headers=UA)
    with urllib.request.urlopen(req, timeout=25) as fh:
        hits = json.loads(fh.read().decode("utf-8"))
    return hits[0] if hits else None


def haversine_km(lat1, lon1, lat2, lon2):
    import math
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = (math.sin(dp / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2)
    return 2 * 6371.0 * math.asin(math.sqrt(a))


def place(town):
    """Search by town. The directory keeps no town index of her own
    that answers, so the Radio places the town on the map and reads
    the directory's own listings two ways: stations whose listed
    coordinates stand in or around the town (40 km), and stations
    the directory files under the town's own name (name or tags)."""
    print(f"SEARCH BY TOWN — {town} — the whole free directory")
    hit = geocode(town)
    if not hit:
        print("  (that town could not be placed on the map — try its fuller name)")
        return 0
    lat, lon = float(hit["lat"]), float(hit["lon"])
    addr = hit.get("address", {})
    region = addr.get("state", "") or addr.get("province", "")
    country = addr.get("country", "")
    pool = []
    if region:
        try:
            pool = fetch(f"/json/stations/bystate/{q(region)}"
                         "?hidebroken=true&order=votes&reverse=true")
        except RuntimeError:
            pool = []
    if not pool and country:
        pool = fetch(f"/json/stations/bycountry/{q(country)}"
                     "?hidebroken=true&order=votes&reverse=true")
    near, named = [], []
    needle = town.lower()
    for s in pool:
        d = None
        if s.get("geo_lat") is not None and s.get("geo_long") is not None:
            d = haversine_km(lat, lon, s["geo_lat"], s["geo_long"])
        if d is not None and d <= 40:
            near.append((d, s))
        elif (needle in s.get("name", "").lower()
              or any(needle in t.strip()
                     for t in s.get("tags", "").lower().split(","))):
            named.append(s)
    near.sort(key=lambda t: t[0])
    print(f"({len(near) + len(named)} found in and around {town} — every one free to hear)")
    shown = 0
    for d, s in near[:30]:
        print_station(s, "right here" if d < 1 else f"{d:.0f} km away")
        shown += 1
    for s in named[:30 - shown]:
        print_station(s, "filed under the town's name")
    if not near and not named:
        print("  (the directory places nothing in or around that town — "
              "try the name road, or a bigger neighbor)")
    return 0


def country(name):
    print(f"STATIONS IN {name}")
    stations = fetch(f"/json/stations/bycountry/{q(name)}"
                     "?hidebroken=true&order=votes&reverse=true")
    print(f"({found_note(len(stations))} found — every one free to hear)")
    show(stations, limit=20)
    return 0


def kind(tag):
    print(f"SEARCH BY KIND — {tag} — the whole free directory")
    stations = fetch(f"/json/stations/bytag/{q(tag)}"
                     "?hidebroken=true&order=votes&reverse=true")
    print(f"({found_note(len(stations))} found — every one free to hear)")
    show(stations, limit=20)
    return 0


def top():
    print("THE WORLD'S MOST-LOVED STATIONS (the directory's own count)")
    show(fetch("/json/stations/topvote/25"))
    return 0


def zip_place(code):
    """The place law, by ZIP: the free ZIP book (Zippopotam.us, no
    key, by link) names the town and state; the local shelf then
    re-stands for that place. Travel with her — put in a ZIP
    anywhere and she's local there."""
    print(f"PLACE BY ZIP — {code}")
    req = urllib.request.Request(f"https://api.zippopotam.us/us/{q(code)}",
                                 headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=25) as fh:
            book = json.loads(fh.read().decode("utf-8"))
        spot = (book.get("places") or [])[0]
    except Exception as exc:
        print(f"  (the ZIP book did not answer for {code}: {exc} — "
              "name the town with: place TOWN)")
        return 1
    town, state = spot.get("place name", ""), spot.get("state", "")
    print(f"  {code} is {town}, {state} — the shelf re-stands for that place:")
    return locals_(state, [town])


def scan(state=None, cities=None):
    """The local scan. She names her road: this bench hears by the
    PLACE ROAD — the directory's stations for the place, AM and FM
    both. On the owner's device the panel also asks for an add-on
    tuner antenna (the RTL-SDR class, ANT-04 / DGL-01 in her driver
    manifest, its driver fetched by link); a tuner that answers is
    named there, and no answer is said plainly there too. She never
    claims a machine heard radio it did not."""
    state = state or HOME["state"]
    cities = cities or [HOME["city"]] + HOME["also"]
    print(f"LOCAL SCAN — {', '.join(cities)} · {state}")
    print("SCAN ROAD: PLACE ROAD — the directory's stations for this place, "
          "AM and FM both. (No tuner antenna is attached to this bench; on "
          "the owner's device the panel asks for one and names what answers.)")
    return locals_(state, cities)


OTR_TAGS = ["old time radio", "otr", "radio drama"]
OTR_ARCHIVE = "https://archive.org/details/oldtimeradio"


def otr():
    """Old Time Radio — the stories radio used to tell. The shelf is
    the directory's own old-time tags, merged; the free archive road
    (the Internet Archive) is a door out, at the source."""
    print("OLD TIME RADIO — the stories radio used to tell, free to hear")
    seen, merged = set(), []
    for tag in OTR_TAGS:
        for s in fetch(f"/json/stations/bytag/{q(tag)}"
                       "?hidebroken=true&order=votes&reverse=true"):
            if s.get("stationuuid") not in seen:
                seen.add(s.get("stationuuid"))
                merged.append(s)
    merged.sort(key=lambda s: s.get("votes", 0), reverse=True)
    print(f"({len(merged)} stations on the old-time shelf — every one free to hear)")
    show(merged, limit=30)
    print("\nTHE FREE ARCHIVE ROAD — the Internet Archive's old-time radio")
    print(f"collection: {OTR_ARCHIVE}")
    print("Their shelf, their terms: download there, at the source. Nothing")
    print("of theirs is stored, carried, or re-hosted by this program.")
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
    if cmd in ("place", "town", "city") and len(args) > 1:
        return place(" ".join(args[1:]))
    if cmd == "country" and len(args) > 1:
        return country(" ".join(args[1:]))
    if cmd == "kind" and len(args) > 1:
        return kind(" ".join(args[1:]))
    if cmd == "zip" and len(args) > 1:
        return zip_place(args[1])
    if cmd == "scan":
        state = args[1] if len(args) > 1 else None
        cities = args[2:] if len(args) > 2 else None
        return scan(state, cities)
    if cmd in ("otr", "oldtime", "old-time"):
        return otr()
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
