#!/usr/bin/env python
"""Fetch the 27 CMS release files this artifact reads, and verify them.

The tables are not redistributed here: the PTP and MUE files carry CPT
descriptions that belong to the American Medical Association, and CMS
distributes them under its own terms. So the artifact ships the manifest ---
URL, byte count, SHA-256 --- and this script, which turns it back into bytes.

    python data/fetch.py            # download what is missing, verify all
    python data/fetch.py --check    # verify only, no network
    python data/fetch.py --cms      # the two CY2024 utilisation releases

A file that fails its hash is deleted rather than kept, because a corrupt table
silently changes a count and the whole point of the exercise is the count.

Behind a proxy: set HTTPS_PROXY / HTTP_PROXY, or pass --proxy host:port.
"""
import argparse
import hashlib
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# The two CY2024 utilisation releases exp/utilization.py and exp/empty_cases.py
# read. They are not in manifest.json because CMS reissues them under a new
# release code, so the pin is the release code plus the byte count rather than a
# hash: the hash of a 3.25 GB reissue would differ for reasons that do not change
# a single count. --cms checks the byte count for exactly that reason.
CMS = [
    ("data/cms/mup_phy_2024_prov_svc.csv",
     "https://data.cms.gov/sites/default/files/2026-05/"
     "b5ebab5a-f490-418a-9bce-4b9f31419356/PHY_R26_P05_V10_D24_Prov_Svc.csv",
     3250282192, "PHY_R26_P05_V10_D24_Prov_Svc"),
    ("data/cms/mup_phy_2024_geo.csv",
     "https://data.cms.gov/sites/default/files/2026-05/"
     "e534c74b-79b8-4892-8a95-5a17e2dfec9f/MUP_PHY_R26_P05_V10_D24_Geo.csv",
     42078094, "MUP_PHY_R26_P05_V10_D24_Geo"),
]


def fetch_cms(opener, check):
    bad = 0
    for rel, url, want, code in CMS:
        dst = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.exists(dst) and os.path.getsize(dst) == want:
            print("OK       %s  %d bytes (%s)" % (rel, want, code))
            continue
        if check:
            print("MISSING  %s  (want %d bytes)" % (rel, want))
            bad += 1
            continue
        print("GET      %s  %d bytes (%s)" % (rel, want, code))
        req = urllib.request.Request(url, headers={"User-Agent": "curl/8"})
        got = 0
        with opener.open(req, timeout=600) as r, open(dst, "wb") as f:
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                f.write(b)
                got += len(b)
        if got != want:
            print("BAD      %s  got %d bytes, wanted %d; CMS has reissued this "
                  "release under a new code. The counts do not move between "
                  "reissues, but the row set can: check the release page before "
                  "using it." % (rel, got, want))
            bad += 1
    print("\n%d/%d verified" % (len(CMS) - bad, len(CMS)))
    return 1 if bad else 0


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="verify, do not download")
    ap.add_argument("--proxy", default=None, help="host:port")
    ap.add_argument("--cms", action="store_true",
                    help="fetch the two CY2024 utilisation releases instead")
    a = ap.parse_args()

    manifest = json.load(open(os.path.join(HERE, "manifest.json"), encoding="utf-8"))
    handlers = []
    if a.proxy:
        handlers.append(urllib.request.ProxyHandler(
            {"http": "http://" + a.proxy, "https": "http://" + a.proxy}))
    opener = urllib.request.build_opener(*handlers)

    if a.cms:
        return fetch_cms(opener, a.check)

    bad = 0
    for row in manifest:
        dst = os.path.join(ROOT, row["path"])
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.exists(dst):
            if a.check:
                print("MISSING  %s" % row["path"])
                bad += 1
                continue
            print("GET      %s" % row["path"])
            req = urllib.request.Request(row["url"], headers={"User-Agent": "curl/8"})
            with opener.open(req, timeout=300) as r, open(dst, "wb") as f:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
        size = os.path.getsize(dst)
        digest = sha256(dst)
        if size != row["bytes"] or digest != row["sha256"]:
            print("BAD      %s  size %d (want %d)" % (row["path"], size, row["bytes"]))
            os.remove(dst)
            bad += 1
        else:
            print("OK       %s  %d bytes" % (row["path"], size))

    print("\n%d/%d verified" % (len(manifest) - bad, len(manifest)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
