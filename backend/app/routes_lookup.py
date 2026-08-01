"""Best-effort departure/arrival airport enrichment via aviationstack.

aviationstack's free tier is tightly capped (roughly 100 requests/month, and a
documented ~1 request/60s rate limit), so this module is deliberately stingy:
routes are cached indefinitely per callsign for the process lifetime, a hard
monthly budget counter stops calls once exhausted, and a minimum gap is
enforced between actual network calls regardless of how many unresolved
callsigns show up at once. Anything unresolved (unknown callsign, budget
exhausted, upstream error) just comes back as no route -- this is an
enhancement to the core live-position feed, never a dependency of it.
"""

import os
import time
from typing import Optional

import httpx

API_KEY = os.environ.get("AVIATIONSTACK_API_KEY")
MONTHLY_BUDGET = int(os.environ.get("AVIATIONSTACK_MONTHLY_BUDGET", "90"))
BASE_URL = os.environ.get("AVIATIONSTACK_BASE_URL", "https://api.aviationstack.com/v1/flights")

MIN_SECONDS_BETWEEN_CALLS = 60
NEGATIVE_CACHE_SECONDS = 3600

_route_cache: dict = {}  # callsign -> {"route": {"dep_iata", "arr_iata"} | None, "looked_up_at": float}
_last_call_at = 0.0
_budget_month: Optional[str] = None
_budget_used = 0


def _budget_remaining() -> int:
    global _budget_month, _budget_used
    month = time.strftime("%Y-%m", time.gmtime())
    if month != _budget_month:
        _budget_month = month
        _budget_used = 0
    return MONTHLY_BUDGET - _budget_used


def peek(callsign: Optional[str]):
    """Pure cache read, no network, no budget spend. Returns (was_cached, route)."""
    if not callsign or callsign not in _route_cache:
        return False, None
    entry = _route_cache[callsign]
    if entry["route"] is not None or (time.time() - entry["looked_up_at"]) < NEGATIVE_CACHE_SECONDS:
        return True, entry["route"]
    return False, None  # negative cache expired -- treat as not-cached so a retry is allowed


async def lookup_route(callsign: Optional[str]) -> Optional[dict]:
    global _last_call_at, _budget_used

    if not API_KEY or not callsign:
        return None

    was_cached, route = peek(callsign)
    if was_cached:
        return route

    if _budget_remaining() <= 0:
        return None
    if (time.time() - _last_call_at) < MIN_SECONDS_BETWEEN_CALLS:
        return None

    _last_call_at = time.time()
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            resp = await client.get(BASE_URL, params={"access_key": API_KEY, "flight_icao": callsign})
            resp.raise_for_status()
            payload = resp.json()
    except (httpx.HTTPError, ValueError):
        return None  # transient -- don't spend budget or cache, just try again later

    _budget_used += 1
    flights = payload.get("data") or []
    dep = arr = None
    if flights:
        flight = flights[0]
        dep = (flight.get("departure") or {}).get("iata")
        arr = (flight.get("arrival") or {}).get("iata")
    route = {"dep_iata": dep, "arr_iata": arr} if (dep or arr) else None
    _route_cache[callsign] = {"route": route, "looked_up_at": time.time()}
    return route
