#!/usr/bin/env python3
"""Build the ra-patches index: which romhacks apply to which ROM, per console.

JoeyOS's copy of chameleon-data's builder (Chameleon is no longer maintained). The
"Romhack index" Action runs it (every 15 minutes, when RAPatches has changed) and publishes the result to this repo's `data` branch, which the
app reads from raw.githubusercontent.com. Only public sources are used (RAPatches and the
libretro-database No-Intro dats) and only the Python standard library, plus py7zr to list
the few archives RAPatches ships as .7z.


The app's romhack tool (and the club's Romhack of the Month) look up a base ROM's CRC and
offer the hacks made for it, from RetroAchievements' RAPatches repository. RAPatches stores
each hack as an archive under `System/Type/.../<gameid>-<name>.zip`, and the archive holds a
patch named after No-Intro: `Base Game - Hack Name (v2.0).bps`. So both facts we need are
here without the RetroAchievements API:

- the **base game**, from the RAPatches base-game folder (falling back to the patch filename
  for translations, which file by language), resolved to its CRC through the No-Intro dats, and
- the **format** (bps/ips/xdelta), from the patch's extension, which the app needs to parse it.

The patch filename lives in the archive's central directory at the very end of the file, so a
short range request reads it without pulling the whole (often tens of MB) archive. The result
is `<out>/<shortname>.json`: `{ base_crc: [ {name, type, path, format} ] }`, exactly what
`RaPatches.parse` reads. A hack whose base cannot be resolved is skipped, so a wrong guess is
never published. Run from the repo root:

    python tools/build_rapatches.py                        # every system, into build/ra-patches
    python tools/build_rapatches.py --system GBA --out x   # one, for a quick check
"""
import argparse
import io
import json
import os
import re
import struct
import urllib.error
import urllib.parse
import time
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nointro  # noqa: E402

TREE = "https://api.github.com/repos/RetroAchievements/RAPatches/git/trees/main?recursive=1"
RAW = "https://github.com/RetroAchievements/RAPatches/raw/refs/heads/main/"
UA = {"User-Agent": "JoeyOS ra-patches builder"}

# The No-Intro/Redump dat (libretro-database system name) for each shortname: what a platform
# pack's `LIBRETRO:` source declared in chameleon-data, carried here so nothing else is needed.
LIBRETRO = {
    "3do": "The 3DO Company - 3DO", "atari2600": "Atari - 2600", "dreamcast": "Sega - Dreamcast",
    "fds": "Nintendo - Family Computer Disk System", "gamegear": "Sega - Game Gear",
    "gb": "Nintendo - Game Boy", "gba": "Nintendo - Game Boy Advance",
    "gbc": "Nintendo - Game Boy Color", "gc": "Nintendo - GameCube",
    "genesis": "Sega - Mega Drive - Genesis", "master": "Sega - Master System - Mark III",
    "msx": "Microsoft - MSX|Microsoft - MSX2|mame-msx1_flop|mame-msx2_flop|mame-msx2p_flop|mame-msxr_flop", "n64": "Nintendo - Nintendo 64", "nds": "Nintendo - Nintendo DS",
    "neogeocd": "SNK - Neo Geo CD", "nes": "Nintendo - Nintendo Entertainment System",
    "ngp": "SNK - Neo Geo Pocket", "pcfx": "NEC - PC-FX", "ps2": "Sony - PlayStation 2",
    "psp": "Sony - PlayStation Portable", "psx": "Sony - PlayStation", "saturn": "Sega - Saturn",
    "sega32x": "Sega - 32X", "segacd": "Sega - Mega-CD - Sega CD", "sg1000": "Sega - SG-1000",
    "snes": "Nintendo - Super Nintendo Entertainment System",
    "tg16": "NEC - PC Engine - TurboGrafx 16|NEC - PC Engine CD - TurboGrafx-CD", "wii": "Nintendo - Wii",
}

# RAPatches' top-level console folder -> the pack shortname the app matches on. Folders with
# no console pack (DLC, Removed, Standalone, Saves, Incompatible) are simply absent, so their
# files are skipped. Regional names follow the packs (MD -> genesis, PC Engine -> tg16).
SYSTEMS = {
    "3DO": "3do", "Amstrad CPC": "amstradcpc", "Apple II": "appleii",
    "Arcadia 2001": "arcadia2001", "Atari 2600": "atari2600", "Atari Jaguar": "atarijaguar",
    "Dreamcast": "dreamcast", "Famicom Disk System": "fds", "GBA": "gba", "GBC": "gbc",
    "Game Boy": "gb", "Game Gear": "gamegear", "GameCube": "gc", "MD": "genesis", "MSX": "msx",
    "Master System": "master", "N64": "n64", "NDS": "nds", "NES": "nes",
    "Neo Geo CD": "neogeocd", "Neo Geo Pocket": "ngp", "Nintendo 64DD": "n64",
    "PC Engine CD": "tg16", "PC Engine": "tg16", "PC-FX": "pcfx", "PS2": "ps2",
    "PlayStation Portable": "psp", "PlayStation": "psx", "Pokemon Mini": "pokemonmini",
    "SG-1000": "sg1000", "SNES": "snes", "Saturn": "saturn", "Sega 32X": "sega32x",
    "Sega CD": "segacd", "Wii": "wii",
}

