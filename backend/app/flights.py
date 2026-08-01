"""Live nearby-aircraft data for the TV flight-tracker dashboard.

Pulls from airplanes.live (free, no API key, generous rate limit) and normalizes
its response into a stable shape the frontend can rely on. Distance/bearing are
computed server-side from HOME_LAT/HOME_LON so the public API never has to state
exact home coordinates or an aircraft's raw lat/lon. Each aircraft is also
best-effort enriched with departure/arrival airports via routes_lookup, budget
permitting.
"""

import asyncio
import math
import os
import time
from typing import Optional

import httpx

from . import routes_lookup

_home_lat_raw = os.environ.get("HOME_LAT")
_home_lon_raw = os.environ.get("HOME_LON")
HOME_LAT: Optional[float] = float(_home_lat_raw) if _home_lat_raw else None
HOME_LON: Optional[float] = float(_home_lon_raw) if _home_lon_raw else None
RADIUS_NM = float(os.environ.get("FLIGHTS_RADIUS_NM", "25"))

AIRPLANES_LIVE_URL = "https://api.airplanes.live/v2/point/{lat}/{lon}/{radius}"
CACHE_TTL_SECONDS = 15
EARTH_RADIUS_NM = 3440.065
MAX_NEW_ROUTE_LOOKUPS_PER_CYCLE = 1

_cache: dict = {"data": None, "fetched_at": 0.0}
_lock = asyncio.Lock()


class ConfigError(RuntimeError):
    pass


class UpstreamError(RuntimeError):
    pass


def _haversine_nm(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * EARTH_RADIUS_NM * math.asin(math.sqrt(a))


def _bearing_deg(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dlambda = math.radians(lon2 - lon1)
    x = math.sin(dlambda) * math.cos(phi2)
    y = math.cos(phi1) * math.sin(phi2) - math.sin(phi1) * math.cos(phi2) * math.cos(dlambda)
    return (math.degrees(math.atan2(x, y)) + 360) % 360


def _normalize(raw: dict) -> Optional[dict]:
    lat, lon = raw.get("lat"), raw.get("lon")
    if lat is None or lon is None:
        return None
    alt_baro = raw.get("alt_baro")
    on_ground = alt_baro == "ground"
    return {
        "icao24": raw.get("hex"),
        "callsign": (raw.get("flight") or "").strip() or None,
        "aircraft_type": raw.get("t"),
        "altitude_ft": None if on_ground else alt_baro,
        "ground_speed_kt": raw.get("gs"),
        "heading_deg": raw.get("track"),
        "vertical_rate_fpm": raw.get("baro_rate"),
        "on_ground": on_ground,
        "distance_nm": round(_haversine_nm(HOME_LAT, HOME_LON, lat, lon), 1),
        "bearing_deg": round(_bearing_deg(HOME_LAT, HOME_LON, lat, lon)),
    }


async def _attach_routes(aircraft: list) -> None:
    """Best-effort dep/arr airport enrichment, budget-capped -- see routes_lookup."""
    new_lookups = 0
    for a in aircraft:
        callsign = a["callsign"]
        if not callsign:
            a["dep_iata"] = a["arr_iata"] = None
            continue
        was_cached, route = routes_lookup.peek(callsign)
        if not was_cached and new_lookups < MAX_NEW_ROUTE_LOOKUPS_PER_CYCLE:
            route = await routes_lookup.lookup_route(callsign)
            new_lookups += 1
        a["dep_iata"] = route.get("dep_iata") if route else None
        a["arr_iata"] = route.get("arr_iata") if route else None


async def get_nearby_aircraft() -> dict:
    if HOME_LAT is None or HOME_LON is None:
        raise ConfigError("HOME_LAT/HOME_LON not configured")

    async with _lock:
        now = time.monotonic()
        cached = _cache["data"]
        if cached is not None and (now - _cache["fetched_at"]) < CACHE_TTL_SECONDS:
            return cached

        url = AIRPLANES_LIVE_URL.format(lat=HOME_LAT, lon=HOME_LON, radius=RADIUS_NM)
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(url)
                resp.raise_for_status()
                payload = resp.json()
        except (httpx.HTTPError, ValueError) as exc:
            if cached is not None:
                return {**cached, "stale": True}
            raise UpstreamError("airplanes.live request failed") from exc

        aircraft = [a for a in (_normalize(r) for r in payload.get("ac") or []) if a]
        aircraft.sort(key=lambda a: a["distance_nm"])
        await _attach_routes(aircraft)

        result = {
            "aircraft": aircraft,
            "radius_nm": RADIUS_NM,
            "updated_at": time.time(),
            "stale": False,
        }
        _cache["data"] = result
        _cache["fetched_at"] = now
        return result
