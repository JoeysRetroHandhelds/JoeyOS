#!/usr/bin/env python3
"""Mark which Android ports have RetroAchievements, for the app's Ports screen.

Since December 2026 RetroAchievements lets recomps, decomps and native ports use the original
game's set in casual mode, with no approval step and no public list of which ones do. So each
port is checked itself:

1. Its Android download (the APK players install): the game's native code and Java code are
   read straight from the server in parts (not the whole APK: art and data are skipped) and searched for RetroAchievements' library (rcheevos) and its server address. What's in the APK
   is what players get, so this decides whenever there's an APK.
2. Without an APK: its repository's file list, for rcheevos or RetroAchievements code. A port can
   carry another project's code that has it (an emulator in a third-party folder), so this only
   decides when there's no APK to look at.
3. tools/ports-ra.txt corrects either by hand.

A port is only checked again when its APK (or, without one, its version) changes, so after the
first run a day's check is a handful of downloads. The first run is spread over several days by a
time budget. Results are kept in ports/ra-cache.json beside the list.

Usage: ports_ra.py <android.json> [cache.json]  (rewrites android.json with "ra" and "raWhy").
"""
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile
import zlib

UA = {"User-Agent": "JoeyOS ports list builder (daily)"}
BUDGET_S = int(os.environ.get("PORTS_RA_BUDGET_S", 150 * 60))  # stop starting new checks after this
# rc_client_ only as a whole name: "src_client_" and the like aren't it (found in a port's Java code).
MARKERS = re.compile(rb"rcheevos|retroachievements\.org|(?<![a-z0-9_])rc_client_[a-z]")
# File names that mean RetroAchievements code is in the repository.
SOURCE = re.compile(r"(^|/)rcheevos|retroachievement|(^|/)rc_client|(^|/)cheevos(/|\.|_)|_retroachievements\.", re.I)
HERE = os.path.dirname(os.path.abspath(__file__))


