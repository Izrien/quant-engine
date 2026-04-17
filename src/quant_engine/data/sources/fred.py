"""FRED (Federal Reserve Economic Data) connector."""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd
import requests

logger = logging.getLogger(__name__)

MACRO_SERIES: list[str] = [
    "DFF",
    "T10Y2Y",
    "DEXUSEU",
    "BAMLH0A0HYM2",
    "VIXCLS",
]

_BASE_URL = "https://api.stlouisfed.org/fred/series/observations"


class FredClient:
    """Thin client for the FRED REST API.

    Args:
        api_key: FRED API key obtained from https://fred.stlouisfed.org/docs/api/api_key.html
    """

    def __init__(self, api_key: str) -> None:
        if not api_key:
            raise ValueError("api_key must be a non-empty string.")
        self._api_key = api_key

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def fetch(self, series_id: str, start: str, end: str) -> pd.DataFrame:
        """Fetch a single FRED series as a time-indexed DataFrame.

        Args:
            series_id: FRED series identifier (e.g. ``"DFF"``).
            start: Observation start date in ``YYYY-MM-DD`` format.
            end: Observation end date in ``YYYY-MM-DD`` format.

        Returns:
            DataFrame with a ``DatetimeIndex`` and a single column named
            *series_id* containing ``float64`` values.

        Raises:
            ValueError: If the API returns a non-200 status or an error payload.
            ConnectionError: If a network-level error occurs.
        """
        params: dict[str, Any] = {
            "series_id": series_id,
            "observation_start": start,
            "observation_end": end,
            "api_key": self._api_key,
            "file_type": "json",
        }
        logger.debug("Fetching FRED series %s (%s → %s)", series_id, start, end)

        try:
            response = requests.get(_BASE_URL, params=params, timeout=30)
        except requests.exceptions.RequestException as exc:
            raise ConnectionError(f"Network error fetching {series_id}: {exc}") from exc

        if response.status_code != 200:
            raise ValueError(
                f"FRED API returned HTTP {response.status_code} for series '{series_id}'."
            )

        payload = response.json()
        if "error_message" in payload:
            raise ValueError(
                f"FRED API error for series '{series_id}': {payload['error_message']}"
            )

        observations: list[dict[str, str]] = payload.get("observations", [])
        if not observations:
            logger.warning("No observations returned for series %s.", series_id)
            return pd.DataFrame(columns=[series_id])

        df = pd.DataFrame(observations)[["date", "value"]].copy()
        df["date"] = pd.to_datetime(df["date"])
        df["value"] = pd.to_numeric(df["value"], errors="coerce")
        df = df.set_index("date").rename(columns={"value": series_id})
        df.index.name = "date"

        logger.info("Fetched %d rows for FRED series %s.", len(df), series_id)
        return df

    def fetch_macro_panel(self, start: str, end: str) -> pd.DataFrame:
        """Fetch all macro series and return a wide forward-filled panel.

        Fetches :data:`MACRO_SERIES`, outer-joins on the date index, and
        forward-fills gaps (e.g. weekends / holidays where some series are
        missing).

        Args:
            start: Panel start date in ``YYYY-MM-DD`` format.
            end: Panel end date in ``YYYY-MM-DD`` format.

        Returns:
            Wide DataFrame with columns ``[DFF, T10Y2Y, DEXUSEU,
            BAMLH0A0HYM2, VIXCLS]`` and a ``DatetimeIndex``.
        """
        frames: list[pd.DataFrame] = []
        for sid in MACRO_SERIES:
            try:
                frames.append(self.fetch(sid, start, end))
            except (ValueError, ConnectionError):
                logger.exception("Failed to fetch series %s; skipping.", sid)

        if not frames:
            return pd.DataFrame(columns=MACRO_SERIES)

        panel = frames[0]
        for frame in frames[1:]:
            panel = panel.join(frame, how="outer")

        panel = panel.sort_index().ffill()
        logger.info("Macro panel shape: %s", panel.shape)
        return panel
