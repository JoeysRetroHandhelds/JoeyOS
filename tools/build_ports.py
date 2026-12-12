#!/usr/bin/env python3
"""Build the Android ports list the app reads from this repo's `data` branch.

Three community catalogs, merged by the project's repository, so players' apps only ever talk
to us and only this daily build talks to the catalogs:

- Quiver Launcher (quiverlauncher.com): the base list, with its descriptions and reports.
- Recompa (recompa.app): more ports, the app's package name, and a newer release when Quiver's
  is behind.
- Decomp Buddy (decompbuddy.com): the ports with a ready-made Android release that neither
  of the others lists.

Only facts are taken from Recompa and Decomp Buddy (name, game, console, repository, release
file, checksum, package, picture link), never their writing. Each entry keeps the project's
own repository and its newest APK: the files themselves stay with the projects. Quiver failing
stops the run, leaving the last good list published; Recompa or Decomp Buddy failing only
leaves their ports out this time.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

API = "https://api.quiverlauncher.com/api/v1"
UA = {"User-Agent": "JoeyOS ports list builder (daily)"}
RECOMPA = "https://recompa.app/index.json"
DECOMP_BUDDY = "https://tanookistudios.com/decomp-buddy/catalog.json"
DECOMP_BUDDY_PLANS = "https://tanookistudios.com/decomp-buddy/plans.json"

# Their console names -> Quiver's codes, which the app knows.
RECOMPA_CONSOLES = {
    "gamecube": "gcn", "ds": "nds", "genesis": "gen", "xbox360": "x360", "xbox": "og xbox", "amiga": "ami",
    "dos": "pc", "mastersystem": "sms", "psvita": "vita", "j2me": "mobile", "ios": "mobile",
}
DECOMP_BUDDY_CONSOLES = {
    "Nintendo 64": "n64", "GameCube": "gcn", "Wii": "wii", "Wii U": "wiiu", "Nintendo Switch": "switch",
    "Nintendo Switch 2": "switch2", "Nintendo DS": "nds", "Nintendo 3DS": "3ds", "Game Boy": "gb",
    "Game Boy Color": "gbc", "Game Boy Advance": "gba", "SNES": "snes", "NES": "nes", "Mega Drive": "gen",
    "32X": "32x", "Master System": "sms", "Saturn": "saturn", "Dreamcast": "dreamcast", "PlayStation": "ps1",
    "PlayStation 2": "ps2", "PlayStation 3": "ps3", "PlayStation 4": "ps4", "PlayStation Portable": "psp",
    "Xbox": "og xbox", "Xbox 360": "x360", "Arcade": "arcade", "Amiga": "ami", "PC (Windows)": "pc",
    "IBM PC (MS-DOS)": "pc", "Java Phone": "mobile", "Android": "mobile",
}
PAUSE = 0.5  # seconds between requests, to stay gentle on Quiver


def get(path):
    time.sleep(PAUSE)
    req = urllib.request.Request(API + path, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.load(response)


def pages(path):
    cursor = None
    while True:
        joiner = "&" if "?" in path else "?"
        page = get(path + (f"{joiner}cursor={urllib.parse.quote(cursor)}" if cursor else ""))
        yield from page["items"]
        cursor = page.get("nextCursor") or page.get("cursor")
        if not cursor:
            return


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=300) as response:
        return json.load(response)


def iso_ms(text):
    """ "2026-11-19T04:32:54Z" -> milliseconds, like Quiver's dates; 0 when missing."""
    if not text:
        return 0
    try:
        return int(time.mktime(time.strptime(text[:19], "%Y-%m-%dT%H:%M:%S")) - time.timezone) * 1000
    except ValueError:
        return 0


def new_port(repo, name, game, console, kind, artwork, version, released, apk_name, apk_url, sha, package, source):
    """An entry for a port Quiver doesn't list, in the same shape as Quiver's."""
    what = {"recomp": "recompilation", "decomp": "decompilation"}.get(kind, "port")
    return {
        "slug": "gh-" + repo.lower().replace("/", "-"),
        "name": name,
        "type": kind if kind in ("recomp", "decomp", "port") else "port",
        "consoles": [console] if console else [],
        "games": [game] if game else [],
        # A plain line of facts: their own descriptions stay theirs.
        "description": f"An Android {what} of {game}." if game else "",
        "artwork": artwork,
        "version": version,
        "released": released,
        "repository": repo,
        "provider": "github",
        "releasesUrl": f"https://github.com/{repo}/releases/latest",
        "apkName": apk_name,
        "apkUrl": apk_url,
        "sha256": sha,
        "package": package,
        "verified": False,
        "recommended": 0,
        "issues": 0,
        "broken": 0,
        "sources": [source],
    }


