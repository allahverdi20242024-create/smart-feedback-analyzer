"""XLM-R modelləri ilə CPU üzərində üç sinifli proqnoz."""

import os
from threading import Lock

os.environ.setdefault("HF_HUB_DOWNLOAD_TIMEOUT", "120")
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

import torch
from transformers import AutoModelForSequenceClassification, XLMRobertaTokenizer

CARDIFF = "cardiffnlp/twitter-xlm-roberta-base-sentiment"
LOCALDOC = "LocalDoc/sentiment_analysis_azerbaijani"
SELECTED = LOCALDOC
REVISIONS = {
    CARDIFF: "48de035c693d1ae475bcf32c71d5b0f2588c160a",
    LOCALDOC: "8a1fa5334ed7e05b4fae1d2e037fe1dbe2fedcf1",
}
# Hər iki modelin kartındakı sıra. LocalDoc config-də adlar LABEL_0 və s.-dir.
LABELS = ("Negative", "Neutral", "Positive")


class SentimentModel:
    """Çəkiləri bir dəfə yükləyir, mətnləri ikilik qruplarla emal edir."""

    def __init__(self, name: str = SELECTED) -> None:
        revision = REVISIONS[name]
        self._batch_lock = Lock()
        torch.set_num_threads(min(torch.get_num_threads(), 4))
        self.tokenizer = XLMRobertaTokenizer.from_pretrained(name, revision=revision)
        self.model = (
            AutoModelForSequenceClassification.from_pretrained(
                name, revision=revision, use_safetensors=True, trust_remote_code=False
            )
            .cpu()
            .eval()
        )
        if self.model.config.num_labels != len(LABELS):
            raise ValueError("Model üç sentiment sinfi qaytarmalıdır.")

    @torch.inference_mode()
    def predict(self, texts: list[str]) -> list[tuple[str, float]]:
        """Hər mətn üçün ən yüksək softmax balını və uyğun sinfi qaytarır."""
        predictions = []
        for start in range(0, len(texts), 2):
            # Eyni anda yalnız bir kiçik qrup server yaddaşından istifadə edir.
            with self._batch_lock:
                inputs = self.tokenizer(
                    texts[start : start + 2],
                    padding=True,
                    truncation=True,
                    max_length=512,
                    return_tensors="pt",
                )
                probabilities = self.model(**inputs).logits.softmax(dim=-1)
            scores, labels = probabilities.max(dim=-1)
            for idx, score in zip(labels.tolist(), scores.tolist(), strict=True):
                if not 0 <= score <= 1:
                    raise ValueError("Model etibarlı bal qaytarmadı.")
                predictions.append((LABELS[idx], score))
        return predictions
