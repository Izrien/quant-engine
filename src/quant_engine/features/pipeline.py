"""Feature engineering pipeline for multi-signal quant engine."""

from __future__ import annotations

import logging
from pathlib import Path  # noqa: F401 — available for callers using pathlib

import numpy as np
import pandas as pd
from pandas import DataFrame

logger = logging.getLogger(__name__)

_OHLCV_COLS = {"open", "high", "low", "close", "volume"}


def _require_close(df: DataFrame) -> None:
    if "close" not in df.columns:
        raise ValueError("DataFrame must contain a 'close' column.")


def _log_returns(close: pd.Series) -> pd.Series:
    return np.log(close / close.shift(1))


def _rolling_zscore(series: pd.Series, window: int) -> pd.Series:
    mu = series.rolling(window, min_periods=window // 2).mean()
    sigma = series.rolling(window, min_periods=window // 2).std()
    return (series - mu) / sigma.replace(0, np.nan)


class FeaturePipeline:
    """Transform raw signal DataFrames into a model-ready feature matrix.

    Args:
        short_window: Lookback for short-term rolling features (default 7).
        long_window: Lookback for long-term rolling features (default 30).
        vol_window: Lookback for realised-volatility estimate (default 14).
        dropna: Drop rows with any NaN after feature construction (default True).
    """

    def __init__(
        self,
        short_window: int = 7,
        long_window: int = 30,
        vol_window: int = 14,
        dropna: bool = True,
    ) -> None:
        self.short_window = short_window
        self.long_window = long_window
        self.vol_window = vol_window
        self.dropna = dropna

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def fit_transform(self, df: DataFrame) -> DataFrame:
        """Compute features and return the feature matrix.

        Args:
            df: Raw signal DataFrame indexed by timestamp. Must contain at
                minimum a ``close`` column. Optional columns — ``open``,
                ``high``, ``low``, ``volume`` — unlock additional features.
                Extra columns (on-chain, macro) are z-scored and included.

        Returns:
            Feature matrix with the same DatetimeIndex as *df* (minus any
            leading NaN rows when ``dropna=True``).
        """
        _require_close(df)
        logger.debug("FeaturePipeline.fit_transform: input shape %s", df.shape)

        features: dict[str, pd.Series] = {}
        close = df["close"].astype(float)

        # --- price-derived features ---
        ret = _log_returns(close)
        features["ret_1"] = ret
        features["ret_short"] = close.pct_change(self.short_window)
        features["ret_long"] = close.pct_change(self.long_window)

        features["rvol"] = (
            ret.rolling(self.vol_window, min_periods=self.vol_window // 2).std()
            * np.sqrt(365)
        )
        features["zscore_short"] = _rolling_zscore(close, self.short_window)
        features["zscore_long"] = _rolling_zscore(close, self.long_window)

        # momentum: ratio of short EMA to long EMA
        ema_s = close.ewm(span=self.short_window, adjust=False).mean()
        ema_l = close.ewm(span=self.long_window, adjust=False).mean()
        features["ema_ratio"] = ema_s / ema_l.replace(0, np.nan) - 1.0

        # --- volume features (if present) ---
        if "volume" in df.columns:
            vol = df["volume"].astype(float)
            features["vol_zscore"] = _rolling_zscore(vol, self.short_window)
            features["vol_log"] = np.log1p(vol)

        # --- high/low range (if present) ---
        if {"high", "low"} <= set(df.columns):
            high = df["high"].astype(float)
            low = df["low"].astype(float)
            rng = (high - low) / close.replace(0, np.nan)
            features["hl_range"] = rng
            features["hl_range_zscore"] = _rolling_zscore(rng, self.short_window)

        # --- extra signal columns (on-chain, macro, etc.) ---
        extra_cols = [c for c in df.columns if c not in _OHLCV_COLS]
        for col in extra_cols:
            series = df[col].astype(float)
            features[f"{col}_zscore"] = _rolling_zscore(series, self.long_window)
            features[f"{col}_ret"] = series.pct_change(self.short_window)

        result = pd.DataFrame(features, index=df.index)

        if self.dropna:
            before = len(result)
            result = result.dropna()
            dropped = before - len(result)
            if dropped:
                logger.debug("Dropped %d leading NaN rows.", dropped)

        logger.info("FeaturePipeline produced shape %s", result.shape)
        return result