def recompa_ports():
    """Recompa's ports with a released APK, one per repository (a fork is its own port)."""
    out = {}
    for entry in fetch(RECOMPA).get("ports") or []:
        if entry.get("type") == "emulator":  # emulators aren't ports (the app has its own list)
            continue
        forks = [f for f in entry.get("forks") or []
                 if (((f.get("release") or {}).get("asset") or {}).get("url") or "").lower().endswith(".apk")]
        for fork in forks:
            release, asset = fork["release"], fork["release"]["asset"]
            platform = entry.get("original_platform") or ""
            name = entry.get("name") or entry.get("game") or fork["repo"]
            if len(forks) > 1:
                name += f" ({fork['repo'].split('/')[0]})"
            art = entry.get("art") or {}
            out[fork["repo"].lower()] = new_port(
                fork["repo"], name, entry.get("game"), RECOMPA_CONSOLES.get(platform, platform if platform != "other" else None),
                entry.get("type"), art.get("igdb_cover") or art.get("cover"), release.get("tag"),
                iso_ms(release.get("published_at")), asset.get("name"), asset["url"], asset.get("sha256"),
                fork.get("package"), "recompa.app")
    return out


def decomp_buddy_ports():
    """Decomp Buddy's ready-made Android releases (an APK on the project's GitHub releases)."""
    games = {f"{g.get('host', 'github')}:{(g.get('repo') or '').lower()}": g
             for g in fetch(DECOMP_BUDDY).get("games") or []}
    out = {}
    for key, plan in (fetch(DECOMP_BUDDY_PLANS).get("plans") or {}).items():
        if not key.startswith("github:"):
            continue
        for game in ((((plan.get("targets") or {}).get("android") or {}).get("games")) or []):
            build = game.get("build") or {}
            asset, tag = build.get("release_asset") or "", build.get("release_tag")
            if build.get("method") != "release" or not asset.lower().endswith(".apk") or not tag:
                continue
            info = games.get(key) or {}
            repo = info.get("repo") or key.split(":", 1)[1]
            title = game.get("game_title") or info.get("project") or repo
            out[repo.lower()] = new_port(
                repo, info.get("project") or title, title,
                DECOMP_BUDDY_CONSOLES.get(game.get("console") or info.get("console")),
                "port", info.get("boxartUrl") or info.get("iconUrl"), tag, iso_ms((build.get("scanned") or {}).get("at")),
                asset, f"https://github.com/{repo}/releases/download/{urllib.parse.quote(tag)}/{urllib.parse.quote(asset)}",
                (build.get("scanned") or {}).get("sha256"), build.get("package_id"), "decompbuddy.com")
            break
    return out


def merge(ports, extra):
    """Adds [extra]'s ports to [ports] by repository: a new one is added; one already listed gets
    the package name, and the newer release when the other catalog is behind."""
    by_repo = {(p.get("repository") or "").lower(): p for p in ports if p.get("repository")}
    added = newer = 0
    for repo, port in extra.items():
        have = by_repo.get(repo)
        if have is None:
            ports.append(port); by_repo[repo] = port; added += 1
            continue
        have.setdefault("sources", ["quiverlauncher.com"])
        if port["sources"][0] not in have["sources"]:
            have["sources"].append(port["sources"][0])
        if not have.get("package") and port.get("package"):
            have["package"] = port["package"]
        if not have.get("artwork") and port.get("artwork"):
            have["artwork"] = port["artwork"]
        if port.get("apkUrl") and port.get("released", 0) > (have.get("released") or 0) \
                and port.get("version") != have.get("version"):
            for k in ("version", "released", "apkName", "apkUrl", "sha256"):
                have[k] = port[k]
            newer += 1
    return added, newer