PATCH_EXTS = (".bps", ".ips", ".xdelta", ".xdelta3", ".ups")
# The formats that carry the CRC of the file they apply to.
SOURCE_EXTS = (".bps", ".ups")


def _open(url, headers=None):
    auth = {}
    # In Actions the API gets the job token: 1000 requests/hour instead of 60 anonymous.
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
        auth = {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"]}
    req = urllib.request.Request(url, headers={**UA, **auth, **(headers or {})})
    # A server hiccup (500, 502, 503, 504, a dropped connection, a timeout) gets three more
    # tries before the run fails. A real answer fails straight away: 404, or the 501 GitHub
    # gives every time for some archives' range requests.
    for wait in (5, 20, 60, None):
        try:
            return urllib.request.urlopen(req, timeout=120)
        except urllib.error.HTTPError as e:
            if e.code not in (500, 502, 503, 504) or wait is None:
                raise
            print(f"HTTP {e.code} from {url}; trying again in {wait}s", file=sys.stderr)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if wait is None:
                raise
            print(f"{e} from {url}; trying again in {wait}s", file=sys.stderr)
        time.sleep(wait)


def _get(url, headers=None):
    with _open(url, headers) as r:
        return r.read()


def _zip_names(url):
    """Every file name in the zip at [url], read from its central directory with range requests.

    The end-of-central-directory record in the tail says where the directory starts and how big
    it is; when the directory reaches back past the tail, just that range is fetched. Raises on a
    failed read and on a directory it can't parse, so a garbled response is retried next run
    rather than cached as an archive with no patch in it.
    """
    try:
        with _open(url, {"Range": "bytes=-16384"}) as r:
            tail = r.read()
            span = r.headers.get("Content-Range", "")
    except urllib.error.HTTPError as e:
        # GitHub answers 416 when the archive is smaller than the range asked for, rather than
        # sending the whole file. Such an archive is under 16 KB, so just fetch all of it.
        # (Found porting this from chameleon-data: every small patch was silently dropped.)
        # Some archives get "501 Unsupported client range" every time, though the whole file
        # downloads fine; those are fetched whole too (once: the result is cached).
        if e.code not in (416, 501):
            raise
        tail, span = _get(url), ""
    total = int(span.rsplit("/", 1)[1]) if "/" in span and span.rsplit("/", 1)[1].isdigit() else len(tail)
    end = tail.rfind(b"PK\x05\x06")
    if end < 0 or end + 22 > len(tail):
        raise ValueError("no end-of-central-directory record")
    count, size, offset = struct.unpack("<HII", tail[end + 10 : end + 20])
    if offset == 0xFFFFFFFF or size == 0xFFFFFFFF:
        raise ValueError("zip64 archive")  # not used for patch archives this size
    start = total - len(tail)
    if offset >= start:
        directory = tail[offset - start : offset - start + size]
    else:
        directory = _get(url, {"Range": f"bytes={offset}-{offset + size - 1}"})
    names, i = [], 0
    while i + 46 <= len(directory) and directory[i : i + 4] == b"PK\x01\x02":
        flags = struct.unpack("<H", directory[i + 8 : i + 10])[0]
        n, x, c = struct.unpack("<HHH", directory[i + 28 : i + 34])
        raw = directory[i + 46 : i + 46 + n]
        names.append(raw.decode("utf-8" if flags & 0x800 else "cp437", "replace"))
        i += 46 + n + x + c
    if len(names) != count:
        raise ValueError(f"central directory lists {len(names)} of {count} files")
    return names


def _7z_names(url):
    """Every file name in the 7z at [url], in archive order. A 7z's directory is compressed, so
    the whole archive is fetched (once ever, thanks to the formats cache) and listed."""
    import py7zr  # only needed here, so a zip-only run works without it

    with py7zr.SevenZipFile(io.BytesIO(_get(url))) as archive:
        return [f.filename for f in archive.list() if not f.is_directory]


def bps_sources(path):
    """{patch name: the CRC of the exact file it applies to}, read from each BPS and UPS in the archive.

    Both end with their source file's CRC, so this needs no title at all: it is what puts a hack
    on the one version of a game it was made from (Crystal Legacy needs Pokemon Crystal, not its
    Rev 1), places one whose name matches nothing, and each disk's patch on its own disk. The app applies a
    7z's first patch, so a 7z gives only that one. Raises on a failed read.
    """
    data = _get(RAW + urllib.parse.quote(path))
    if path.lower().endswith(".7z"):
        import py7zr
        import tempfile

        out, first = {}, None
        with tempfile.TemporaryDirectory() as folder:
            with py7zr.SevenZipFile(io.BytesIO(data)) as archive:
                listed = [f.filename for f in archive.list() if not f.is_directory]
                archive.extractall(folder)
            first = next((n for n in listed if n.lower().endswith(PATCH_EXTS)), None)
            if first and first.lower().endswith(SOURCE_EXTS):
                with open(os.path.join(folder, first), "rb") as f:
                    out[first] = f.read()
    else:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            out = {n: archive.read(n) for n in archive.namelist() if n.lower().endswith(SOURCE_EXTS)}
    return {
        n: f"{struct.unpack('<I', b[-12:-8])[0]:08x}"
        for n, b in out.items()
        if b[:4] in (b"BPS1", b"UPS1") and len(b) >= 16
    }


def tree():
    """Every patch archive in the repo, as (system, type, path, blob sha).

    The blob sha is git's fingerprint of the file's contents, so it changes exactly when the
    archive does: it's the key the formats cache (see build) remembers each archive by."""
    data = json.loads(_get(TREE))
    if data.get("truncated"):
        # GitHub cuts long recursive listings short; publishing from one would drop hacks.
        raise SystemExit("RAPatches tree listing was truncated: refusing to build from it.")
    for node in data["tree"]:
        if node["type"] != "blob":
            continue
        path = node["path"]
        if not path.lower().endswith((".zip", ".7z")):
            continue
        parts = path.split("/")
        if len(parts) < 3:
            continue
        yield parts[0], parts[1], path, node["sha"]


def inner_patch(path):
    """(patch filename, format) read from the archive's tail; ("", "") when the archive was
    read but holds no patch we recognise (cached, so it isn't re-read every run); (None, None)
    when the read itself failed (not cached, so the next run tries again).

    The central directory sits at the end of a zip, so range requests read the names inside
    without the whole archive. A 7z is fetched whole and listed. The app applies a 7z's first
    patch, so only that one is named, and (name, "?") marks a 7z holding no patch we recognise.
    """
    url = RAW + urllib.parse.quote(path)
    if path.lower().endswith(".7z"):
        try:
            found = [n for n in _7z_names(url) if n.lower().endswith(PATCH_EXTS)]
        except Exception:
            return None, None
        if not found:
            return os.path.basename(path), "?"
        return found[0], found[0].rsplit(".", 1)[1].lower()
    try:
        listing = _zip_names(url)
    except Exception:
        return None, None
    # Every patch in the archive: some ship one per region and variant (Super Mario Sunshine's
    # QoL Enhancement: USA/Europe/Japan/Korea, 30 and 60 FPS), each becoming its own entry.
    names = sorted({n for n in listing if n.lower().endswith(PATCH_EXTS) and not n.endswith("/")})
    if not names:
        return "", ""
    # The newest revision first when several ship together, so the CRC the site knows wins.
    best = max(names)
    return "\n".join(names), best.rsplit(".", 1)[1].lower()


def hack_name(patch_name, base, fallback):
    """A readable name for one hack, for the app to show under its base game.

    The patch inside the archive is No-Intro named ("Base Game - Hack Name (v2.0).bps"), so
    its filename carries the real title the archive's own slug ("695-dkl3-dinkydixiehack")
    does not. We drop the extension and, when the name leads with the base game the app
    already shows as the row's heading, that redundant prefix too, leaving "Dinky & Dixie
    Hack (v2.0)". A 7z, whose inner name we cannot read cheaply, keeps the slug fallback.
    """
    stem = os.path.splitext(patch_name)[0].strip()
    if not stem:
        return fallback
    prefix = base + " - "
    if stem.lower().startswith(prefix.lower()) and len(stem) > len(prefix):
        stem = stem[len(prefix):].strip()
    return stem or fallback


# Consoles matched by file name first in the app (see the .names.json files).
NAMED = {"psx", "ps2", "psp", "nds", "saturn", "segacd"}

REGION_WORDS = ("USA", "Europe", "Japan", "Korea", "World", "Australia", "Brazil", "China",
                "France", "Germany", "Spain", "Italy", "Asia", "Taiwan", "Rev ")


def _region_tags(name):
    """The region and revision tags in a name: "(USA)", "(Rev 1)", "(En,Fr,De)" ..."""
    return {t for t in re.findall(r"\([^)]*\)", name)
            if any(w in t for w in REGION_WORDS) or re.fullmatch(r"\((?:[A-Z][a-z],?)+\)", t)}


def _regions(name):
    """The regions and revision a name says, word by word: "(USA, Canada)" -> {USA, Canada}."""
    out = set()
    for t in re.findall(r"\(([^)]*)\)", name):
        for part in (p.strip() for p in t.split(",")):
            if part.startswith("Rev ") or any(part == w.strip() for w in REGION_WORDS):
                out.add(part)
    return out


def for_region(resolver, crcs, inner):
    """The CRCs among [crcs] for the region (and revision) the patch [inner] names, so a USA
    patch is only offered for a USA disc. All of [crcs] when it names none or nothing matches."""
    want = _regions(inner.replace("\\", "/").rsplit("/", 1)[-1])
    if not want:
        return crcs
    hit = {c for c in crcs if want <= _regions(resolver.name_of_crc.get(c, ""))}
    # A patch naming no revision is for the first release, when that's among the matches.
    if hit and not any(w.startswith("Rev ") for w in want):
        first = {c for c in hit if not any(w.startswith("Rev ") for w in _regions(resolver.name_of_crc.get(c, "")))}
        hit = first or hit
    return hit or crcs


def rom_crcs(resolver, short, need, by_name):
    """The CRCs to list a patch under: just [need], the ROM the patch itself says it's for, when
    known, else every version of the game its name matched ([by_name]).

    The app finds disc and DS games by catalogue name or disc ID, so one whose ROM the catalogue
    doesn't have stays listed under the named versions too, or it could no longer be found."""
    if not need:
        return sorted(by_name)
    if (short in NAMED or short in ("gc", "wii")) and need not in resolver.name_of_crc:
        return sorted({need} | set(by_name))
    return [need]


def variant_name(inner, base, fallback):
    """A readable name for one of several patches in an archive: "QoL Enhancement (60 FPS)"
    from "USA/Super Mario Sunshine (USA) (QoL Enhancement) (60 FPS).xdelta"."""
    stem = os.path.splitext(inner.replace("\\", "/").rsplit("/", 1)[-1])[0]
    tags = [t for t in re.findall(r"\([^)]*\)", stem) if t not in _region_tags(stem)]
    rest = re.sub(r"\([^)]*\)", "", stem).strip()
    if rest.lower().startswith(base.lower()):
        rest = rest[len(base):].strip(" -")
    if not rest and tags:
        rest, tags = tags[0][1:-1], tags[1:]
    return " ".join([rest] + tags).strip() or hack_name(inner, base, fallback)


def base_title(parts, type_folder, patch_name):
    """The base game a patch is for.

    For a hack, subset or fix the base-game folder is the reliable source - it is the whole
    title, so a name that itself contains ' - ' (Fire Emblem - The Sacred Stones) survives.
    Translations file by language instead, and a few patches sit directly under the type with
    no folder, so those fall back to the patch filename's leading part.
    """
    if type_folder != "Translation" and len(parts) >= 4:
        return parts[-2]
    name = patch_name.rsplit(".", 1)[0]
    return name.split(" - ", 1)[0].strip()


def title_candidates(parts, type_folder, patch_name):
    """Every name the base game might go by, best first.

    The folder title (base_title) is usually right, but some patches sit loose under the type
    folder, and some folders abbreviate ("SpongeBob SquarePants - BFBB"). The patch file inside
    the archive often carries the full name, behind a subfolder ("USA/") and with tags after it
    ("Super Mario Sunshine (USA) [Subset - Hoverless]"), so its cleaned forms are tried too.
    """
    out = [base_title(parts, type_folder, patch_name)]
    inner = patch_name.replace("\\", "/").rsplit("/", 1)[-1].rsplit(".", 1)[0]
    cut = inner.split(" [", 1)[0].split(" (", 1)[0].strip()
    for name in (inner.split(" [", 1)[0].strip(), cut, cut.split(" - ", 1)[0].strip()):
        if name and name not in out:
            out.append(name)
    return out


# Short names RAPatches folders use for a game, folded -> the catalogue's name (also folded on use).
ALIASES = {
    "spongebob squarepants bfbb": "SpongeBob SquarePants - Battle for Bikini Bottom",
    "spongebob squarepants the movie": "The SpongeBob SquarePants Movie",
}

# Nicknames tried last, only for an archive nothing else placed, so no existing match can move.
LAST_RESORT_ALIASES = {
    "fire emblem mystery of emblem": "Fire Emblem - Monshou no Nazo",
    "pokemon red blue": "Pokemon Red Version",
    "valis": "Mugen Senshi Valis",
    "ushio tora": "Ushio to Tora - Shinen no Taiyou",
    "hino tori": "Hi no Tori - Houou Hen - Gaou no Bouken",
    "wily and light no rockboard": "Wily & Right no RockBoard - That's Paradise",
    "pyokotan no dai meiro": "Pyokotan no Daimeiro",
    "earthbound": "Mother",
    "tomb raider anniversary": "Lara Croft Tomb Raider - Anniversary",
    "ys iv": "Ys IV - The Dawn of Ys",
    "far east of eden": "Far East of Eden - Tengai Makyou Ziria",
    "madou monogatari i": "Madou Monogatari I - Honoo no Sotsuenji",
    "loz ocarina of time": "The Legend of Zelda - Ocarina of Time",
    "loz majora s mask": "The Legend of Zelda - Majora's Mask",
    "sonic 3 knuckles": "Sonic & Knuckles + Sonic The Hedgehog 3",
    "bare knuckle 3": "Bare Knuckle III",
    "final fantasy dawn of souls": "Final Fantasy I & II - Dawn of Souls",
    "romancing saga 3": "Romancing Sa-Ga 3",
    "fire emblem mystery of the emblem": "Fire Emblem - Monshou no Nazo",
    "fire emblem genealogy of the holy war": "Fire Emblem - Seisen no Keifu",
    "smw": "Super Mario World",
    "ffvi": "Final Fantasy VI",
    "tmnt tournament fighters": "Teenage Mutant Ninja Turtles - Tournament Fighters",
    "ranma nibunnoichi": "Ranma 1/2 - Akanekodan Teki Hihou",
    "pokemon trading card game 2": "Pokemon Card GB 2 - GR Dan Sanjou",
    "tenchi wo kurau ii": "Tenchi o Kurau II - Shokatsu Koumei Den",
    "kyatto ninden teyandee": "Cat Ninden Teyandee",
    "toradora portable": "Tora Dora Portable",
    "hoshi wo miru hito": "Hoshi o Miru Hito",
    "pokemon black 2": "Pokemon Black Version 2",
    "pokemon white 2": "Pokemon White Version 2",
}

# Archives whose names say nothing a title can use: part of the path -> the catalogue name.
LAST_RESORT_PATHS = {
    "31817-IdolmasterSP-PerfectSun": "Idolmaster SP - Perfect Sun",
    "31818-IdolmasterSP-MissingMoon": "Idolmaster SP - Missing Moon",
    "31819-IdolmasterSP-WanderingStar": "Idolmaster SP - Wandering Star",
    "PokemonHeartGold-MoemonHG": "Pokemon HeartGold Version",
    "PokemonSoulSilver-MoemonSS": "Pokemon SoulSilver Version",
    "19337-PhantasyStarGeneration-1": "Sega Ages 2500 Series Vol. 1 - Phantasy Star Generation-1",
    "19347-PhantasyStarGeneration2": "Sega Ages 2500 Series Vol. 17 - Phantasy Star Generation-2",
    "20248-OgreBattle": "Densetsu no Ogre Battle",
}

# Publisher names the catalogues put in front of a title and patch folders leave off.
PREFIXES = ("nickelodeon ", "nick ", "disneys ", "disney ", "marvel ", "tom clancys ")


def _unprefixed(name):
    for p in PREFIXES:
        if name.startswith(p):
            return name[len(p):]
    return name


def base_crcs(resolver, title):
    """The CRCs for a base title, tolerating the informal names patches use.

    Tries an exact fold first; failing that, treats the title as the start of a catalogue name,
    so "Pokemon Emerald" reaches "Pokemon Emerald Version". Being a shade over-inclusive is safe:
    a BPS patch carries its source checksum and the app refuses to apply it to the wrong ROM, so
    a hack listed under a near neighbour simply never takes there.
    """
    key = nointro.fold(title)
    if not key:
        return set()
    key = nointro.fold(ALIASES.get(key, title))
    exact = resolver.by_title.get(key)
    if exact:
        return exact
    out = set()
    for name, crcs in resolver.by_title.items():
        if name.startswith(key + " "):
            out |= crcs
    if out:
        return out
    # The catalogue's name may carry a publisher in front ("Nickelodeon SpongeBob ...").
    for name, crcs in resolver.by_title.items():
        bare = _unprefixed(name)
        if bare != name and (bare == key or bare.startswith(key + " ")):
            out |= crcs
    return out


class RaGames:
    """RetroAchievements game ID -> the base game's title, for patches no name places.

    A patch archive is named after an RA game: "6049-SMS-QoLEnhancement" is Super Mario Sunshine
    itself (Improvement), "28560-SMS-Subset-Hoverless" a subset whose parent is that game. Asked
    of RA's web API with RA_API_KEY (an Actions secret) and kept in a cache file next to the
    formats cache, so each ID is asked once, ever. Without the key, nothing is looked up.
    """

    API = "https://retroachievements.org/API/API_GetGameExtended.php"
    TAGS = re.compile(r"\s*\[(?:Subset|Bonus)[^\]]*\]|~[^~]*~\s*")

    def __init__(self, cache_path):
        self.key = os.environ.get("RA_API_KEY", "").strip()
        self.path = cache_path
        self.cache = {}
        if cache_path and os.path.isfile(cache_path):
            with open(cache_path, encoding="utf-8") as f:
                self.cache = json.load(f)
        self.asked = 0

    def _game(self, gid):
        if gid in self.cache:
            return self.cache[gid]
        if not self.key:
            return None
        try:
            self.asked += 1
            data = json.loads(_get(f"{self.API}?i={gid}&y={urllib.parse.quote(self.key)}"))
            info = {"title": data.get("Title") or "", "parent": data.get("ParentGameID")}
        except Exception as e:  # noqa: BLE001 - one bad lookup mustn't stop the build
            print(f"  RA lookup failed for game {gid}: {e}")
            return None
        self.cache[gid] = info
        time.sleep(0.25)  # gentle on RA's API
        return info

    def base_title(self, path):
        """The base game's title for a patch archive named "<RA id>-...", or None."""
        m = re.match(r"(\d+)-", path.rsplit("/", 1)[-1])
        if not m:
            return None
        game = self._game(m.group(1))
        if game and game.get("parent"):
            game = self._game(str(game["parent"])) or game
        title = game and self.TAGS.sub("", game.get("title", "")).strip()
        return title or None

    def save(self):
        if self.path:
            os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.cache, f, separators=(",", ":"), sort_keys=True)


