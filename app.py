"""Streamlit interfeysi. `python -m streamlit run app.py` ilə başladın."""

from pathlib import Path
from typing import TYPE_CHECKING

import streamlit as st

from src.analyzer import Result, analyze
from src.charts import sentiment_chart, topic_chart
from src.inputs import csv_reviews, filter_reviews
from src.statistics import summarize
from src.ui import header, heading, show_metrics, show_single, show_table

SAMPLE = Path(__file__).parent / "data/sample_reviews.csv"

if TYPE_CHECKING:
    from src.sentiment_analyzer import SentimentModel


@st.cache_resource(show_spinner=False)
def load_model() -> "SentimentModel":
    """Yalnız model sessiyalar arasında paylaşılır."""
    from src.sentiment_analyzer import SentimentModel

    return SentimentModel()


def run_analysis(key: str, source: str, content: str | bytes) -> list[Result]:
    """İlk düymədən sonra dəyişmiş girişi avtomatik emal edir."""
    submitted = st.button(
        "Analyze" if key == "single" else "Rəyləri analiz et",
        type="primary",
        key=f"run_{key}",
        icon=":material/auto_awesome:" if key == "single" else ":material/analytics:",
        width="stretch",
    )
    previous = st.session_state.get(key)
    if submitted:
        st.session_state[f"active_{key}"] = source
    if st.session_state.get(f"active_{key}") != source:
        return []
    if previous and previous[:2] == (source, content):
        results, skipped = previous[2:]
    else:
        st.session_state.pop(key, None)
        if isinstance(content, bytes) and not content:
            st.warning("Dolu CSV faylı seçin.")
            return []
        try:
            if isinstance(content, bytes):
                rows = csv_reviews(content)
            else:
                rows = [content] if key == "single" else content.splitlines()
            valid, skipped = filter_reviews(rows)
        except ValueError as exc:
            st.warning(str(exc))
            return []
        try:
            with st.spinner("Analiz gedir… İlk istifadədə model yüklənir (1,11 GB)."):
                results = analyze(valid, load_model())
        except (OSError, RuntimeError, ImportError, ValueError, TypeError) as exc:
            st.session_state.pop(f"active_{key}", None)
            st.error(
                "Model işə düşmədi. İnterneti, boş yaddaşı və quraşdırmanı yoxlayın."
            )
            with st.expander("Texniki məlumat"):
                st.text(str(exc))
            return []
        if key == "batch":
            st.session_state.pop("only_flagged", None)
            st.session_state.pop("tone_filter", None)
        st.session_state[key] = (source, content, results, skipped)
    if skipped:
        st.info(f"{skipped} boş, mətnsiz və ya 4000 simvoldan uzun sətir ötürüldü.")
    return results


def show_batch(rows: list[Result]) -> None:
    stats = summarize(rows)
    show_metrics(stats)
    with st.container(key="plots"):
        left, right = st.columns(2)
        with left, st.container(key="donut", border=True):
            heading("pie", "Sentiment Distribution")
            st.plotly_chart(
                sentiment_chart(stats),
                theme=None,
                width="stretch",
                config={"displayModeBar": False},
            )
        with right, st.container(key="bars", border=True):
            heading("list", "Topic Distribution")
            st.plotly_chart(
                topic_chart(stats),
                theme=None,
                width="stretch",
                config={"displayModeBar": False},
            )
    if stats.top_topics:
        names = ", ".join(stats.top_topics)
        label = f"Ən çox qeyd olunan mövzu · <b>{names} ({max(stats.mentions.values())} rəy)</b>"
    else:
        label = "Mövzu aşkarlanmadı."
    st.html(
        f'<div class="summary">{label}<span>Bir rəy bir neçə mövzuya aid ola bilər. Mövzu saylarının cəmi rəy sayını keçə bilər.</span></div>'
    )
    show_table(rows)


def try_sample(text: str) -> None:
    """Nümunəni sahəyə köçürür və adi analiz axınını işə salır."""
    st.session_state["review"] = text
    st.session_state["active_single"] = "text"


def single_view() -> None:
    with st.container(key="workspace"):
        entry, result = st.columns(2)
        with entry, st.container(key="entry", border=True):
            heading("chat", "Müştəri rəyi")
            review = st.text_area(
                "Müştəri rəyi",
                height=189,
                max_chars=4000,
                key="review",
                placeholder="Müştəri rəyini buraya yazın…",
                label_visibility="collapsed",
            )
            rows = run_analysis("single", "text", review)
        with result, st.container(key="output", border=True):
            show_single(rows[0] if rows else None)
    with st.container(key="examples"):
        st.html(
            '<div class="examples-title">Nümunə rəylər<span>Analiz etmək üçün birini seçin</span></div>'
        )
        samples = csv_reviews(SAMPLE.read_bytes())
        for col, idx, symbol in zip(
            st.columns(3),
            (0, 2, 1),
            ("shopping_bag", "sell", "local_shipping"),
            strict=True,
        ):
            col.button(
                samples[idx],
                key=f"sample{idx}",
                icon=f":material/{symbol}:",
                on_click=try_sample,
                args=(samples[idx],),
                width="stretch",
            )


def batch_view() -> None:
    with st.container(key="batch_input", border=True):
        source = st.radio(
            "Məlumat mənbəyi",
            ["Siyahı", "CSV faylı", "Demo"],
            horizontal=True,
            label_visibility="collapsed",
        )
        if source == "CSV faylı":
            file = st.file_uploader("UTF-8 CSV · review sütunu", type=["csv"])
            content = file.getvalue() if file else b""
        elif source == "Demo":
            content = SAMPLE.read_bytes()
            st.html(
                f'<div class="filename">Nümunə faylı · <b>{SAMPLE.name}</b> · {len(csv_reviews(content))} rəy</div>'
            )
        else:
            content = st.text_area(
                "Hər sətirdə bir rəy",
                height=110,
                max_chars=2_000_000,
                placeholder="Hər sətrə bir rəy yazın…",
                label_visibility="collapsed",
            )
        if st.session_state.get("active_batch") != source:
            st.session_state.pop("active_batch", None)
            st.session_state.pop("batch", None)
            st.session_state.pop("only_flagged", None)
        rows = run_analysis("batch", source, content)
    if rows:
        show_batch(rows)


def main() -> None:
    st.set_page_config(
        page_title="Smart Feedback Analyzer",
        page_icon=":material/graphic_eq:",
        layout="wide",
    )
    st.html(Path(__file__).with_name("style.css"))
    header()
    single, batch = st.tabs(
        [
            ":material/chat_bubble_outline: Single Review Analysis",
            ":material/layers: Batch Analysis",
        ]
    )
    with single:
        single_view()
    with batch:
        batch_view()


if __name__ == "__main__":
    main()
