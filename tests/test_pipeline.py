"""Unit tests for FeaturePipeline."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from quant_engine.features import FeaturePipeline


def _synthetic_ohlcv(n: int = 120) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    close = 30_000.0 * np.exp(np.cumsum(rng.normal(0, 0.01, n)))
    high = close * (1 + rng.uniform(0, 0.01, n))
    low = close * (1 - rng.uniform(0, 0.01, n))
    open_ = close * (1 + rng.normal(0, 0.005, n))
    volume = rng.uniform(1e8, 1e9, n)
    idx = pd.date_range("2024-01-01", periods=n, freq="D")
    return pd.DataFrame(
        {"open": open_, "high": high, "low": low, "close": close, "volume": volume},
        index=idx,
    )


class TestFeaturePipeline:
    def test_basic_output_shape(self) -> None:
        df = _synthetic_ohlcv(120)
        pipeline = FeaturePipeline()
        features = pipeline.fit_transform(df)
        assert isinstance(features, pd.DataFrame)
        assert len(features) > 0
        assert features.shape[1] >= 8

    def test_no_nans_after_dropna(self) -> None:
        df = _synthetic_ohlcv(120)
        pipeline = FeaturePipeline(dropna=True)
        features = pipeline.fit_transform(df)
        assert not features.isnull().any().any()

    def test_missing_close_raises(self) -> None:
        df = pd.DataFrame({"open": [1.0, 2.0], "volume": [100.0, 200.0]})
        with pytest.raises(ValueError, match="close"):
            FeaturePipeline().fit_transform(df)

    def test_extra_signal_columns_included(self) -> None:
        df = _synthetic_ohlcv(120)
        df["nupl"] = np.random.default_rng(7).uniform(0, 1, len(df))
        features = FeaturePipeline().fit_transform(df)
        assert "nupl_zscore" in features.columns
        assert "nupl_ret" in features.columns

    def test_no_ohlcv_except_close(self) -> None:
        n = 60
        rng = np.random.default_rng(0)
        df = pd.DataFrame(
            {"close": 100.0 * np.exp(np.cumsum(rng.normal(0, 0.01, n)))},
            index=pd.date_range("2024-01-01", periods=n, freq="D"),
        )
        features = FeaturePipeline(short_window=5, long_window=20).fit_transform(df)
        assert "ret_1" in features.columns
        assert len(features) > 0

    def test_index_preserved(self) -> None:
        df = _synthetic_ohlcv(120)
        features = FeaturePipeline().fit_transform(df)
        assert features.index.isin(df.index).all()
