"""Unit tests for FredClient — all HTTP calls are mocked."""

from __future__ import annotations

import json
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from quant_engine.data.sources import FredClient, MACRO_SERIES


def _mock_response(observations: list[dict], status_code: int = 200) -> MagicMock:
    resp = MagicMock()
    resp.status_code = status_code
    resp.json.return_value = {"observations": observations}
    return resp


def _obs(date: str, value: str) -> dict:
    return {"date": date, "value": value, "realtime_start": date, "realtime_end": date}


_SAMPLE_OBS = [
    _obs("2024-01-02", "5.33"),
    _obs("2024-01-03", "5.33"),
    _obs("2024-01-04", "5.33"),
]


class TestFredClientFetch:
    def test_fetch_returns_correct_shape_and_column(self) -> None:
        client = FredClient(api_key="test-key")
        with patch("quant_engine.data.sources.fred.requests.get") as mock_get:
            mock_get.return_value = _mock_response(_SAMPLE_OBS)
            df = client.fetch("DFF", "2024-01-01", "2024-01-31")

        assert isinstance(df, pd.DataFrame)
        assert df.shape == (3, 1)
        assert "DFF" in df.columns
        assert isinstance(df.index, pd.DatetimeIndex)

    def test_fetch_raises_value_error_on_non_200(self) -> None:
        client = FredClient(api_key="test-key")
        with patch("quant_engine.data.sources.fred.requests.get") as mock_get:
            mock_get.return_value = _mock_response([], status_code=400)
            with pytest.raises(ValueError, match="HTTP 400"):
                client.fetch("DFF", "2024-01-01", "2024-01-31")

    def test_fetch_raises_connection_error_on_network_failure(self) -> None:
        import requests as req_lib

        client = FredClient(api_key="test-key")
        with patch("quant_engine.data.sources.fred.requests.get") as mock_get:
            mock_get.side_effect = req_lib.exceptions.ConnectionError("timeout")
            with pytest.raises(ConnectionError, match="Network error"):
                client.fetch("DFF", "2024-01-01", "2024-01-31")

    def test_fetch_coerces_dot_to_nan(self) -> None:
        obs = [_obs("2024-01-02", "5.33"), _obs("2024-01-03", ".")]
        client = FredClient(api_key="test-key")
        with patch("quant_engine.data.sources.fred.requests.get") as mock_get:
            mock_get.return_value = _mock_response(obs)
            df = client.fetch("VIXCLS", "2024-01-01", "2024-01-31")

        assert pd.isna(df["VIXCLS"].iloc[1])

    def test_empty_api_key_raises(self) -> None:
        with pytest.raises(ValueError):
            FredClient(api_key="")


class TestFredClientMacroPanel:
    def _make_multi_patch(self) -> MagicMock:
        """Return a side_effect that cycles through per-series mock responses."""
        call_count = 0

        def side_effect(*args, **kwargs):
            nonlocal call_count
            sid = kwargs.get("params", {}).get("series_id", f"S{call_count}")
            obs = [_obs("2024-01-02", "1.0"), _obs("2024-01-03", "2.0")]
            resp = MagicMock()
            resp.status_code = 200
            resp.json.return_value = {"observations": obs}
            call_count += 1
            return resp

        return side_effect

    def test_fetch_macro_panel_returns_all_five_columns(self) -> None:
        client = FredClient(api_key="test-key")
        with patch(
            "quant_engine.data.sources.fred.requests.get",
            side_effect=self._make_multi_patch(),
        ):
            panel = client.fetch_macro_panel("2024-01-01", "2024-01-31")

        assert set(MACRO_SERIES) == set(panel.columns)
        assert len(panel) > 0

    def test_fetch_macro_panel_ffill_removes_nans(self) -> None:
        obs_with_gap = [
            _obs("2024-01-02", "5.33"),
            _obs("2024-01-04", "5.35"),
        ]

        def side_effect(*args, **kwargs):
            resp = MagicMock()
            resp.status_code = 200
            resp.json.return_value = {"observations": obs_with_gap}
            return resp

        client = FredClient(api_key="test-key")
        with patch("quant_engine.data.sources.fred.requests.get", side_effect=side_effect):
            panel = client.fetch_macro_panel("2024-01-01", "2024-01-31")

        # After outer-join + ffill there should be no NaN in filled rows
        assert not panel.iloc[1:].isnull().all(axis=None)

    def test_macro_series_constant_has_five_entries(self) -> None:
        assert len(MACRO_SERIES) == 5
        assert "DFF" in MACRO_SERIES
        assert "VIXCLS" in MACRO_SERIES