class RaHashes:
    """RetroAchievements game ID -> the game files it gives achievements for.

    RAPatches keeps old versions and unfixed patches beside the one RetroAchievements supports
    (Pokemon Recordkeepers: v1.1, v1.2.1.1 and v1.2.1.1 (Fix) (Prims), of which only the last
    gets achievements), and a patch made from the others makes a game with none. RA lists the
    supported files by name, the patch's own name with the game's extension ("Pokemon Emerald -
    Pokemon Recordkeepers (v1.2.1.1) (Turtleye) (Fix) (Prims).gba"), and the patch archive each
    comes from. Asked with RA_API_KEY and kept in a cache file; an answer older than [FRESH] is
    asked again, at most [STALE_PER_RUN] a run, since RA adds and retires files now and then.
    """

    API = "https://retroachievements.org/API/API_GetGameHashes.php"
    FRESH = 7 * 24 * 3600
    STALE_PER_RUN = 300

    def __init__(self, cache_path):
        self.key = os.environ.get("RA_API_KEY", "").strip()
        self.path = cache_path
        self.cache = {}
        if cache_path and os.path.isfile(cache_path):
            with open(cache_path, encoding="utf-8") as f:
                self.cache = json.load(f)
        self.asked = 0
        self.refreshed = 0
        # RA said "too many requests" and kept saying it: no more asking this run. The games not
        # asked keep all their patches and are asked next run (the first run, 4,342 games, was
        # cut off for its last 424, Pokemon Recordkeepers among them).
        self.blocked = False

    def get(self, gid):
        """{"names": [...], "urls": [...], "at": time} for game [gid], or None when unknown."""
        entry = self.cache.get(gid)
        now = time.time()
        if entry and (now - entry.get("at", 0) < self.FRESH or not self.key or self.refreshed >= self.STALE_PER_RUN):
            return entry
        if not self.key or self.blocked:
            return entry
        try:
            data = json.loads(self._ask(gid))
            results = data.get("Results") or []
            fresh = {
                "names": [r.get("Name") or "" for r in results],
                "urls": [r.get("PatchUrl") for r in results if r.get("PatchUrl")],
                "at": int(now),
            }
        except Exception as e:  # noqa: BLE001 - one bad lookup mustn't stop the build
            print(f"  RA hash lookup failed for game {gid}: {e}")
            return entry
        if entry:
            self.refreshed += 1
        self.asked += 1
        self.cache[gid] = fresh
        time.sleep(0.25)  # gentle on RA's API
        return fresh

    def _ask(self, gid):
        """RA's answer for [gid]; on 429 waits as long as RA asks (a minute if it doesn't say), three times."""
        url = f"{self.API}?i={gid}&y={urllib.parse.quote(self.key)}"
        for attempt in range(4):
            try:
                return _get(url)
            except urllib.error.HTTPError as e:
                if e.code != 429:
                    raise
                if attempt == 3:
                    self.blocked = True
                    print("  RA keeps refusing (429): the rest are asked next run")
                    raise
                wait = e.headers.get("Retry-After", "") if e.headers else ""
                wait = int(wait) if wait.isdigit() else 60
                print(f"  RA asked us to slow down (429): waiting {wait}s")
                time.sleep(min(wait, 300))

    def save(self):
        if self.path:
            os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.cache, f, separators=(",", ":"), sort_keys=True)


