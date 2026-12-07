"""SQLite key-value HTTP and query cache for gaia_kit.

Uses only Python standard library (`sqlite3`, `urllib`, `hashlib`, `json`).
Default database location: `$GAIA_KIT_CACHE` or `~/.cache/gaia_kit/cache.sqlite`.
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable

DEFAULT_TTL_SECONDS: float = 7 * 24 * 3600  # 7 days
USER_AGENT = "gaia-kit/0.1 (planet-hunt; stdlib urllib)"
TRANSIENT_HTTP_CODES = frozenset({429, 500, 502, 503, 504})


def get_default_cache_path() -> Path:
    """Return the default SQLite cache file path."""
    env_path = os.environ.get("GAIA_KIT_CACHE", "").strip()
    if env_path:
        return Path(env_path).expanduser()
    return Path.home() / ".cache" / "gaia_kit" / "cache.sqlite"


def make_cache_key(namespace: str, *parts: Any) -> str:
    """Build a deterministic SHA-256 hex cache key for `(namespace, *parts)`."""
    canonical = json.dumps(
        [namespace, *parts],
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        default=str,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class SQLiteCache:
    """Persistent SQLite key-value cache with TTL, namespaces, and hit/miss stats."""

    def __init__(
        self,
        db_path: str | Path | None = None,
        *,
        default_ttl: float | None = DEFAULT_TTL_SECONDS,
    ) -> None:
        self.db_path = Path(db_path).expanduser() if db_path is not None else get_default_cache_path()
        self.default_ttl = default_ttl
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        self._conn.execute("PRAGMA journal_mode=WAL;")
        self._conn.execute("PRAGMA synchronous=NORMAL;")
        self._init_schema()

    def _init_schema(self) -> None:
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS entries (
                    cache_key TEXT PRIMARY KEY,
                    namespace TEXT NOT NULL,
                    label TEXT NOT NULL DEFAULT '',
                    payload BLOB NOT NULL,
                    content_type TEXT NOT NULL DEFAULT 'application/octet-stream',
                    created_at REAL NOT NULL,
                    expires_at REAL,
                    size_bytes INTEGER NOT NULL
                )
                """
            )
            self._conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_entries_namespace ON entries(namespace)"
            )
            self._conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_entries_expires ON entries(expires_at)"
            )
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS meta_stats (
                    key TEXT PRIMARY KEY,
                    value INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            for stat_key in ("hits", "misses", "bypasses", "writes"):
                self._conn.execute(
                    "INSERT OR IGNORE INTO meta_stats(key, value) VALUES (?, 0)",
                    (stat_key,),
                )

    def _inc_stat(self, key: str, delta: int = 1) -> None:
        with self._conn:
            self._conn.execute(
                "UPDATE meta_stats SET value = value + ? WHERE key = ?",
                (delta, key),
            )

    def get(
        self,
        cache_key: str,
        *,
        no_cache: bool = False,
        now: float | None = None,
    ) -> bytes | None:
        """Return cached bytes or None on miss/expiry/bypass."""
        if no_cache:
            self._inc_stat("bypasses")
            return None

        current_time = time.time() if now is None else now
        row = self._conn.execute(
            "SELECT payload, expires_at FROM entries WHERE cache_key = ?",
            (cache_key,),
        ).fetchone()
        if row is None:
            self._inc_stat("misses")
            return None

        payload, expires_at = row
        if expires_at is not None and expires_at <= current_time:
            with self._conn:
                self._conn.execute("DELETE FROM entries WHERE cache_key = ?", (cache_key,))
            self._inc_stat("misses")
            return None

        self._inc_stat("hits")
        return bytes(payload)

    def get_json(
        self,
        cache_key: str,
        *,
        no_cache: bool = False,
        now: float | None = None,
    ) -> Any | None:
        raw = self.get(cache_key, no_cache=no_cache, now=now)
        if raw is None:
            return None
        return json.loads(raw.decode("utf-8"))

    def set(
        self,
        cache_key: str,
        payload: bytes,
        *,
        namespace: str = "default",
        label: str = "",
        content_type: str = "application/octet-stream",
        ttl: float | None = ...,  # type: ignore[assignment]
        now: float | None = None,
    ) -> None:
        """Store raw bytes in cache with optional TTL (None = never expires)."""
        current_time = time.time() if now is None else now
        effective_ttl = self.default_ttl if ttl is ... else ttl
        expires_at = None if effective_ttl is None else current_time + float(effective_ttl)
        short_label = label[:200]
        with self._conn:
            self._conn.execute(
                """
                INSERT INTO entries (
                    cache_key, namespace, label, payload, content_type,
                    created_at, expires_at, size_bytes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(cache_key) DO UPDATE SET
                    namespace = excluded.namespace,
                    label = excluded.label,
                    payload = excluded.payload,
                    content_type = excluded.content_type,
                    created_at = excluded.created_at,
                    expires_at = excluded.expires_at,
                    size_bytes = excluded.size_bytes
                """,
                (
                    cache_key,
                    namespace,
                    short_label,
                    sqlite3.Binary(payload),
                    content_type,
                    current_time,
                    expires_at,
                    len(payload),
                ),
            )
            self._conn.execute(
                "UPDATE meta_stats SET value = value + 1 WHERE key = 'writes'"
            )

    def set_json(
        self,
        cache_key: str,
        obj: Any,
        *,
        namespace: str = "default",
        label: str = "",
        ttl: float | None = ...,  # type: ignore[assignment]
        now: float | None = None,
    ) -> None:
        encoded = json.dumps(obj, ensure_ascii=True, separators=(",", ":")).encode("utf-8")
        self.set(
            cache_key,
            encoded,
            namespace=namespace,
            label=label,
            content_type="application/json",
            ttl=ttl,
            now=now,
        )

    def purge_expired(self, *, now: float | None = None) -> int:
        """Delete expired entries and return the number removed."""
        current_time = time.time() if now is None else now
        with self._conn:
            cur = self._conn.execute(
                "DELETE FROM entries WHERE expires_at IS NOT NULL AND expires_at <= ?",
                (current_time,),
            )
            return cur.rowcount

    def clear(self, namespace: str | None = None) -> int:
        """Delete all entries (or all entries in `namespace`) and return count removed."""
        with self._conn:
            if namespace is None:
                cur = self._conn.execute("DELETE FROM entries")
            else:
                cur = self._conn.execute(
                    "DELETE FROM entries WHERE namespace = ?",
                    (namespace,),
                )
            return cur.rowcount

    def stats(self) -> dict[str, Any]:
        """Return cache statistics including hit rate and per-namespace usage."""
        counts = dict(self._conn.execute("SELECT key, value FROM meta_stats").fetchall())
        hits = int(counts.get("hits", 0))
        misses = int(counts.get("misses", 0))
        bypasses = int(counts.get("bypasses", 0))
        writes = int(counts.get("writes", 0))
        lookups = hits + misses
        hit_rate = (hits / lookups) if lookups > 0 else 0.0

        total_entries, total_payload = self._conn.execute(
            "SELECT COUNT(*), COALESCE(SUM(size_bytes), 0) FROM entries"
        ).fetchone()

        by_ns_rows = self._conn.execute(
            """
            SELECT namespace, COUNT(*), COALESCE(SUM(size_bytes), 0)
            FROM entries
            GROUP BY namespace
            ORDER BY namespace
            """
        ).fetchall()
        by_namespace = {
            ns: {"entries": int(cnt), "payload_bytes": int(sz)}
            for ns, cnt, sz in by_ns_rows
        }

        db_size_bytes = self.db_path.stat().st_size if self.db_path.exists() else 0
        return {
            "db_path": str(self.db_path),
            "db_size_bytes": int(db_size_bytes),
            "total_entries": int(total_entries),
            "total_payload_bytes": int(total_payload),
            "hits": hits,
            "misses": misses,
            "bypasses": bypasses,
            "writes": writes,
            "hit_rate": round(hit_rate, 4),
            "by_namespace": by_namespace,
        }

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> "SQLiteCache":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()


def cached_http_request(
    url: str,
    *,
    method: str = "GET",
    params: dict[str, Any] | None = None,
    data: bytes | None = None,
    headers: dict[str, str] | None = None,
    cache: SQLiteCache | None = None,
    namespace: str = "http",
    cache_key: str | None = None,
    label: str | None = None,
    no_cache: bool = False,
    ttl: float | None = ...,  # type: ignore[assignment]
    timeout: float = 60.0,
    retries: int = 3,
    backoff_base: float = 1.0,
    opener: Callable[..., Any] | None = None,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> tuple[bytes, bool]:
    """Perform an HTTP request with SQLite caching and transient 5xx retries.

    Returns `(body_bytes, from_cache)`.
    """
    method_upper = method.upper()
    full_url = url
    body_bytes = data

    if params:
        encoded_params = urllib.parse.urlencode(
            sorted((k, v) for k, v in params.items() if v is not None),
            doseq=True,
        )
        if method_upper == "GET":
            sep = "&" if "?" in url else "?"
            full_url = f"{url}{sep}{encoded_params}" if encoded_params else url
        elif body_bytes is None:
            body_bytes = encoded_params.encode("utf-8")

    req_headers = {"User-Agent": USER_AGENT}
    if headers:
        req_headers.update(headers)
    if method_upper == "POST" and body_bytes is not None and "Content-Type" not in req_headers:
        req_headers["Content-Type"] = "application/x-www-form-urlencoded; charset=utf-8"

    key = cache_key or make_cache_key(
        namespace,
        method_upper,
        full_url,
        hashlib.sha256(body_bytes).hexdigest() if body_bytes is not None else "",
        req_headers.get("Accept", ""),
    )

    if cache is not None:
        cached = cache.get(key, no_cache=no_cache)
        if cached is not None:
            return cached, True

    open_fn = opener or urllib.request.urlopen
    last_exc: Exception | None = None
    attempts = max(1, int(retries) + 1)

    for attempt in range(attempts):
        req = urllib.request.Request(
            full_url,
            data=body_bytes if method_upper != "GET" else None,
            headers=req_headers,
            method=method_upper,
        )
        try:
            with open_fn(req, timeout=timeout) as resp:
                payload = resp.read()
                content_type = ""
                if hasattr(resp, "headers") and resp.headers is not None:
                    content_type = resp.headers.get("Content-Type", "")
                if cache is not None:
                    cache.set(
                        key,
                        payload,
                        namespace=namespace,
                        label=label or full_url,
                        content_type=content_type or "application/octet-stream",
                        ttl=ttl,
                    )
                return payload, False
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code in TRANSIENT_HTTP_CODES and attempt < attempts - 1:
                sleep_fn(backoff_base * (2**attempt))
                continue
            raise
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_exc = exc
            if attempt < attempts - 1:
                sleep_fn(backoff_base * (2**attempt))
                continue
            raise

    assert last_exc is not None
    raise last_exc
