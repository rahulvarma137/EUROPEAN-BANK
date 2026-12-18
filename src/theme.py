"""Reusable Premium Banking Dark design system for the European Bank dashboard."""
from __future__ import annotations

import streamlit as st

NAVY = "#0B1422"
PANEL = "#142238"
PANEL_SOFT = "#182B43"
GOLD = "#C6A45B"
TEAL = "#45B8A3"
TEXT = "#EAF0F8"
MUTED = "#9EADC1"
BORDER = "rgba(151, 176, 205, 0.20)"


def apply_theme() -> None:
    """Apply the shared responsive visual system once per Streamlit rerun."""
    st.markdown(
        """
        <style>
        :root {
            color-scheme: dark;
            --eb-navy: #0B1422;
            --eb-panel: #142238;
            --eb-panel-soft: #182B43;
            --eb-gold: #C6A45B;
            --eb-teal: #45B8A3;
            --eb-text: #EAF0F8;
            --eb-muted: #9EADC1;
            --eb-border: rgba(151, 176, 205, 0.20);
        }
        .eb-hero {
            position: relative;
            overflow: hidden;
            margin: .15rem 0 1.25rem;
            padding: clamp(1.35rem, 3vw, 2.4rem);
            border: 1px solid rgba(198,164,91,.34);
            border-radius: 20px;
            background:
                radial-gradient(ellipse at 88% 18%, rgba(69,184,163,.18), transparent 34%),
                radial-gradient(ellipse at 8% 100%, rgba(198,164,91,.14), transparent 42%),
                linear-gradient(120deg, rgba(20,34,56,.98), rgba(8,17,29,.96));
            box-shadow: 0 18px 48px rgba(0,0,0,.22);
        }
        .eb-eyebrow {
            color: var(--eb-gold);
            font-size: .69rem;
            font-weight: 700;
            letter-spacing: .19em;
            margin-bottom: .7rem;
        }
        .eb-brand {
            color: var(--eb-text);
            font-size: clamp(1.7rem, 4vw, 2.65rem);
            font-weight: 800;
            letter-spacing: .075em;
            line-height: 1.08;
        }
        .eb-hero-title {
            color: var(--eb-gold);
            font-size: clamp(1.05rem, 2.2vw, 1.5rem);
            font-weight: 600;
            margin-top: .45rem;
        }
        .eb-hero-copy {
            color: var(--eb-muted);
            font-size: .96rem;
            margin-top: .35rem;
        }
        .eb-hero-meta {
            color: var(--eb-text);
            font-size: .75rem;
            letter-spacing: .04em;
            margin-top: 1.15rem;
        }
        .eb-hero-meta span {
            color: var(--eb-muted);
            font-size: .64rem;
            font-weight: 700;
            letter-spacing: .12em;
        }
        .eb-meta-divider { padding: 0 .55rem; color: var(--eb-gold) !important; }
        .stApp {
            background:
                radial-gradient(ellipse at 12% 0%, rgba(37, 70, 102, .42), transparent 42%),
                linear-gradient(145deg, #0B1422 0%, #08111D 58%, #0D1929 100%);
            color: var(--eb-text);
        }
        .block-container {
            max-width: 1500px;
            padding: 1.8rem clamp(.8rem, 2.5vw, 2.2rem) 3rem;
        }
        h1, h2, h3, h4 { color: var(--eb-text) !important; letter-spacing: .01em; }
        p, label, [data-testid="stMarkdownContainer"] { color: var(--eb-text); }
        small, .stCaption, [data-testid="stCaptionContainer"] { color: var(--eb-muted) !important; }
        [data-testid="stMetric"] {
            background: linear-gradient(145deg, rgba(24,43,67,.96), rgba(15,29,47,.96));
            border: 1px solid var(--eb-border);
            border-top: 2px solid rgba(198,164,91,.72);
            border-radius: 14px;
            padding: 15px 16px;
            box-shadow: 0 8px 24px rgba(0,0,0,.14);
        }
        [data-testid="stMetricLabel"] { color: var(--eb-muted) !important; }
        [data-testid="stMetricValue"] { color: var(--eb-text) !important; }
        [data-testid="stExpander"] {
            border: 1px solid var(--eb-border);
            border-radius: 12px;
            background: rgba(20,34,56,.58);
            margin-bottom: 10px;
        }
        div[data-testid="stDataFrame"] {
            border: 1px solid var(--eb-border);
            border-radius: 10px;
            overflow: hidden;
        }
        div[data-testid="stFileUploader"] {
            border: 1px dashed rgba(198,164,91,.48);
            border-radius: 12px;
            padding: .35rem;
            background: rgba(20,34,56,.32);
        }
        button[kind="primary"] {
            background: linear-gradient(110deg, #A98948, #C6A45B);
            color: #101827;
            border: 0;
        }
        a { color: var(--eb-teal) !important; }
        @media (max-width: 900px) {
            .block-container { padding: 1.1rem .9rem 2rem; }
            [data-testid="stMetric"] { padding: 12px; }
        }
        @media (max-width: 600px) {
            .block-container { padding: .8rem .65rem 1.5rem; }
            h1 { font-size: 1.65rem !important; }
            h2 { font-size: 1.3rem !important; }
            [data-testid="stMetricValue"] { font-size: 1.35rem !important; }
        }
        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after {
                animation-duration: .01ms !important;
                animation-iteration-count: 1 !important;
                scroll-behavior: auto !important;
                transition-duration: .01ms !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def apply_plotly_theme(fig):
    """Apply consistent transparent surfaces, typography and grid styling."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT, family="Arial, sans-serif"),
        title_font=dict(color=TEXT, size=17),
        legend_title_font=dict(color=MUTED),
        margin=dict(l=12, r=12, t=58, b=12),
        hoverlabel=dict(
            bgcolor=PANEL,
            bordercolor=BORDER,
            font=dict(color=TEXT),
        ),
    )
    fig.update_xaxes(gridcolor="rgba(151,176,205,.12)", zerolinecolor=BORDER)
    fig.update_yaxes(gridcolor="rgba(151,176,205,.12)", zerolinecolor=BORDER)
    return fig