def github(path):
    headers = dict(UA, Accept="application/vnd.github+json")
    token = os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request("https://api.github.com" + path, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def source_check(repo):
    """(found, why) from a GitHub repository's file list, or (None, reason) when it can't be read."""
    try:
        tree = github(f"/repos/{repo}/git/trees/HEAD?recursive=1")
    except Exception as e:
        return None, f"file list unreadable ({e.__class__.__name__})"
    for item in tree.get("tree", []):
        if SOURCE.search(item.get("path", "")):
            return True, "source: " + item["path"]
    return False, "source: no RetroAchievements code" + (" (list cut short)" if tree.get("truncated") else "")


def scan_stream(stream):
    """Whether any marker appears in a file-like stream (markers can straddle chunk edges)."""
    tail = b""
    while True:
        chunk = stream.read(1 << 20)
        if not chunk:
            return False
        block = tail + chunk
        if MARKERS.search(block.lower()):
            return True
        tail = block[-32:]


class RemoteFile(io.RawIOBase):
    """An APK on a server, read in pieces with HTTP range requests, so only the parts looked at are
    downloaded (an APK's file list sits at its end; its code files are a fraction of it)."""
    BLOCK = 1 << 20

    def __init__(self, url):
        self.url, self.pos, self.cache, self.fetched = url, 0, {}, 0
        head = self._get(0, 0)   # also checks the server serves ranges
        if head.status != 206:
            raise OSError("server doesn't serve parts of files")
        self.size = int(head.headers["Content-Range"].rsplit("/", 1)[1])
        head.close()

    def _get(self, start, end):
        req = urllib.request.Request(self.url, headers=dict(UA, Range=f"bytes={start}-{end}"))
        return urllib.request.urlopen(req, timeout=120)

    def _block(self, n):
        if n not in self.cache:
            if len(self.cache) > 64:
                self.cache.clear()
            start = n * self.BLOCK
            with self._get(start, min(start + self.BLOCK, self.size) - 1) as r:
                self.cache[n] = r.read()
            self.fetched += len(self.cache[n])
        return self.cache[n]

    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos

    def seek(self, offset, whence=0):
        self.pos = {0: offset, 1: self.pos + offset, 2: self.size + offset}[whence]
        return self.pos

    def readinto(self, buf):
        if self.pos >= self.size:
            return 0
        n, off = divmod(self.pos, self.BLOCK)
        data = self._block(n)[off:off + len(buf)]
        buf[:len(data)] = data
        self.pos += len(data)
        return len(data)


def apk_check(url):
    """(found, why) from the APK at url, or (None, reason) when it can't be read. Only its code
    files are downloaded, one at a time, stopping at the first that has RetroAchievements."""
    try:
        remote = RemoteFile(url)
        z = zipfile.ZipFile(io.BufferedReader(remote, buffer_size=RemoteFile.BLOCK))
    except Exception as e:
        return None, f"APK unreadable ({e.__class__.__name__}: {e})"
    try:
        # Native code first (where recomps keep it), then Java code. Assets and art are skipped.
        names = [n for n in z.namelist() if n.endswith(".so") and n.startswith("lib/")]
        names.sort(key=lambda n: (0 if "arm64" in n else 1, n))
        names += [n for n in z.namelist() if re.fullmatch(r"classes\d*\.dex", n)]
        mb = lambda: f"{remote.fetched // 1_000_000} of {remote.size // 1_000_000} MB read"
        for name in names:
            # Other ABIs' copies of a library already read add nothing: x86 builds hold the same code.
            if not name.startswith("lib/arm64") and any(x.startswith("lib/arm64") for x in names) and name.startswith("lib/"):
                continue
            with z.open(name) as entry:
                if scan_stream(entry):
                    return True, f"APK: {name} ({mb()})"
        return False, f"APK: no RetroAchievements code in its code files ({mb()})"
    except (zipfile.BadZipFile, zlib.error, OSError) as e:
        return None, f"APK unreadable ({e.__class__.__name__})"


def overrides():
    """repo (lower case) -> (True/False, note) from tools/ports-ra.txt."""
    out = {}
    path = os.path.join(HERE, "ports-ra.txt")
    if not os.path.isfile(path):
        return out
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            repo, _, answer = line.partition(" ")
            if answer.strip().lower() in ("yes", "no"):
                out[repo.lower()] = (answer.strip().lower() == "yes", "set by hand")
    return out


def main():
    list_path = sys.argv[1]
    cache_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(list_path), "ra-cache.json")
    with open(list_path, encoding="utf-8") as f:
        data = json.load(f)
    cache = {}
    if os.path.isfile(cache_path):
        with open(cache_path, encoding="utf-8") as f:
            cache = json.load(f)
    hand = overrides()
    started, checked, left = time.time(), 0, 0
    for port in data["ports"]:
        key = port.get("apkUrl") or f"v:{port.get('version')}"
        repo = (port.get("repository") or "").strip()
        ident = (repo or port["slug"]).lower()
        entry = cache.get(ident)
        if not entry or entry.get("key") != key:
            if time.time() - started > BUDGET_S:
                left += 1
                entry = entry or {"key": None, "ra": None, "why": "not checked yet"}
            else:
                found, why = (None, "no APK and no GitHub repository")
                if port.get("apkUrl"):
                    found, why = apk_check(port["apkUrl"])
                if repo and (port.get("provider") or "github") == "github" and not found:
                    in_source, source_why = source_check(repo)
                    if found is None:
                        found, why = in_source, source_why
                    elif in_source:
                        # In the code but not in the release yet: shown once a release has it.
                        why += f"; {source_why} (not in this release yet)"
                checked += 1
                # A failed read keeps the last answer, and is tried again next time.
                if found is None and entry and entry.get("ra") is not None:
                    entry = dict(entry, why=entry["why"] + f"; last try: {why}")
                    entry["key"] = None
                else:
                    entry = {"key": key if found is not None else None, "ra": found, "why": why,
                             "checked": time.strftime("%Y-%m-%d")}
                print(f"  {ident}: {found} ({why})", flush=True)
            cache[ident] = entry
        ra, why = entry.get("ra"), entry.get("why", "")
        if ident in hand:
            ra, why = hand[ident]
        port["ra"] = bool(ra)
        if ra:
            port["raWhy"] = why
        else:
            port.pop("raWhy", None)
    with open(list_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(cache.items())), f, indent=1)
    marked = sum(1 for p in data["ports"] if p.get("ra"))
    print(f"RetroAchievements: {marked} of {len(data['ports'])} ports; {checked} checked this run, {left} left for the next")


if __name__ == "__main__":
    main()
