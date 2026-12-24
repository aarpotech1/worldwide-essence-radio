WORLDWIDE ESSENCE RADIO
A worldwide radio, by AARPOTECH. Essence's own radio.

"Essence has to have her own radio. You can pick up any station
anywhere, any local station. Just pick up and listen to Essence —
Essence will take you to whatever station you like."
— the Captain, December 23, 2026

TERMS — THE CAPTAIN'S WORD
--------------------------
Price: $0.99, once. Install her on your browser for 99 cents.
BUY IT ONCE — IT'S YOURS.
Lifetime ownership. No expiry, no rental term, no renewal, ever.
Updates are FREE and AUTOMATIC, for life (see UPDATES below).
Under the AARPOTECH Attribution License (LICENSE.txt).

WHAT SHE DOES
-------------
* YOUR LOCALS, AUTOMATICALLY: the moment she opens, she stands
  ready on the listener's own local stations first — no setup,
  no hunting. As shipped she stands on the Captain's home ground
  (Lansing / Holt, Michigan). The listener can stand her on their
  own ground two ways: let the device say where home is (she
  asks the platform way — the browser asks the listener first,
  and the face says exactly that), or name a town by hand. The
  world stands behind the locals, always.
* THE WHOLE WORLD: 70,000+ stations in the Radio Browser
  community directory (free, no key, reached BY LINK), searchable
  by station name, by country, by town, and by kind — plus the
  directory's own most-loved list. Pick a station and she plays
  the station's own stream, in the ESSENCE PLAYER (below).
* THE ESSENCE PLAYER: every station plays in OUR OWN player —
  the house player machinery, the player window on her face.
  Essence takes you to the station; the stream itself is the
  station's own, and her face says so while it plays.
* CAPTAIN RICK'S RADIO STATION: the Captain's OWN channel,
  standing FIRST in the lineup under his name. His own material
  only — his claim-free generated music tracks and his own
  recordings, as they exist in the house library — labeled
  honestly as his channel (station/channel.json names every
  track and where it lives). And his station USES ESSENCE TO
  PLAY: it plays through the Essence player, the same player as
  every station in this Radio. When his channel comes on, it
  comes on in our own player.
* THE MUSIC SERVICES SHELF: Spotify and the other music places
  (Apple Music, YouTube Music, Amazon Music, Tidal, Deezer,
  Pandora, iHeartRadio) as LINKED DOORS into Essence — their
  official link roads in, on Essence's terms. A door takes the
  listener into their service, in their player, under their
  name; nothing of theirs is stored, copied, or played through
  our player. The doors are the road in, ready and waiting —
  the contract itself is the Captain's paper to sign when
  they come.

HER FACE
--------
Essence's own branding — she is the Essence face of the house.
Windows and menus, per the house law: an INDEX (her medallion,
the player window, the SOUND switch) and every room on its own
screen — the Captain's station, your locals, the world search,
the Music Services shelf, and the about screen. Big plain
controls a finger cannot miss. Sound for EVERY button, behind
its switch — ON by default, and the first tap anywhere unlocks
the phone's audio, so a switch that says ON means sound heard.
She takes a finger and a mouse alike: a mouse is a controller
on this Radio, the same press either way.

PHONES — ALL OF THEM
--------------------
The panel runs on all phones: iPhone Safari (including older)
named first, and Android Chrome. HLS streams are labeled where
they stand (they play on iPhone/Safari). The Python core runs
on Windows and Linux (Python 3, standard library only) and
prints the stations and their stream addresses.

ALL ASSETS IN THE DOWNLOAD
--------------------------
The package carries the program's own assets inside it — the
panel, the core, the papers, and the Captain's own tracks for
his station (his material, aboard by right). The only things
that come over the wire when she runs are live DATA and other
people's streams: the station directory (by link) and each
station's own stream. That is the whole list.

WHAT'S IN THE PACKAGE
---------------------
  worldwide_essence_radio.py   the core (readable source)
  updater.py                   the automatic updater (readable source)
  make_update_package.py       the house update-package maker
  install.py / uninstall.py    the house installer and uninstaller
  essence-radio-panel.html     her face — the panel
  station/channel.json         the Captain's channel manifest
  station/tracks/              his starter rotation, aboard
  updates/index.json           the house update index (shelf record)
  updates/shelf.json           what has been applied to this copy
  updates/incoming/            where update packages land
  updates/refused/             refused packages sit here, unapplied
  addon/                       the Essence Browser add-on form (optional)
  README.txt                   this file
  SOUND-DRIVERS.txt            the sound-driver manifest
  LICENSE.txt                  the AARPOTECH Attribution License
  LISTING.txt                  the store listing copy
  MARKETING.txt                the launch post copy
  BUILD-NOTES.txt              how she was built and proven

RUNNING HER
-----------
  python3 worldwide_essence_radio.py            home locals, as shipped
  python3 worldwide_essence_radio.py locals Michigan Lansing
  python3 worldwide_essence_radio.py search WKAR
  python3 worldwide_essence_radio.py country Japan
  python3 worldwide_essence_radio.py kind jazz
  python3 worldwide_essence_radio.py top
  python3 worldwide_essence_radio.py captain
  python3 worldwide_essence_radio.py check <stream-url>
  python3 worldwide_essence_radio.py --update   check + apply updates
  python3 updater.py --report                   read the update shelf
  python3 install.py                            install her properly

Or open essence-radio-panel.html — she stands ready on your
locals the moment she opens.

UPDATES — FREE, AUTOMATIC, FOR LIFE
-----------------------------------
Each update ships as its own update package (the house form, the
same mechanism as the Tricorder's Update 1.1). The updater checks
the house — the program's private shelf on the aarpotech1
GitHub — downloads new packages in order, verifies every file's
SHA-256 checksum, applies them automatically, purges the staging
shelf, and reports plainly what applied and when (updates/
shelf.json keeps the record). A package whose checksums do not
match is REFUSED — moved to updates/refused/, never applied.
Nobody pays for an update, ever.

THE ADD-ON — OPTIONAL
---------------------
The Radio is also the add-on: addon/ carries her in the form
that plugs into the Essence Browser (the Captain's browser) —
"install Essence on your browser for only 99 cents." The
Essence Browser herself is NOT updated or changed by this; the
Radio is a separate add-on in the house button form, like the
ISS button. Optional means optional — nothing forced, nothing
auto-installed; the owner adds her by choice and takes her out
the same way. See addon/ADDON-README.txt.

DATA AND CREDIT
---------------
Station directory: the Radio Browser community directory
(radio-browser.info) — free, open, no key; this program reads it
by link and stores none of it. When a listener picks a station,
the Radio counts the click back to the directory by its own
road (the directory's click link), the directory's courtesy.
Streams: each station's own, under that station's terms; this
program only tunes them in.
Music Services: the services are their owners'; the doors are
their official public web roads in.
The Captain's tracks: his claim-free generated music and his
own recordings — his material, aboard by right.

"Worldwide Essence Radio, by AARPOTECH"
AARPOTECH, Lansing, Michigan — est. 2002.
