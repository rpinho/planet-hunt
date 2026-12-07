import os
#!/usr/bin/env python3
"""
Independent multi-wavelength, crowding, extinction, and SIMBAD verification
using CfA VizieR ASU-TSV and CfA SIMBAD TAP.
"""
import json
import urllib.parse
import urllib.request

CANDIDATES = {
    "5750619883999186176": {"ra": 131.984802, "dec": -8.950580, "name": "UCAC4 406-047016"},
    "3120657648832037504": {"ra": 98.872303, "dec": 1.226686, "name": "K/M dwarf b=-3"},
    "5390582185849093248": {"ra": 165.394589, "dec": -40.250723, "name": "WDJ110134.70-401502.48"},
}

VIZIER_ASU = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
SIMBAD_TAP = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"

def vizier_asu(source, ra, dec, radius_arcsec):
    params = urllib.parse.urlencode({
        "-source": source,
        "-c": f"{ra:.6f} {dec:+.6f}",
        "-c.rs": f"{radius_arcsec}",
        "-out.max": "20",
        "-out.add": "_r",
        "-out.all": "1",
    })
    url = f"{VIZIER_ASU}?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "Antigravity-Referee/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        txt = resp.read().decode("utf-8", errors="replace")
    lines = [l for l in txt.splitlines() if l.strip() and not l.startswith("#")]
    if len(lines) < 3:
        return []
    header = [h.strip() for h in lines[0].split("\t")]
    # lines[1] is units, lines[2] is dashes
    rows = []
    for l in lines[3:]:
        vals = [v.strip() for v in l.split("\t")]
        if len(vals) == len(header):
            rows.append(dict(zip(header, vals)))
    return rows

def simbad_cone(ra, dec, radius_arcsec=15.0):
    q = f"""
    SELECT main_id, otype, ra, dec, sp_type, nbref,
           DISTANCE(POINT('ICRS', {ra}, {dec}), POINT('ICRS', ra, dec)) * 3600.0 AS sep_arcsec
    FROM basic
    WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {radius_arcsec/3600.0}))
    ORDER BY sep_arcsec ASC
    """
    data = urllib.parse.urlencode({
        "REQUEST": "doQuery",
        "LANG": "ADQL",
        "FORMAT": "json",
        "QUERY": q,
    }).encode("utf-8")
    req = urllib.request.Request(SIMBAD_TAP, data=data, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    cols = [m["name"] for m in raw["metadata"]]
    return [dict(zip(cols, r)) for r in raw["data"]]

def main():
    out = {}
    catalogs = [
        ("2MASS", "II/246/out", 15.0),
        ("AllWISE", "II/328/allwise", 15.0),
        ("CatWISE2020", "II/365/catwise", 15.0),
        ("GALEX_AIS", "II/335/galex_ais", 20.0),
        ("PS1", "II/349/ps1", 15.0),
        ("DECaPS2", "II/374/decaps2", 15.0),
        ("SkyMapper_DR4", "II/379/smssdr4", 15.0),
        ("VHS_DR5", "II/367/vhs_dr5", 15.0),
        ("GF21_WD", "J/MNRAS/508/3877/maincat", 10.0),
        ("eRASS1_Main", "J/A+A/682/A34/erass1-m", 30.0),
        ("ATNF_PSR", "B/psr/psr", 60.0),
        ("Shahaf23", "J/MNRAS/518/2991", 15.0),
        ("Shahaf24", "J/MNRAS/529/5840", 15.0),
    ]

    for sid, info in CANDIDATES.items():
        ra, dec = info["ra"], info["dec"]
        print(f"\n=== {sid} ({info['name']}) RA={ra:.6f} Dec={dec:.6f} ===")
        res = {"vizier": {}, "simbad": []}
        for cname, src, rad in catalogs:
            try:
                rows = vizier_asu(src, ra, dec, rad)
                res["vizier"][cname] = rows
                if rows:
                    print(f"  {cname} ({src}, <{rad}\"): {len(rows)} rows")
                    r0 = rows[0]
                    if cname == "GALEX_AIS":
                        for k, r in enumerate(rows[:3]):
                            print(f"    GALEX[{k}] r={r.get('_r')}\" RA={r.get('RAJ2000')} DE={r.get('DEJ2000')} FUV={r.get('FUVmag')}±{r.get('e_FUVmag')} NUV={r.get('NUVmag')}±{r.get('e_NUVmag')} Fafl={r.get('Fafl')} Nafl={r.get('Nafl')} Fexf={r.get('Fexf')} Nexf={r.get('Nexf')} e_pos={r.get('e_pos')} FUVexp={r.get('FUVexp')} NUVexp={r.get('NUVexp')}")
                    elif cname == "2MASS":
                        print(f"    r={r0.get('_r')}\" J={r0.get('Jmag')} H={r0.get('Hmag')} K={r0.get('Kmag')} Qflg={r0.get('Qflg')}")
                    elif cname == "AllWISE":
                        print(f"    r={r0.get('_r')}\" W1={r0.get('W1mag')} W2={r0.get('W2mag')} W3={r0.get('W3mag')} qph={r0.get('qph')} ccf={r0.get('ccf')}")
                    elif cname in ("PS1", "DECaPS2", "SkyMapper_DR4", "VHS_DR5"):
                        for k, r in enumerate(rows[:4]):
                            mags = {m: r.get(m) for m in ["gmag","rmag","imag","zmag","ymag","Ymag","gPSF","rPSF","iPSF","zPSF","Jpmag","Kspmag","Jmag","Ksmag"] if r.get(m)}
                            print(f"    {cname}[{k}] r={r.get('_r')}\" {mags}")
                    elif cname == "GF21_WD":
                        print(f"    GF21: WDJ={r0.get('WDJ')} Pwd={r0.get('Pwd')} TeffH={r0.get('TeffH')}±{r0.get('e_TeffH')} loggH={r0.get('loggH')}±{r0.get('e_loggH')} MassH={r0.get('MassH')}±{r0.get('e_MassH')} TeffHe={r0.get('TeffHe')} MassHe={r0.get('MassHe')} SDSS={r0.get('SDSS')}")
                    elif cname == "eRASS1_Main":
                        print(f"    eRASS1: r={r0.get('_r')}\" ML_CTS={r0.get('ML_CTS_1')} DET_LIKE={r0.get('DET_LIKE_0')} Flux={r0.get('ML_FLUX_1')}")
                    else:
                        print(f"    r={r0.get('_r')}\" keys={list(r0.keys())[:8]}")
                else:
                    print(f"  {cname}: 0 rows")
            except Exception as e:
                res["vizier"][cname] = {"error": str(e)}
                print(f"  {cname} error: {e}")

        try:
            srows = simbad_cone(ra, dec, 15.0)
            res["simbad"] = srows
            print(f"  SIMBAD (<15\"): {srows}")
        except Exception as e:
            print(f"  SIMBAD error: {e}")
        out[sid] = res

    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "referee_external_raw.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("\nSaved referee_external_raw.json")

if __name__ == "__main__":
    main()