_EXT = re.compile(r"\.[a-z0-9]{1,7}$")


def _stem(name):
    """A file name to compare by: no folder, no extension, any case, single spaces."""
    base = name.replace("\\", "/").rsplit("/", 1)[-1].strip().lower()
    return " ".join(_EXT.sub("", base).split())


def _ra_id(path):
    m = re.match(r"(\d+)-", path.rsplit("/", 1)[-1])
    return m.group(1) if m else None


def keep_supported(index, lookup):
    """Drops the hacks RetroAchievements gives no achievements for.

    A hack stays when its patch's name is one of its RA game's supported files, or when its
    archive holds just the one patch and RA names that archive as a supported file's patch.
    A game none of whose hacks match either way keeps them all (a naming quirk mustn't hide a
    working hack), as does a game RA lists no files for or that couldn't be asked.
    """
    by_game = {}
    for table in index.values():
        for hacks in table.values():
            for h in hacks:
                gid = _ra_id(h["path"])
                if gid:
                    by_game.setdefault(gid, {})[id(h)] = h
    patches_in = {}
    for hacks in by_game.values():
        for h in hacks.values():
            patches_in.setdefault(h["path"], set()).add(h["_file"])
    drop = set()
    kept_all = 0
    for gid, hacks in sorted(by_game.items()):
        info = lookup(gid)
        if not info or not info.get("names"):
            continue
        stems = {_stem(n) for n in info["names"] if n}
        urls = [urllib.parse.unquote(u) for u in info.get("urls", [])]

        def supported(h):
            if _stem(h["_file"]) in stems:
                return True
            return len(patches_in[h["path"]]) == 1 and any(u.endswith("/" + h["path"]) for u in urls)

        good = [h for h in hacks.values() if supported(h)]
        if not good:
            kept_all += 1
            print(f"  RA game {gid}: no patch matches its supported files, keeping all {len(hacks)}")
            continue
        for h in hacks.values():
            if not supported(h):
                drop.add(id(h))
                print(f"  dropped (no achievements): {h['path']} :: {h['_file']}")
    for table in index.values():
        for crc in list(table):
            table[crc] = [h for h in table[crc] if id(h) not in drop]
            if not table[crc]:
                del table[crc]
    print(f"RA supported files: dropped {len(drop)} hack(s), {kept_all} game(s) kept whole for lack of a match")