def apk_of(release):
    """The first arm64 APK in a release, else its first APK, as (name, url)."""
    apks = []
    for asset in release.get("assets") or []:
        if asset.get("os") == "android" and asset.get("format") == "apk" and asset.get("url"):
            sha = asset.get("checksum") or ""
            apks.append((asset.get("filename", ""), asset["url"], sha.removeprefix("sha256:") if sha.startswith("sha256:") else None))
    return next((a for a in apks if "arm64" in a[0].lower()), apks[0] if apks else (None, None, None))


def releases_url(source):
    repository, provider = source.get("repository"), source.get("provider")
    if not repository:
        return None
    if provider == "gitlab":
        return f"https://gitlab.com/{repository}/-/releases"
    return f"https://github.com/{repository}/releases/latest"


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join("build", "ports", "android.json")
    repos = {r["slug"]: r for r in pages("/release-status?limit=100")}
    # The diff: an app's releases are only asked for when its version moved since the last list.
    known = {}
    if os.path.isfile(out):
        with open(out, encoding="utf-8") as f:
            last = json.load(f)
        known = {p["slug"]: p for p in last.get("ports", [])}
    ports, asked = [], 0
    for app in pages("/apps?limit=100&os=android"):
        if "android" not in [str(s).lower() for s in app.get("supportedOS") or []]:
            continue
        slug, version = app["slug"], app.get("lastReleaseVersion")
        # Quiver's newest version can be ahead of the releases it lists (AeroGauge said v0.8.0
        # while its newest release with an APK was v0.7.1), so each entry's version and date are
        # its APK's own, and "listed" keeps Quiver's number for the diff.
        old = known.get(slug)
        if old and old.get("listed", old.get("version")) == version and "sha256" in old and "listed" in old:
            name, url, sha = old.get("apkName"), old.get("apkUrl"), old["sha256"]
            apk_version, apk_date = old.get("quiverApkVersion", old.get("version")), old.get("quiverApkDate", old.get("released"))
        else:
            asked += 1
            releases = get(f"/apps/{urllib.parse.quote(slug)}/releases?limit=1")["items"]
            name, url, sha = apk_of(releases[0]) if releases else (None, None, None)
            apk_version = (releases[0].get("version") if releases else None) or version
            apk_date = (releases[0].get("releasedAt") if releases else None) or app.get("lastReleaseAt")
        source = repos.get(app["slug"], {})
        ports.append({
            "slug": app["slug"],
            "name": app["name"],
            "type": app.get("projectType"),
            "consoles": app.get("consoles") or [],
            "games": [g.get("title") for g in app.get("games") or [] if g.get("title")],
            "description": app.get("description") or "",
            "artwork": app.get("artwork"),
            "version": apk_version if url else version,
            "released": apk_date if url else app.get("lastReleaseAt"),
            "listed": version,
            "quiverApkVersion": apk_version,
            "quiverApkDate": apk_date,
            "repository": source.get("repository"),
            "provider": source.get("provider"),
            # No APK: the app opens the project's releases page instead of installing.
            "releasesUrl": releases_url(source),
            "apkName": name,
            "apkUrl": url,
            "sha256": sha,
            "verified": bool(app.get("verified")),
            "recommended": app.get("recommended", 0),
            "issues": app.get("reportIssues", 0),
            "broken": app.get("reportBroken", 0),
            "sources": ["quiverlauncher.com"],
        })
    if not ports:
        raise SystemExit("No Android ports found: refusing to publish an empty list.")
    quiver = len(ports)
    for label, load in (("Recompa", recompa_ports), ("Decomp Buddy", decomp_buddy_ports)):
        try:
            extra = load()
        except Exception as e:  # one catalog down leaves its ports out today, not the whole list
            print(f"::warning::{label} not read: {e}")
            continue
        added, newer = merge(ports, extra)
        print(f"{label}: {len(extra)} ports, {added} new, {newer} with a newer release than listed")
    ports.sort(key=lambda p: p["name"].lower())
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"sources": ["quiverlauncher.com", "recompa.app", "decompbuddy.com"], "ports": ports}, f, indent=1)
    print(f"wrote {out}: {len(ports)} ports ({quiver} from Quiver), {asked} Quiver apps asked about")


if __name__ == "__main__":
    main()
