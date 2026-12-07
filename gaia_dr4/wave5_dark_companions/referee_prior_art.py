import os
#!/usr/bin/env python3
"""
Exhaustive independent prior-art audit for the 3 Gaia DR4 Wave 5 candidates:
- Zenodo REST API (exact IDs, names, plus downloading/scanning recent Dec 2026 Gaia DR4 Zenodo tables!)
- arXiv API (exact IDs, names, plus recent Dec 2026 Gaia DR4 compact/NS/WD/BH papers)
"""
import json
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

TARGETS = [
    ("5750619883999186176", ["5750619883999186176", "UCAC4 406-047016", "406-047016", "084756", "131.9848"]),
    ("3120657648832037504", ["3120657648832037504", "063529", "98.8723"]),
    ("5390582185849093248", ["5390582185849093248", "WDJ110134", "110134.70-401502", "GALEX J110134", "165.3946"]),
]

def http_get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "Antigravity-Referee/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")

def main():
    out = {"zenodo_direct": {}, "zenodo_recent_dr4": [], "zenodo_file_hits": {}, "arxiv_direct": {}, "arxiv_recent_dr4": []}

    print("=== 1. Zenodo Direct Searches ===")
    for sid, terms in TARGETS:
        out["zenodo_direct"][sid] = {}
        for t in terms:
            url = f"https://zenodo.org/api/records?q={urllib.parse.quote(t)}&size=10"
            try:
                data = json.loads(http_get(url))
                hits = data.get("hits", {}).get("hits", [])
                out["zenodo_direct"][sid][t] = [{"id": h["id"], "title": h["metadata"].get("title"), "date": h["metadata"].get("publication_date")} for h in hits]
                if hits:
                    print(f"  [HIT] {sid} term='{t}': {len(hits)} hits -> {[h['id'] for h in hits]}")
            except Exception as e:
                print(f"  Zenodo error for '{t}': {e}")

    print("\n=== 2. Zenodo Recent Gaia DR4 Compact/NS/WD/BH Records (File Scan) ===")
    seen_rec = {}
    for q in [
        '"Gaia DR4" compact companion',
        '"Gaia DR4" neutron star',
        '"Gaia DR4" black hole',
        '"Gaia DR4" white dwarf binary',
        '"Gaia DR4" nss_two_body_orbit',
        '"Gaia DR4" dark companion',
    ]:
        url = f"https://zenodo.org/api/records?q={urllib.parse.quote(q)}&sort=mostrecent&size=25"
        try:
            data = json.loads(http_get(url))
            for h in data.get("hits", {}).get("hits", []):
                rid = h["id"]
                if rid not in seen_rec:
                    seen_rec[rid] = h
        except Exception as e:
            print(f"  Zenodo recent query '{q}' error: {e}")

    print(f"  Found {len(seen_rec)} unique recent Gaia DR4 Zenodo records.")
    all_ids = [t[0] for t in TARGETS]
    for rid, h in sorted(seen_rec.items(), key=lambda kv: kv[1]["metadata"].get("publication_date", ""), reverse=True):
        meta = h.get("metadata", {})
        title = meta.get("title", "")
        pub_date = meta.get("publication_date", "")
        desc = meta.get("description", "") or ""
        files = h.get("files", [])
        out["zenodo_recent_dr4"].append({"id": rid, "date": pub_date, "title": title, "n_files": len(files)})
        # Check description
        for sid in all_ids:
            if sid in desc or sid in title:
                print(f"  [DESC HIT!] {sid} in Zenodo {rid} ({pub_date}): {title}")
                out["zenodo_file_hits"].setdefault(sid, []).append({"zenodo_id": rid, "where": "metadata", "title": title})
        # Scan small text/csv/tsv/json/md files (< 5 MB)
        for f in files:
            key = f.get("key", "")
            size = f.get("size", 0)
            link = f.get("links", {}).get("self")
            if link and size < 5_000_000 and any(key.lower().endswith(ext) for ext in [".csv", ".tsv", ".txt", ".json", ".md", ".dat", ".ecsv"]):
                try:
                    content = http_get(link, timeout=20)
                    for sid in all_ids:
                        if sid in content:
                            print(f"  [FILE HIT!!] {sid} in Zenodo {rid}/{key} ({pub_date}): {title}")
                            out["zenodo_file_hits"].setdefault(sid, []).append({"zenodo_id": rid, "file": key, "title": title, "date": pub_date})
                except Exception:
                    pass

    print("\n=== 3. arXiv Direct & Recent Gaia DR4 Searches ===")
    for sid, terms in TARGETS:
        out["arxiv_direct"][sid] = {}
        for t in terms[:3]:
            url = f"http://export.arxiv.org/api/query?search_query=all:{urllib.parse.quote(t)}&max_results=5"
            try:
                xml_txt = http_get(url)
                root = ET.fromstring(xml_txt)
                ns = {"a": "http://www.w3.org/2005/Atom"}
                entries = root.findall("a:entry", ns)
                out["arxiv_direct"][sid][t] = [{"id": e.find("a:id", ns).text, "title": e.find("a:title", ns).text.strip()} for e in entries]
                if entries:
                    print(f"  [arXiv HIT] {sid} term='{t}': {len(entries)}")
            except Exception as e:
                print(f"  arXiv error for '{t}': {e}")

    # Recent Gaia DR4 papers on arXiv
    url = 'http://export.arxiv.org/api/query?search_query=all:%22Gaia+DR4%22+AND+(all:compact+OR+all:neutron+OR+all:black+OR+all:white+dwarf+OR+all:nss)&sortBy=submittedDate&sortOrder=descending&max_results=20'
    try:
        xml_txt = http_get(url)
        root = ET.fromstring(xml_txt)
        ns = {"a": "http://www.w3.org/2005/Atom"}
        for e in root.findall("a:entry", ns):
            aid = e.find("a:id", ns).text
            title = e.find("a:title", ns).text.strip().replace("\n", " ")
            pub = e.find("a:published", ns).text
            summ = e.find("a:summary", ns).text
            out["arxiv_recent_dr4"].append({"id": aid, "published": pub, "title": title})
            for sid in all_ids:
                if sid in summ or sid in title:
                    print(f"  [arXiv RECENT HIT!] {sid} in {aid}: {title}")
        print(f"  Retrieved {len(out['arxiv_recent_dr4'])} recent Gaia DR4 arXiv papers.")
        for p in out["arxiv_recent_dr4"][:10]:
            print(f"    {p['published'][:10]} {p['id'].split('/')[-1]}: {p['title'][:100]}")
    except Exception as e:
        print(f"  arXiv recent error: {e}")

    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "referee_prior_art.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("\nSaved referee_prior_art.json")

if __name__ == "__main__":
    main()