def build(out_dir, only=None, workers=16, cache_path=None):
    """Writes the index to [out_dir].

    [cache_path] is the formats cache: blob sha -> (patch name, format) for every archive read
    before. Only new or changed archives are read, so a run after a small RAPatches change
    makes a handful of range requests instead of five thousand, which is what lets the Action
    run every 15 minutes. The cache is rewritten pruned to the archives that still exist.
    """
    resolvers = {}
    cache = {}
    if cache_path and os.path.isfile(cache_path):
        with open(cache_path, encoding="utf-8") as f:
            loaded = json.load(f)
        # Version 3 reads names from the zip directory; older caches came from a byte scan, so are re-read.
        if loaded.get("_v") == 3:
            cache = {k: tuple(v) for k, v in loaded.items() if k != "_v"}

    # The archives worth reading: those on a console we have a pack and a dat for.
    jobs = []
    shas = {}
    every_sha = set()  # the whole tree's, so a --system run doesn't prune other consoles' cache
    for system, type_folder, path, sha in tree():
        every_sha.add(sha)
        if only and system != only:
            continue
        short = SYSTEMS.get(system)
        if not short or short not in LIBRETRO:
            continue
        if short not in resolvers:
            resolvers[short] = nointro.resolver_for(LIBRETRO[short])
            if not resolvers[short]:
                # Going on would publish the index without this console (and prune its cache),
                # so fail the run instead and leave the last good index in place.
                raise SystemExit(f"No-Intro dat for {short} ({LIBRETRO[short]}) unavailable.")
        jobs.append((short, type_folder, path))
        shas[path] = sha

    # The format needs a peek inside each archive; those reads are all network, so run them
    # in parallel - a few thousand tiny range requests one at a time would take an age.
    formats = {path: cache[shas[path]] for _, _, path in jobs if shas[path] in cache}
    # A 7z cached by its own name with a bps guess has not been listed yet.
    unlisted = lambda p: p.lower().endswith('.7z') and formats.get(p, ('', ''))[1] == 'bps' and formats[p][0].lower().endswith('.7z')
    to_read = [j for j in jobs if j[2] not in formats or unlisted(j[2])]
    print(f"{len(jobs)} archives, {len(formats)} known from the cache, reading {len(to_read)}...")
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for path, (patch_name, fmt) in zip(
            [j[2] for j in to_read], pool.map(lambda j: inner_patch(j[2]), to_read)
        ):
            # A 7z that can't be read stays listed as before, and is tried again next run.
            formats[path] = (patch_name, fmt) if patch_name is not None or not path.lower().endswith(".7z") else (os.path.basename(path), "bps")
            # A failed read (None) is left out of the cache, so the next run tries it again.
            if patch_name is not None:
                cache[shas[path]] = (patch_name, fmt)

    if cache_path:
        live = every_sha
        os.makedirs(os.path.dirname(cache_path) or ".", exist_ok=True)
        with open(cache_path, "w", encoding="utf-8") as f:
            out = {k: list(v) for k, v in sorted(cache.items()) if k in live}
            out["_v"] = 3
            json.dump(out, f, separators=(",", ":"))

    ra_games = RaGames(os.path.join(os.path.dirname(cache_path), "ra-games.json") if cache_path else None)
    # Archive blob sha -> {patch: source CRC}, kept beside the formats cache: each is downloaded once.
    sources_path = os.path.join(os.path.dirname(cache_path), "bps-sources.json") if cache_path else None
    sources = {}
    if sources_path and os.path.isfile(sources_path):
        with open(sources_path, encoding="utf-8") as f:
            sources = json.load(f)
    # Every archive holding a BPS or UPS is read once for the exact ROM each patch needs. One that
    # can't be read is matched by name as before, and tried again next run.
    unread = {}
    for _, _, path in jobs:
        listed = (formats.get(path, (None, None))[0] or "").lower().split("\n")
        if shas[path] not in sources and any(n.endswith(SOURCE_EXTS) for n in listed):
            unread[shas[path]] = path

    def read_sources(item):
        try:
            return item[0], bps_sources(item[1])
        except Exception as e:  # noqa: BLE001 - one bad archive mustn't stop the build
            print(f"  couldn't read patches in {item[1]}: {e}")
            return item[0], None

    print(f"reading the source ROM of the patches in {len(unread)} archives...")
    # Fewer at once than the listings: these are whole archives, some of them 100 MB.
    with ThreadPoolExecutor(max_workers=min(workers, 8)) as pool:
        for sha, found in pool.map(read_sources, unread.items()):
            if found is not None:
                sources[sha] = found

    index = {}  # shortname -> {crc -> [hack]}
    for short, type_folder, path in jobs:
        patch_names, fmt = formats.get(path, (None, None))
        if not patch_names:
            continue
        names = patch_names.split("\n")
        patch_name = max(names)
        display_name, is_7z = patch_name, path.lower().endswith('.7z')
        if is_7z:
            # Matched by the archive's own name: its inner name only corrects the label.
            patch_name, fmt = os.path.basename(path), 'bps' if fmt == '?' else fmt
        crcs, title = set(), None
        for candidate in title_candidates(path.split("/"), type_folder, patch_name):
            crcs = base_crcs(resolvers[short], candidate)
            if crcs:
                title = candidate
                break
        if not crcs:
            # Last resort: the RA game the archive is named after (its parent, for a subset).
            ra_title = ra_games.base_title(path)
            if ra_title:
                crcs = base_crcs(resolvers[short], ra_title)
                if crcs:
                    title = ra_title
        if not crcs:
            names_tried = [patch_name, display_name] if is_7z else [patch_name]
            tried = [c for n in names_tried for c in title_candidates(path.split("/"), type_folder, n)]
            # The patch's own name inside a 7z, then the nicknames.
            for candidate in tried if is_7z else []:
                crcs = base_crcs(resolvers[short], candidate)
                if crcs:
                    title = candidate
                    break
            for part, name in LAST_RESORT_PATHS.items():
                if not crcs and part in path:
                    crcs = base_crcs(resolvers[short], name)
                    title = name if crcs else title
            for candidate in tried if not crcs else []:
                alias = LAST_RESORT_ALIASES.get(nointro.fold(candidate))
                crcs = base_crcs(resolvers[short], alias) if alias else set()
                if crcs:
                    title = alias
                    break
        title = title or base_title(path.split("/"), type_folder, patch_name)
        # Unplaced by name, or MSX disks (each disk's patch belongs on that disk): ask the patches.
        sha = shas[path]
        if (not crcs or short == "msx") and all(n.lower().endswith(".bps") for n in names):
            exact = sources.get(sha)
            if exact:
                slug = os.path.splitext(os.path.basename(path))[0]
                table = index.setdefault(short, {})
                for inner, crc in exact.items():
                    hack = {
                        "name": hack_name(inner, title, slug) if len(exact) == 1 else variant_name(inner, title, slug),
                        "type": type_folder,
                        "path": path,
                        "format": "bps",
                        "_file": inner,
                    }
                    if len(exact) > 1:
                        hack["inner"] = inner
                    table.setdefault(crc, []).append(hack)
                continue
        if not crcs:
            print(f"  unresolved base: {short} {title!r}  ({path})")
            continue
        slug = os.path.splitext(os.path.basename(path))[0]
        table = index.setdefault(short, {})
        # The patch's own word on its ROM beats the name, which can't tell one revision from another.
        needs = sources.get(sha) or {}
        if len(names) == 1:
            hack = {
                "name": hack_name(display_name if is_7z else patch_name, title, slug),
                "type": type_folder,
                "path": path,
                "format": fmt,
                "_file": display_name,
            }
            for crc in rom_crcs(resolvers[short], short, needs.get(display_name), crcs):
                table.setdefault(crc, []).append(hack)
            continue
        # Several patches in one archive: each its own entry, for its own region's dumps.
        for inner in names:
            hack = {
                "name": variant_name(inner, title, slug),
                "type": type_folder,
                "path": path,
                "format": inner.rsplit(".", 1)[1].lower(),
                "inner": inner,
                "_file": inner,
            }
            for crc in rom_crcs(resolvers[short], short, needs.get(inner), for_region(resolvers[short], crcs, inner)):
                table.setdefault(crc, []).append(hack)

    ra_games.save()
    ra_hashes = RaHashes(os.path.join(os.path.dirname(cache_path), "ra-hashes.json") if cache_path else None)
    keep_supported(index, ra_hashes.get)
    ra_hashes.save()
    print(f"RA hash lookups: {ra_hashes.asked} asked ({ra_hashes.refreshed} refreshed), {len(ra_hashes.cache)} known")
    for table in index.values():
        for hacks in table.values():
            for h in hacks:
                h.pop("_file", None)
    if sources_path:
        with open(sources_path, "w", encoding="utf-8") as f:
            json.dump({k: v for k, v in sorted(sources.items()) if k in every_sha}, f, separators=(",", ":"))
    print(f"RA game lookups: {ra_games.asked} asked, {len(ra_games.cache)} known")
    if not index:
        raise SystemExit("No hacks resolved at all: refusing to publish an empty index.")
    os.makedirs(out_dir, exist_ok=True)
    for short, table in index.items():
        with open(os.path.join(out_dir, f"{short}.json"), "w", encoding="utf-8") as f:
            json.dump(table, f, indent=2)
            f.write("\n")
        hacks = sum(len(v) for v in table.values())
        print(f"wrote {out_dir}/{short}.json: {len(table)} base ROMs, {hacks} hacks")
        # Disc consoles: the disc ID each base dump starts with, so the app can find a likely
        # match by reading a few bytes of a disc (even a compressed .rvz) instead of all of it.
        # `<short>.ids.json` is { disc_id: [crc, ...] }; the exact CRC is checked when patching.
        ids = {}
        resolver = resolvers.get(short)
        # Every game a hack is for, by the catalogue's name, so the app can list the hacks for games
        # you don't have and say which version each needs. `<short>.games.json` is { crc: name }.
        if resolver:
            games = {c: resolver.name_of_crc[c] for c in sorted(table) if c in resolver.name_of_crc}
            with open(os.path.join(out_dir, f"{short}.games.json"), "w", encoding="utf-8") as f:
                json.dump(games, f, indent=0)
                f.write("\n")
        for crc in table:
            disc = resolver.disc_id.get(crc) if resolver else None
            if disc:
                ids.setdefault(disc, []).append(crc)
        # Disc and large-ROM consoles: the catalogue name of each base dump, so the app can find a
        # likely match from a file's name (libraries are named like the catalogue) without reading
        # a whole CHD or ISO. `<short>.names.json` is { lowercase name: [crc, ...] }.
        if short in NAMED and resolver:
            names = {}
            for crc in table:
                name = resolver.name_of_crc.get(crc)
                if name:
                    names.setdefault(name.lower(), []).append(crc)
            with open(os.path.join(out_dir, f"{short}.names.json"), "w", encoding="utf-8") as f:
                json.dump({k: sorted(v) for k, v in sorted(names.items())}, f, indent=1)
                f.write("\n")
            print(f"wrote {out_dir}/{short}.names.json: {len(names)} names")
        if ids:
            with open(os.path.join(out_dir, f"{short}.ids.json"), "w", encoding="utf-8") as f:
                json.dump({k: sorted(v) for k, v in sorted(ids.items())}, f, indent=2)
                f.write("\n")
            print(f"wrote {out_dir}/{short}.ids.json: {len(ids)} disc IDs")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--system", help="only this RAPatches system folder, e.g. GBA")
    ap.add_argument("--out", default=os.path.join("build", "ra-patches"), help="output folder")
    ap.add_argument("--formats-cache", help="json cache of archives already read (read and rewritten)")
    args = ap.parse_args()
    build(args.out, args.system, cache_path=args.formats_cache)


if __name__ == "__main__":
    main()
