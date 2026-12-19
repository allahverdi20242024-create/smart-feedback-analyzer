"""Streamlit üçün təqdimat elementləri. Rəy mətnləri HTML-ə çevrilərkən qorunur."""

from base64 import b64encode
from html import escape
from pathlib import Path

import streamlit as st

from src.analyzer import Result
from src.statistics import Summary

ICONS = {
    "chat": "chat",
    "chart": "bar_chart",
    "reviews": "forum",
    "Positive": "sentiment_satisfied",
    "Neutral": "sentiment_neutral",
    "Negative": "sentiment_dissatisfied",
    "pie": "donut_large",
    "list": "format_list_bulleted",
    "sheet": "table_rows",
}


def icon(name: str) -> str:
    return (
        f'<span class="symbol" translate="no" aria-hidden="true">{ICONS[name]}</span>'
    )


def heading(name: str, title: str) -> None:
    st.html(f'<h2 class="panel-title">{icon(name)}{title}</h2>')


def header() -> None:
    with st.container(key="masthead", horizontal=True, vertical_alignment="center"):
        st.html(
            '<div class="brand"><span class="mark symbol" translate="no" aria-hidden="true">graphic_eq</span>'
            "<h1>Smart Feedback Analyzer</h1></div>",
            width="content",
        )
        st.html('<span class="local">Onlayn demo</span>', width="content")
        with st.popover("Təlimat", icon=":material/help_outline:"):
            st.markdown("**Tək rəy**")
            st.write("Rəyi yazıb Analyze düyməsinə basın və ya nümunə seçin.")
            st.markdown("**Toplu analiz**")
            st.write(
                "Hər sətrə bir rəy yazın, review sütunlu UTF-8 CSV yükləyin və ya Demo seçin. Bir dəfəyə 500 rəy qəbul edilir."
            )
            st.write(
                "Yoxlama işarəsi mümkün sarkazm və ya aşağı model balını göstərir. Yüksək bal düzgün cavaba zəmanət vermir."
            )
            st.caption(
                "İlk analizdə server modeli yükləyir. Nəticələr cari sessiyada göstərilir."
            )
    st.html(
        '<div class="intro"><h2>Rəy analizi</h2>'
        "<p>Rəylər Streamlit serverində emal olunur. Şəxsi və məxfi məlumat daxil etməyin.</p></div>"
    )


def topics_html(topics: list[str]) -> str:
    return "".join(f'<span class="topic">{escape(t)}</span>' for t in topics) or "—"


def tone_html(tone: str) -> str:
    return f'<span class="badge {tone}">{icon(tone)}{tone}</span>'


def show_single(row: Result | None) -> None:
    heading("chart", "Analiz nəticəsi")
    if row is None:
        path = Path(__file__).resolve().parents[1] / "feedback.svg"
        picture = b64encode(path.read_bytes()).decode()
        st.html(
            '<div class="waiting">'
            f'<img alt="" src="data:image/svg+xml;base64,{picture}">'
            "<strong>Rəyinizi gözləyirik</strong>"
            "<p>Analizdən sonra ton, mövzular və model balı burada görünəcək.</p></div>"
        )
        return
    notice = "Bal ilkin proqnoza aiddir. Yüksək bal da səhv ola bilər."
    if row.reason:
        notice = f"{row.reason} Bal ilkin proqnoza aiddir."
    st.html(
        f'<div class="quoted">{escape(row.review)}</div>'
        '<div class="verdict">'
        f"<div><span>Sentiment</span>{tone_html(row.sentiment)}</div>"
        f"<div><span>Mövzular</span><div>{topics_html(row.topics) if row.topics else 'Aşkarlanmadı'}</div></div>"
        f"<div><span>Model balı · {row.model_sentiment}</span><b>{row.confidence:.2%}</b></div>"
        f'<div class="meter"><i style="width:{row.confidence:.4%}"></i></div></div>'
        f'<div class="note">{escape(notice)}</div>'
    )
    if row.warning:
        st.warning(row.warning)


def show_metrics(stats: Summary) -> None:
    items = [("reviews", "Ümumi rəy", str(stats.total), "")]
    for label, count in stats.counts.items():
        items.append((label, label, f"{stats.percentages[label]:.1f}%", f"{count} rəy"))
    cards = "".join(
        f'<div class="stat {key}"><div class="tile">{icon(key)}</div>'
        f"<div><span>{label}</span><div><b>{value}</b> <small>{count}</small></div></div></div>"
        for key, label, value, count in items
    )
    st.html(f'<div class="metrics">{cards}</div>')


def explanation(row: Result) -> str:
    """Cədvəldə yalnız müdaxilə və ya yoxlama səbəbi varsa göstərir."""
    details = ""
    if row.reason:
        details += f'<div class="decision">{escape(row.reason)}</div>'
    if row.warning:
        details += f'<div class="attention">{escape(row.warning)}</div>'
    return details


def show_table(rows: list[Result]) -> None:
    """Uzun siyahıları səhifələrə ayırır. Filtr yalnız cədvələ tətbiq olunur."""
    with st.container(key="results", border=True):
        flagged = sum(bool(r.warning) for r in rows)
        with st.container(
            key="tablehead", horizontal=True, vertical_alignment="center"
        ):
            heading("sheet", "Rəylər üzrə nəticələr")
            tone = st.selectbox(
                "Sentiment filtri",
                ["Bütün tonlar", "Positive", "Neutral", "Negative"],
                key="tone_filter",
                label_visibility="collapsed",
                width=160,
            )
        only_flagged = flagged > 0 and st.checkbox(
            f"Yalnız yoxlama tələb edən rəylər ({flagged})", key="only_flagged"
        )
        subset = [
            r
            for r in rows
            if (tone == "Bütün tonlar" or r.sentiment == tone)
            and (not only_flagged or r.warning)
        ]
        if not subset:
            st.info("Bu seçimə uyğun rəy yoxdur.")
            return
        size = 12
        pages = (len(subset) + size - 1) // size
        if pages > 1:
            page = st.selectbox(
                "Səhifə", range(1, pages + 1), key=f"page_{tone}_{pages}", width=120
            )
        else:
            page = 1
        body = "".join(
            f"<tr><td>{escape(r.review)}{explanation(r)}</td><td>{tone_html(r.sentiment)}</td>"
            f"<td>{topics_html(r.topics)}</td><td>{r.model_sentiment}</td>"
            f"<td>{r.confidence:.2%}</td></tr>"
            for r in subset[(page - 1) * size : page * size]
        )
        st.html(
            '<div class="data"><table><thead><tr><th>Rəy</th><th>Sentiment</th>'
            "<th>Mövzular</th><th>Model</th><th>Model balı</th></tr></thead>"
            f"<tbody>{body}</tbody></table></div>"
        )
        st.caption(
            "Bal ilkin model proqnozuna aiddir. Qərar dəyişibsə, səbəb rəyin altında göstərilir."
        )
