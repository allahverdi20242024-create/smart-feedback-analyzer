"""İnteraktiv Plotly diaqramları ilə cədvəl eyni xülasədən istifadə edir."""

import plotly.graph_objects as go

from src.statistics import Summary

COLORS = {"Positive": "#16B383", "Neutral": "#97A2B7", "Negative": "#F16376"}
LAYOUT = {
    "height": 222,
    "paper_bgcolor": "white",
    "plot_bgcolor": "white",
    "font": {"family": "Segoe UI, Arial, sans-serif", "color": "#343d60", "size": 14},
    "showlegend": False,
    "hoverlabel": {"bgcolor": "white", "font_size": 14},
}


def sentiment_chart(stats: Summary) -> go.Figure:
    """Hər dilim üçün rəng, faiz və rəy sayı göstərir."""
    fig = go.Figure(
        go.Pie(
            labels=list(stats.counts),
            values=list(stats.counts.values()),
            marker={
                "colors": [COLORS[k] for k in stats.counts],
                "line": {"width": 3, "color": "white"},
            },
            hole=0.73,
            sort=False,
            direction="clockwise",
            textinfo="none",
            domain={"x": [0, 0.46], "y": [0.02, 0.98]},
            hovertemplate="%{label} · %{value} rəy (%{percent})<extra></extra>",
        )
    )

    def label(
        x: float, y: float, text: str, size: int, color: str, anchor: str = "center"
    ) -> None:
        fig.add_annotation(
            x=x,
            y=y,
            xref="paper",
            yref="paper",
            xanchor=anchor,
            yanchor="middle",
            text=text,
            showarrow=False,
            font={"size": size, "color": color},
        )

    label(0.23, 0.54, f"<b>{stats.total}</b>", 27, "#1e2341")
    label(0.23, 0.41, "rəy", 13, "#707a94")
    for i, name in enumerate(stats.counts):
        y = 0.72 - i * 0.22
        label(0.50, y, "●", 17, COLORS[name])
        label(0.53, y, name, 13, "#39425e", "left")
        label(1, y, f"<b>{stats.percentages[name]:.1f}%</b>", 13, "#202647", "right")
    fig.update_layout(**LAYOUT, margin={"l": 0, "r": 0, "t": 0, "b": 0})
    return fig


def topic_chart(stats: Summary) -> go.Figure:
    """Hər sütun həmin mövzunu qeyd edən rəy sayıdır."""
    counts = list(stats.mentions.values())
    peak = max(counts) or 1
    fig = go.Figure(
        go.Bar(
            y=list(stats.mentions),
            x=counts,
            orientation="h",
            marker={
                "color": ["#7350EB" if n == peak else "#AC9BF9" for n in counts],
                "cornerradius": 6,
            },
            text=counts,
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{y} · %{x} rəy<extra></extra>",
        )
    )
    fig.update_layout(
        **LAYOUT,
        margin={"l": 0, "r": 18, "t": 8, "b": 8},
        bargap=0.56,
        yaxis={
            "autorange": "reversed",
            "ticksuffix": "   ",
            "automargin": True,
            "fixedrange": True,
        },
        xaxis={
            "range": [0, peak * 1.16],
            "showticklabels": False,
            "showgrid": True,
            "gridcolor": "#EFF0F7",
            "zeroline": False,
            "fixedrange": True,
            "dtick": max(1, round(peak / 4)),
        },
    )
    return fig
