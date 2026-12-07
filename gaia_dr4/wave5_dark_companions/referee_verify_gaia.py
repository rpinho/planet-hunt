import os
#!/usr/bin/env python3
"""
Clean-room independent verification script for Gaia DR4 Wave 5 candidates.
Queries live ESA Gaia Archive TAP (DR4 + DR3 + TAP_SCHEMA) directly.
"""
import json
import math
import urllib.parse
import urllib.request

TAP_URL = "https://gea.esac.esa.int/tap-server/tap/sync"

CANDIDATES = [
    5750619883999186176,
    3120657648832037504,
    5390582185849093248,
]

def tap_query(adql):
    data = urllib.parse.urlencode({
        "REQUEST": "doQuery",
        "LANG": "ADQL",
        "FORMAT": "json",
        "QUERY": adql,
    }).encode("utf-8")
    req = urllib.request.Request(TAP_URL, data=data, method="POST")
    with urllib.request.urlopen(req, timeout=120) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    cols = [m["name"] for m in raw["metadata"]]
    rows = [dict(zip(cols, r)) for r in raw["data"]]
    return rows

def main():
    out = {}
    id_list = ",".join(str(x) for x in CANDIDATES)

    print("1. Querying TAP_SCHEMA for gaiadr4.nss_two_body_orbit columns (especially flags/bit_index)...")
    schema_rows = tap_query("""
        SELECT column_name, datatype, description
        FROM TAP_SCHEMA.columns
        WHERE table_name = 'gaiadr4.nss_two_body_orbit'
        ORDER BY column_name
    """)
    out["nss_schema"] = schema_rows
    for r in schema_rows:
        if any(k in r["column_name"] for k in ["flag", "bit", "thiele", "semi", "incl", "corr", "jitter", "gof", "sig"]):
            print(f"  {r['column_name']}: {r['description']}")

    print("\n2. Checking available gaiadr4 tables for AP / compact / BH...")
    tables = tap_query("""
        SELECT table_name, description
        FROM TAP_SCHEMA.tables
        WHERE schema_name = 'gaiadr4'
        ORDER BY table_name
    """)
    out["dr4_tables"] = [t["table_name"] for t in tables]
    ap_tables = [t["table_name"] for t in tables if any(k in t["table_name"] for k in ["ap_", "astro", "nss", "bh", "compact", "vari"])]
    print("  Relevant DR4 tables:", ap_tables)

    print("\n3. Querying gaiadr4.nss_two_body_orbit (all columns)...")
    nss_rows = tap_query(f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({id_list})")
    out["nss_two_body_orbit"] = nss_rows
    print(f"  Retrieved {len(nss_rows)} rows")

    print("\n4. Querying gaiadr4.gaia_source (SELECT *)...")
    gs_rows = tap_query(f"SELECT * FROM gaiadr4.gaia_source WHERE source_id IN ({id_list})")
    out["gaia_source_dr4"] = gs_rows
    print(f"  Retrieved {len(gs_rows)} rows")

    print("\n5. Querying gaiadr4.nss_masses, supp, multiplicity, vari tables...")
    for tbl in [
        "gaiadr4.nss_masses",
        "gaiadr4.nss_masses_supp",
        "gaiadr4.nss_two_body_orbit_supp",
        "gaiadr4.nss_multiplicity",
        "gaiadr4.ap_rvs",
        "gaiadr4.ap_xp",
        "gaiadr4.ap_class",
        "gaiadr4.ap_hot",
        "gaiadr4.ap_emission",
        "gaiadr4.vari_summary",
        "gaiadr4.vari_rad_vel_statistics",
        "gaiadr4.vari_rotation_modulation",
        "gaiadr4.vari_flaring_star",
        "gaiadr4.vari_eclipsing_binary",
        "gaiadr4.vari_compact_companion",
        "gaiadr4.bh_two_body_orbit",
    ]:
        if tbl in out["dr4_tables"]:
            try:
                r = tap_query(f"SELECT * FROM {tbl} WHERE source_id IN ({id_list})")
                out[tbl] = r
                print(f"  {tbl}: {len(r)} rows")
            except Exception as e:
                print(f"  {tbl} error: {e}")

    print("\n6. Checking empirical distribution of flags = 268435456 in gaiadr4.nss_two_body_orbit...")
    try:
        flag_dist = tap_query("""
            SELECT solution_type, flags, COUNT(*) AS cnt
            FROM gaiadr4.nss_two_body_orbit
            WHERE solution_type = 'AstroSpectroSB1'
            GROUP BY solution_type, flags
            ORDER BY cnt DESC
        """)
        out["astrospectrosb1_flags_dist"] = flag_dist[:25]
        print("  Top AstroSpectroSB1 flags:")
        for r in flag_dist[:10]:
            b = [i for i in range(64) if (int(r["flags"] or 0) & (1 << i))]
            print(f"    flags={r['flags']} (bits={b}): {r['cnt']}")
    except Exception as e:
        print("  flags dist error:", e)

    print("\n7. Querying gaiadr3.gaia_source & gaiadr3.nss_two_body_orbit...")
    dr3_gs = tap_query(f"""
        SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmdec, ruwe,
               phot_g_mean_mag, bp_rp, phot_bp_rp_excess_factor,
               astrometric_excess_noise, astrometric_excess_noise_sig,
               ipd_frac_multi_peak, ipd_gof_harmonic_amplitude, non_single_star,
               teff_gspphot, logg_gspphot, mh_gspphot, ag_gspphot, ebpminrp_gspphot,
               distance_gspphot
        FROM gaiadr3.gaia_source
        WHERE source_id IN ({id_list})
    """)
    out["gaia_source_dr3"] = dr3_gs
    dr3_nss = tap_query(f"SELECT * FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({id_list})")
    out["nss_dr3"] = dr3_nss
    print(f"  DR3 gaia_source: {len(dr3_gs)}, DR3 nss: {len(dr3_nss)}")

    print("\n9. Gaia DR4 30-arcsec crowding cone search around all 3 candidates...")
    crowding = {}
    for row in gs_rows:
        sid = row["source_id"]
        ra, dec = row["ra"], row["dec"]
        neighbors = tap_query(f"""
            SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmdec,
                   phot_g_mean_mag, bp_rp, ruwe, ipd_frac_multi_peak,
                   DISTANCE(POINT('ICRS', {ra}, {dec}), POINT('ICRS', ra, dec)) * 3600.0 AS sep_arcsec
            FROM gaiadr4.gaia_source
            WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {30.0/3600.0}))
            ORDER BY sep_arcsec ASC
        """)
        crowding[str(sid)] = neighbors
        print(f"  {sid}: {len(neighbors)-1} neighbors within 30\"")
        for nb in neighbors[1:6]:
            print(f"    sep={nb['sep_arcsec']:.2f}\" G={nb['phot_g_mean_mag']} bp_rp={nb['bp_rp']} plx={nb['parallax']} id={nb['source_id']}")
    out["crowding_30arcsec"] = crowding

    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "referee_gaia_raw.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("\nSaved referee_gaia_raw.json")

if __name__ == "__main__":
    main()
