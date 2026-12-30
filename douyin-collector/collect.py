#!/usr/bin/env python3
"""Collect public Douyin share-page metadata (and optionally originals).

No cookies, no login, no account automation. Rate-limited.
For internal learning / research material only; respect platform terms
and copyright -- do not re-upload other creators' videos.

Usage:
  python3 collect.py --out ./material --ids 7703488061065284905 [...]
  python3 collect.py --out ./material --ids-file ids.txt [--download] [--cover]

ids.txt: one aweme_id per line, optionally "slug,aweme_id".
Output: <out>/collect.json, plus <out>/raw/<slug>-<id>.mp4 with --download
and <out>/covers/<slug>-cover.webp with --cover.
"""
import argparse, datetime, json, pathlib, re, sys, time, urllib.request

UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
      "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
TZ8 = datetime.timezone(datetime.timedelta(hours=8))

def fetch(url, referer=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA,
                                 **({"Referer": referer} if referer else {})})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

def collect_one(slug, vid, out, download, cover):
    rec = {"slug": slug, "aweme_id": vid, "ok": False}
    share = f"https://www.iesdouyin.com/share/video/{vid}/"
    html = fetch(share).decode("utf-8", "ignore")
    m = re.search(r"window\._ROUTER_DATA\s*=\s*(\{.*?\})</script>", html, re.S)
    if not m:
        raise ValueError("share page structure not recognized")
    item = json.loads(m.group(1))["loaderData"]["video_(id)/page"]["videoInfoRes"]["item_list"][0]
    st = item.get("statistics", {})
    video = item.get("video") or {}
    rec.update(
        desc=item.get("desc"),
        create_time=item.get("create_time"),
        date=(datetime.datetime.fromtimestamp(item["create_time"], TZ8)
              .strftime("%Y-%m-%d %H:%M") if item.get("create_time") else None),
        duration_s=round((video.get("duration") or item.get("duration") or 0) / 1000, 1),
        digg=st.get("digg_count"), comment=st.get("comment_count"),
        collect=st.get("collect_count"), share=st.get("share_count"),
        music_title=(item.get("music") or {}).get("title"),
        width=video.get("width"), height=video.get("height"),
    )
    if download:
        urls = (video.get("play_addr") or {}).get("url_list", [])
        if not urls:
            raise ValueError("no play_addr in share page")
        raw = out / "raw"; raw.mkdir(parents=True, exist_ok=True)
        fp = raw / f"{slug}-{vid}.mp4"
        if not fp.exists():
            fp.write_bytes(fetch(urls[0], referer=share))
        rec["bytes"] = fp.stat().st_size
        rec["ok"] = rec["bytes"] > 100000
    else:
        rec["ok"] = True
    if cover:
        covers = (video.get("cover") or {}).get("url_list", [])
        if covers:
            cdir = out / "covers"; cdir.mkdir(parents=True, exist_ok=True)
            cp = cdir / f"{slug}-cover.webp"
            if not cp.exists():
                cp.write_bytes(fetch(covers[0], referer=share))
            rec["cover_bytes"] = cp.stat().st_size
    return rec

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", default="./material", help="output directory")
    p.add_argument("--ids", nargs="*", default=[], help="aweme_id list")
    p.add_argument("--ids-file", help="file with one id (or slug,id) per line")
    p.add_argument("--download", action="store_true", help="download originals")
    p.add_argument("--cover", action="store_true", help="download covers")
    p.add_argument("--sleep", type=float, default=2.0, help="seconds between requests")
    a = p.parse_args()

    entries = [(vid, vid) for vid in a.ids]
    if a.ids_file:
        for line in pathlib.Path(a.ids_file).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "," in line:
                slug, vid = [x.strip() for x in line.split(",", 1)]
            else:
                slug = vid = line
            entries.append((slug, vid))
    if not entries:
        p.error("give --ids or --ids-file")

    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    rows = []
    for slug, vid in entries:
        try:
            rec = collect_one(slug, vid, out, a.download, a.cover)
            print(slug, "OK", rec.get("date"), rec.get("duration_s"), "s digg", rec.get("digg"))
        except Exception as e:
            rec = {"slug": slug, "aweme_id": vid, "ok": False,
                   "error": f"{type(e).__name__}: {e}"}
            print(slug, "FAIL", rec["error"])
        rows.append(rec)
        time.sleep(a.sleep)
    (out / "collect.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print("done ok", sum(r["ok"] for r in rows), "/", len(rows))
    return 0 if all(r["ok"] for r in rows) else 1

if __name__ == "__main__":
    sys.exit(main())
