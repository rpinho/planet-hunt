# `gaia_kit` — Deterministic, SQLite-Cached Gaia DR4 Research Toolkit

Zero-dependency (Python 3 stdlib only) CLI and library for Gaia DR4 discovery waves.
Caches all TAP queries, Zenodo API responses, Zenodo `.zip`/`.tar.gz`/table attachments,
SIMBAD lookups, and VizieR cross-matches in a local SQLite database.

## Cache Location & Controls

- Default DB: `$GAIA_KIT_CACHE` or `~/.cache/gaia_kit/cache.sqlite`
- Override per call: `--cache /path/to/cache.sqlite`
- Bypass cached reads: `--no-cache`
- Custom TTL: `--ttl <seconds>` (default: `604800` = 7 days; Zenodo attachments default to 30 days)

## CLI Commands

Run from `/Users/ricardo/dev/planet-hunt`:

### 1. Cached Gaia DR4 TAP Query (`tap`)

```bash
# JSON output (default)
python3 -m tools.gaia_kit tap -q "SELECT TOP 5 source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source"

# CSV or Markdown table output
python3 -m tools.gaia_kit tap -q "SELECT TOP 5 source_id, ruwe FROM gaiadr4.gaia_source" --format markdown
python3 -m tools.gaia_kit tap --query-file my_query.sql --format csv -o results.csv
```

### 2. Deep Zenodo Prior-Art Scanner (`prior-art`)

Searches Zenodo REST API by exact `source_id`, target names, and recent Gaia DR4 topic queries,
**and downloads + scans inside `.csv`, `.tsv`, `.json`, `.txt`, `.zip`, and `.tar.gz` attachments**
(cached in SQLite) for `source_id`, name, and spherical coordinate matches.

```bash
python3 -m tools.gaia_kit prior-art \
  --source-id 1234567890123456789 \
  --coord 210.12345,-35.67890 \
  --name "TIC 106734003" \
  --topic-query "Gaia DR4 (compact OR flyby OR quintuple OR exoplanet)" \
  --radius-arcsec 10 \
  --format markdown
```

### 3. Multi-Catalog Source Vetter (`vet`)

Queries Gaia DR4 (`gaia_source`, `nss_two_body_orbit`, `spurious_signal`, `<15"` cone neighbors),
SIMBAD TAP, and VizieR (`J/ApJ/935/L9` Bailer-Jones 2022, 2MASS `II/246/out`, AllWISE `II/328/allwise`,
GALEX `II/335/galex_ais`) with automatic caching and diagnostic flags (`HIGH_RUWE`, `NSS_ORBIT`,
`SPURIOUS`, `CROWDED`, `CLOSE_NEIGHBOR`, `BJ22_MATCH`).

```bash
python3 -m tools.gaia_kit vet 1234567890123456789 9876543210987654321 --format markdown
python3 -m tools.gaia_kit vet --source-id 1234567890123456789 --format json -o vet_report.json
```

### 4. Cache Stats & Maintenance (`stats`)

```bash
python3 -m tools.gaia_kit stats
python3 -m tools.gaia_kit stats --format json
python3 -m tools.gaia_kit stats --purge-expired
python3 -m tools.gaia_kit stats --clear zenodo
```

## Running Offline Unit Tests

```bash
python3 -m unittest discover -s tools/gaia_kit/tests -v
```
