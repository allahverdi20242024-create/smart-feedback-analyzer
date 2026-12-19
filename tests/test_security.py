"""Sınaqlar model yükləmədən təhlükəsizlik ayarlarını yoxlayır."""

import tomllib
from pathlib import Path
from unittest.mock import patch

import pytest

from src.sentiment_analyzer import REVISIONS, SELECTED, SentimentModel


def test_streamlit_settings():
    root = Path(__file__).resolve().parents[1]
    with (root / ".streamlit/config.toml").open("rb") as handle:
        config = tomllib.load(handle)
    assert config["client"]["showErrorDetails"] == "none"
    assert config["server"]["enableXsrfProtection"] is True
    assert config["server"]["enableCORS"] is True
    assert config["server"]["maxUploadSize"] == 2


def test_model_loading_policy():
    with (
        patch("src.sentiment_analyzer.XLMRobertaTokenizer.from_pretrained"),
        patch(
            "src.sentiment_analyzer.AutoModelForSequenceClassification.from_pretrained"
        ) as load,
    ):
        load.side_effect = OSError("Missing weights")
        with pytest.raises(OSError, match="Missing weights"):
            SentimentModel()
        load.assert_called_once_with(
            SELECTED,
            revision=REVISIONS[SELECTED],
            use_safetensors=True,
            trust_remote_code=False,
        )
