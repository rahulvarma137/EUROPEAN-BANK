"""Reusable Premium Pink Banking design system for the European Bank dashboard."""
from __future__ import annotations

import streamlit as st

# Brand palette
NAVY = "#11101B"
PANEL = "#211827"
PANEL_SOFT = "#302033"
PINK = "#831843"
ROSE = "#F472B6"
PEARL = "#FFF1F7"
TEXT = "#FCE7F3"
MUTED = "#D6B7C7"
BORDER = "rgba(244, 114, 182, 0.22)"

# Backwards-compatible aliases for any existing chart code using the old names.
GOLD = PINK
TEAL = ROSE


def apply_theme() -> None:
    """Apply the shared responsive Premium Pink Banking visual system."""
    st.markdown(
        """
        <style>
        :root {
            color-scheme: dark;
            --eb-navy: #11101B;
            --eb-panel: #211827;
            --eb-panel-soft: #302033;
            --eb-pink: #831843;
            --eb-rose: #F472B6;
            --eb-pearl: #FFF1F7;
            --eb-text: #FCE7F3;
            --eb-muted: #D6B7C7;
            --eb-border: rgba(244, 114, 182, .22);
        }
        .stApp {
            background:
                radial-gradient(ellipse at 8% 2%, rgba(244,114,182,.15), transparent 34%),
                radial-gradient(ellipse at 94% 12%, rgba(131,24,67,.22), transparent 38%),
                linear-gradient(145deg, #11101B 0%, #17111D 52%, #211321 100%);
            color: var(--eb-text);
        }
        .block-container {
            max-width: 1520px;
            padding: 1.8rem clamp(.8rem, 2.5vw, 2.2rem) 3rem;
        }
        /* Institutional bank-style hero with layered architectural depth */
        .eb-hero {
            position: relative;
            isolation: isolate;
            overflow: hidden;
            margin: .15rem 0 1.35rem;
            padding: clamp(1.45rem, 3.2vw, 2.65rem);
            min-height: 205px;
            border: 1px solid rgba(244,114,182,.42);
            border-radius: 22px;
            background:
                radial-gradient(ellipse at 82% 20%, rgba(244,114,182,.27), transparent 31%),
                radial-gradient(ellipse at 12% 105%, rgba(131,24,67,.52), transparent 45%),
                linear-gradient(118deg, rgba(48,23,43,.98), rgba(17,16,27,.98) 68%);
            box-shadow: 0 22px 60px rgba(0,0,0,.36), inset 0 1px 0 rgba(255,255,255,.08);
            transform-style: preserve-3d;
        }
        .eb-hero::before {
            content: "";
            position: absolute;
            z-index: -1;
            right: 5%;
            bottom: -42%;
            width: min(42%, 430px);
            height: 150%;
            opacity: .30;
            transform: perspective(700px) rotateY(-24deg) rotateX(4deg);
            transform-origin: bottom;
            background:
                repeating-linear-gradient(90deg, transparent 0 11%, rgba(255,241,247,.38) 11.25% 11.8%, transparent 12.1% 22%),
                repeating-linear-gradient(0deg, transparent 0 17%, rgba(244,114,182,.24) 17.3% 17.8%, transparent 18.2% 34%),
                linear-gradient(180deg, rgba(244,114,182,.22), rgba(131,24,67,.025));
            border: 1px solid rgba(255,241,247,.2);
            clip-path: polygon(12% 0, 100% 12%, 100% 100%, 0 100%, 0 9%);
            filter: drop-shadow(0 0 22px rgba(244,114,182,.18));
            animation: eb-building-glow 8s ease-in-out infinite alternate;
            pointer-events: none;
        }
        @keyframes eb-building-glow {
            from { opacity: .19; filter: drop-shadow(0 0 12px rgba(244,114,182,.10)); }
            to { opacity: .42; filter: drop-shadow(0 0 30px rgba(244,114,182,.28)); }
        }
        @keyframes eb-orbit { to { transform: rotate(360deg); } }

        /* 3D banking globe placed inside the hero's existing circular frame. */
        .eb-hero-orb {
            position: absolute;
            z-index: 4;
            left: 50%;
            right: auto;
            top: -70%;
            width: 190px;
            height: 190px;
            display: grid;
            transform: translate(-50%, -50%);
            place-items: center;
            pointer-events: none;
            perspective: 700px;
            transform-style: preserve-3d;
        }
        .eb-hero-orb-core {
            position: relative;
            width: 112px;
            height: 112px;
            border-radius: 50%;
            overflow: hidden;
            border: 1px solid rgba(255,225,242,.8);
            background:
                radial-gradient(circle at 31% 25%, rgba(255,241,247,.95) 0 2%, rgba(249,168,212,.75) 5%, transparent 18%),
                radial-gradient(circle at 34% 30%, #F9A8D4 0%, #BE185D 24%, #581337 57%, #17101F 82%);
            box-shadow: inset -18px -12px 28px rgba(0,0,0,.7),
                        inset 9px 7px 20px rgba(255,241,247,.28),
                        0 0 22px rgba(244,114,182,.62),
                        0 0 52px rgba(190,24,93,.32);
            animation: eb-globe-turn 12s linear infinite;
            transform-style: preserve-3d;
        }
        .eb-hero-orb-core::before,
        .eb-hero-orb-core::after {
            content: "";
            position: absolute;
            inset: -8%;
            border: 1px solid rgba(255,241,247,.55);
            border-radius: 50%;
            pointer-events: none;
        }
        .eb-hero-orb-core::before {
            transform: rotateY(62deg) scaleX(.42);
            box-shadow: 0 0 12px rgba(244,114,182,.32);
        }
        .eb-hero-orb-core::after {
            transform: rotateY(-62deg) scaleX(.42);
            border-color: rgba(249,168,212,.48);
        }
        .eb-hero-orb-grid {
            position: absolute;
            inset: 0;
            border-radius: 50%;
            background:
                repeating-linear-gradient(0deg, transparent 0 13px, rgba(255,241,247,.18) 14px, transparent 15px),
                repeating-linear-gradient(90deg, transparent 0 13px, rgba(255,241,247,.2) 14px, transparent 15px);
            mask-image: radial-gradient(circle, #000 48%, transparent 73%);
        }
        .eb-hero-orb-ring {
            position: absolute;
            width: 174px;
            height: 54px;
            border: 1px solid rgba(255,225,242,.78);
            border-radius: 50%;
            box-shadow: 0 0 12px rgba(244,114,182,.46), inset 0 0 10px rgba(244,114,182,.16);
            transform: rotateX(68deg) rotateZ(-22deg);
            animation: eb-globe-ring 8s linear infinite;
        }
        .eb-hero-orb-ring-b {
            width: 160px;
            height: 68px;
            border-color: rgba(249,168,212,.58);
            transform: rotateY(66deg) rotateZ(25deg);
            animation-duration: 11s;
            animation-direction: reverse;
        }
        .eb-hero-orb-light {
            position: absolute;
            width: 8px;
            height: 8px;
            right: 25px;
            top: 43px;
            border-radius: 50%;
            background: #FFF1F7;
            box-shadow: 0 0 8px 3px #F472B6, 0 0 22px 8px rgba(244,114,182,.48);
            animation: eb-globe-spark 2.8s ease-in-out infinite alternate;
        }
        @keyframes eb-globe-turn { to { transform: rotateY(360deg) rotateX(8deg); } }
        @keyframes eb-globe-ring { to { rotate: 360deg; } }
        @keyframes eb-globe-spark { from { opacity: .55; scale: .8; } to { opacity: 1; scale: 1.25; } }
        @media (max-width: 600px) {
            .eb-hero-orb { width: 150px; height: 150px; left: 50%; right: auto; top: -70%; opacity: .98; }
            .eb-hero-orb-core { width: 82px; height: 82px; }
            .eb-hero-orb-ring { width: 142px; height: 44px; }
            .eb-hero-orb-ring-b { width: 132px; height: 54px; }
        }

        .eb-hero { animation: eb-hero-arrive .85s ease-out both; }
        @keyframes eb-hero-arrive {
            from { opacity: .72; transform: translateY(9px) perspective(900px) rotateX(1.5deg); }
            to { opacity: 1; transform: translateY(0) perspective(900px) rotateX(0); }
        }
        .eb-lobby-architecture {
            position: absolute; z-index: 1; left: clamp(.5rem, 4vw, 3rem); right: auto;
            top: 42%; width: min(42%, 430px); height: 58%; min-height: 155px;
            opacity: .82; pointer-events: none; perspective: 850px; transform-style: preserve-3d;
        }
        .eb-lobby-columns {
            position: absolute; inset: 22% 4% 12%; display: flex; align-items: stretch;
            justify-content: space-around; padding: 0 7%;
            border: 1px solid rgba(255,241,247,.25); border-bottom: 5px solid rgba(244,114,182,.48);
            background: linear-gradient(90deg, rgba(244,114,182,.08), rgba(17,16,27,.15), rgba(244,114,182,.08));
            transform: rotateY(-15deg) rotateX(2deg);
            box-shadow: 14px 15px 28px rgba(0,0,0,.23), inset 0 0 24px rgba(244,114,182,.08);
        }
        .eb-lobby-columns i {
            display: block; width: 9%; height: 100%; border: 1px solid rgba(255,241,247,.37);
            border-top: 3px solid rgba(255,241,247,.56);
            background: linear-gradient(90deg, rgba(131,24,67,.5), rgba(244,114,182,.24), rgba(17,16,27,.6));
            box-shadow: 0 0 15px rgba(244,114,182,.13);
        }
        .eb-lobby-pediment {
            position: absolute; left: 0; right: 0; top: 9%; height: 19%;
            clip-path: polygon(50% 0, 100% 100%, 0 100%);
            background: linear-gradient(145deg, rgba(255,241,247,.42), rgba(131,24,67,.38));
            filter: drop-shadow(0 7px 12px rgba(0,0,0,.3));
        }
        .eb-lobby-seal {
            position: absolute; top: 31%; left: 50%; display: grid; place-items: center;
            width: 68px; height: 68px; border: 1px solid rgba(255,241,247,.58); border-radius: 50%;
            color: var(--eb-pearl); background: radial-gradient(circle at 35% 25%, #BE185D, #351126 75%);
            box-shadow: 0 0 0 6px rgba(244,114,182,.07), 0 0 30px rgba(244,114,182,.22);
            transform: translateX(-50%) translateZ(24px);
            animation: eb-seal-glow 4.5s ease-in-out infinite alternate;
        }
        .eb-lobby-seal span { font-size: 1.25rem; font-weight: 900; letter-spacing: .08em; }
        .eb-lobby-seal small { color: #F9A8D4; font-size: .42rem; font-weight: 800; letter-spacing: .12em; }
        .eb-lobby-base {
            position: absolute; bottom: 0; right: 0; color: rgba(255,241,247,.75);
            font-size: .48rem; font-weight: 800; letter-spacing: .13em; text-align: right;
        }
        @keyframes eb-seal-glow {
            from { box-shadow: 0 0 0 5px rgba(244,114,182,.05), 0 0 16px rgba(244,114,182,.12); }
            to { box-shadow: 0 0 0 9px rgba(244,114,182,.04), 0 0 32px rgba(244,114,182,.28); }
        }
        .eb-eyebrow {
            color: var(--eb-rose);
            font-size: .69rem;
            font-weight: 800;
            letter-spacing: .2em;
            margin-bottom: .72rem;
            text-transform: uppercase;
        }
        .eb-brand {
            color: var(--eb-pearl);
            font-size: clamp(1.75rem, 4vw, 2.8rem);
            font-weight: 850;
            letter-spacing: .075em;
            line-height: 1.08;
            text-shadow: 0 3px 24px rgba(244,114,182,.18);
        }
        .eb-hero-title {
            color: var(--eb-rose);
            font-size: clamp(1.05rem, 2.2vw, 1.52rem);
            font-weight: 700;
            margin-top: .48rem;
        }
        .eb-hero-copy {
            color: var(--eb-muted);
            font-size: .96rem;
            margin-top: .4rem;
            max-width: 780px;
        }
        .eb-hero-meta {
            color: var(--eb-text);
            font-size: .75rem;
            letter-spacing: .045em;
            margin-top: 1.2rem;
        }
        .eb-hero-meta span {
            color: var(--eb-rose);
            font-size: .66rem;
            font-weight: 800;
            letter-spacing: .13em;
        }
        .eb-meta-divider { padding: 0 .55rem; color: var(--eb-rose) !important; }

        h1, h2, h3, h4 {
            color: var(--eb-pearl) !important;
            letter-spacing: .012em;
        }
        h1, h2 { text-shadow: 0 2px 18px rgba(244,114,182,.10); }
        p, label, [data-testid="stMarkdownContainer"] { color: var(--eb-text); }
        small, .stCaption, [data-testid="stCaptionContainer"] { color: var(--eb-muted) !important; }
        .eb-terminal-head {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            margin: 1.25rem 0 .65rem;
            padding: .72rem 1rem;
            border: 1px solid rgba(244,114,182,.26);
            border-left: 3px solid var(--eb-rose);
            border-radius: 11px;
            background: linear-gradient(100deg, rgba(131,24,67,.22), rgba(33,24,39,.72));
        }
        .eb-terminal-title {
            color: var(--eb-pearl);
            font-size: .78rem;
            font-weight: 850;
            letter-spacing: .13em;
            text-transform: uppercase;
        }
        .eb-terminal-meta {
            color: var(--eb-rose);
            font-size: .62rem;
            font-weight: 750;
            letter-spacing: .12em;
            text-align: right;
        }
        [data-testid="stMetric"] {
            position: relative;
            overflow: hidden;
            background:
                radial-gradient(circle at 100% 0%, rgba(244,114,182,.13), transparent 43%),
                linear-gradient(145deg, rgba(48,32,51,.98), rgba(28,20,34,.98));
            border: 1px solid var(--eb-border);
            border-top: 2px solid var(--eb-rose);
            border-radius: 16px;
            padding: 16px 17px;
            box-shadow: 0 10px 28px rgba(0,0,0,.22), inset 0 1px 0 rgba(255,255,255,.055);
            background-size: 160% 160%;
            animation: eb-card-breathe 9s ease-in-out infinite alternate;
            transition: transform .24s ease, box-shadow .24s ease, border-color .24s ease;
            transform-style: preserve-3d;
        }
        @keyframes eb-card-breathe {
            from { background-position: 0% 35%; }
            to { background-position: 100% 65%; }
        }
        /* Soft animated rose light behind every KPI card */
        [data-testid="stMetric"]::before {
            content: "";
            position: absolute;
            z-index: 0;
            width: 145px;
            height: 145px;
            right: -48px;
            top: -58px;
            border-radius: 50%;
            pointer-events: none;
            background: radial-gradient(circle, rgba(244,114,182,.42) 0%, rgba(190,24,93,.16) 34%, transparent 72%);
            filter: blur(5px);
            animation: eb-kpi-orb 3.2s ease-in-out infinite alternate;
        }
        [data-testid="stMetric"] > div {
            position: relative;
            z-index: 1;
        }
        @keyframes eb-kpi-orb {
            from { opacity: .42; transform: scale(.82) translate(-5px, 3px); }
            to { opacity: .95; transform: scale(1.18) translate(4px, -3px); }
        }
        @keyframes eb-button-confirm {
            0% { transform: scale(1); box-shadow: 0 0 0 0 rgba(244,114,182,.42); }
            55% { transform: scale(.975); box-shadow: 0 0 0 9px rgba(244,114,182,0); }
            100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(244,114,182,0); }
        }
        button[kind="primary"]:active,
        button[kind="secondary"]:active,
        [data-testid="stDownloadButton"] button:active {
            animation: eb-button-confirm .42s ease-out;
        }
        [data-testid="stDownloadButton"] button {
            border: 1px solid rgba(244,114,182,.42);
            border-radius: 10px;
            background: linear-gradient(115deg, rgba(131,24,67,.78), rgba(48,32,51,.96));
            color: var(--eb-pearl);
            font-weight: 750;
            transition: transform .2s ease, box-shadow .2s ease;
        }
        [data-testid="stDownloadButton"] button:hover {
            transform: translateY(-2px);
            box-shadow: 0 0 18px rgba(244,114,182,.22);
        }
        [data-testid="stMetric"]:hover {
            transform: translateY(-4px) perspective(700px) rotateX(1deg);
            border-color: rgba(244,114,182,.55);
            box-shadow: 0 17px 34px rgba(0,0,0,.3), 0 0 22px rgba(244,114,182,.10);
        }
        [data-testid="stMetricLabel"] { color: var(--eb-rose) !important; font-weight: 650; }
        [data-testid="stMetricValue"] { color: var(--eb-pearl) !important; font-weight: 800; }
        [data-testid="stMetricDelta"] { color: var(--eb-rose) !important; }
        [data-testid="stExpander"] {
            border: 1px solid var(--eb-border);
            border-radius: 13px;
            background: rgba(38,25,42,.72);
            margin-bottom: 10px;
            box-shadow: 0 7px 22px rgba(0,0,0,.12);
        }
        div[data-testid="stDataFrame"] {
            border: 1px solid var(--eb-border);
            border-radius: 11px;
            overflow: hidden;
        }
        div[data-testid="stFileUploader"] {
            border: 1px dashed rgba(244,114,182,.48);
            border-radius: 12px;
            padding: .35rem;
            background: rgba(48,32,51,.32);
        }
        button[kind="primary"] {
            background: linear-gradient(115deg, #831843, #F472B6);
            color: #1B1020;
            border: 1px solid rgba(255,241,247,.24);
            font-weight: 800;
            box-shadow: 0 7px 20px rgba(131,24,67,.25);
            transition: transform .2s ease, box-shadow .2s ease;
        }
        button[kind="primary"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 11px 26px rgba(244,114,182,.22);
        }
        button[kind="secondary"], [data-testid="stBaseButton-secondary"] {
            border-color: rgba(244,114,182,.35);
            color: var(--eb-pearl);
        }
        a { color: var(--eb-rose) !important; }
        /* Remove Streamlit's default black top strip, toolbar and status chrome. */
        [data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        [data-testid="stStatusWidget"],
        #MainMenu,
        footer {
            display: none !important;
            height: 0 !important;
            visibility: hidden !important;
        }
                /* Hide Streamlit's side panel completely; use the in-page bank navigation instead. */
        [data-testid="stSidebar"],
        [data-testid="stSidebarCollapsedControl"],
        [data-testid="stSidebarNav"] {
            display: none !important;
            width: 0 !important;
            min-width: 0 !important;
        }
        [data-testid="stAppViewBlockContainer"] {
            max-width: 100%;
        }
        [data-baseweb="tab-list"] {
            gap: .42rem;
            padding: .38rem;
            border: 1px solid rgba(244,114,182,.2);
            border-radius: 14px;
            background: linear-gradient(100deg, rgba(26,18,31,.96), rgba(48,32,51,.76));
        }
        button[data-baseweb="tab"] {
            color: var(--eb-muted);
            border-radius: 9px;
            padding: .48rem .8rem;
            transition: background .2s ease, color .2s ease, transform .2s ease;
        }
        button[data-baseweb="tab"]:hover { background: rgba(244,114,182,.09); color: var(--eb-pearl); }
        button[data-baseweb="tab"][aria-selected="true"] {
            color: var(--eb-pearl);
            background: linear-gradient(135deg, rgba(190,24,93,.48), rgba(131,24,67,.28));
            border-bottom-color: var(--eb-rose);
            box-shadow: inset 0 0 0 1px rgba(244,114,182,.23), 0 4px 16px rgba(131,24,67,.16);
        }
        [data-testid="stSelectbox"], [data-testid="stSlider"] {
            padding: .55rem .7rem .25rem;
            border: 1px solid rgba(244,114,182,.18);
            border-radius: 12px;
            background: rgba(33,24,39,.58);
        }
        [data-testid="stSelectbox"] label, [data-testid="stSlider"] label {
            color: var(--eb-rose) !important;
            font-weight: 700;
        }
        [data-testid="stSlider"] [data-baseweb="slider"] div[role="slider"] {
            background: var(--eb-rose);
            border-color: var(--eb-rose);
        }
        [data-testid="stPlotlyChart"] {
            box-shadow: 0 10px 28px rgba(0,0,0,.13);
            transition: border-color .2s ease, box-shadow .2s ease;
        }
        [data-testid="stPlotlyChart"]:hover {
            border-color: rgba(244,114,182,.32);
            box-shadow: 0 14px 32px rgba(0,0,0,.2), 0 0 18px rgba(244,114,182,.06);
        }
        .eb-bankbar-main {
            min-height: 92px;
            margin: 0 0 .7rem;
            padding: 1.15rem 1.45rem;
            border-radius: 16px;
            background:
                radial-gradient(ellipse at 86% 40%, rgba(244,114,182,.20), transparent 30%),
                linear-gradient(105deg, rgba(62,25,52,.98), rgba(25,18,32,.98));
            box-shadow: 0 13px 34px rgba(0,0,0,.24), 0 0 24px rgba(244,114,182,.07);
        }
        .eb-bankbar-main .eb-bankbar-brand {
            font-size: clamp(1.35rem, 3vw, 2rem);
            letter-spacing: .16em;
        }
        /* Signature intro: the bank name is written into view with metallic 3D depth. */
        .eb-bankbar-main > div {
            position: relative;
            z-index: 2;
        }
        .eb-bankbar-main .eb-bankbar-brand {
            display: inline-block;
            transform-origin: left center;
            backface-visibility: hidden;
            animation: eb-brand-write 2.35s cubic-bezier(.18,.78,.22,1) both;
            text-shadow: 0 1px 0 rgba(255,255,255,.22), 0 3px 0 rgba(131,24,67,.72),
                         0 6px 14px rgba(0,0,0,.62), 0 0 22px rgba(244,114,182,.32);
        }
        @keyframes eb-brand-write {
            0% {
                opacity: 0;
                clip-path: inset(0 100% 0 0);
                transform: perspective(650px) rotateX(58deg) translateY(10px) translateZ(-28px);
                filter: blur(5px) brightness(1.8);
                letter-spacing: .28em;
            }
            58% {
                opacity: 1;
                clip-path: inset(0 0 0 0);
                transform: perspective(650px) rotateX(-9deg) translateY(-2px) translateZ(10px);
                filter: blur(0) brightness(1.45);
            }
            78% { transform: perspective(650px) rotateX(3deg) translateY(1px) translateZ(3px); }
            100% {
                opacity: 1;
                clip-path: inset(0 0 0 0);
                transform: perspective(650px) rotateX(0) translateY(0) translateZ(0);
                filter: blur(0) brightness(1);
                letter-spacing: .16em;
            }
        }
        /* A thin laser scans the glass header and blinks like a live security beam. */
        .eb-bankbar-main::after {
            content: "";
            position: absolute;
            z-index: 1;
            top: 9%;
            bottom: 9%;
            left: -2%;
            width: 2px;
            border-radius: 50%;
            pointer-events: none;
            background: linear-gradient(180deg, transparent, #FFF1F7 14%, #F472B6 48%, #FFF1F7 84%, transparent);
            box-shadow: 0 0 5px #FFF1F7, 0 0 12px #F472B6, 0 0 25px rgba(244,114,182,.95);
            animation: eb-header-laser 5.2s linear infinite;
        }
        @keyframes eb-header-laser {
            0%, 5% { left: -2%; opacity: 0; }
            8% { opacity: 1; }
            12%, 16%, 20% { opacity: .22; }
            14%, 18%, 24% { opacity: 1; }
            58% { left: 101%; opacity: .95; }
            62%, 100% { left: 101%; opacity: 0; }
        }
        .eb-bankbar-main .eb-bankbar-sub {
            font-size: .72rem;
            margin-top: .35rem;
        }
        .eb-bankbar-main .eb-bankbar-status {
            font-size: .76rem;
            line-height: 1.65;
        }
        [data-testid="stPageLink"] {
            width: 100%;
        }
        [data-testid="stPageLink"] a {
            display: flex;
            align-items: center;
            justify-content: center;
            min-height: 66px;
            width: 100%;
            box-sizing: border-box;
            border: 1px solid rgba(244,114,182,.38);
            border-top: 2px solid #F472B6;
            border-radius: 13px;
            padding: .85rem 1rem;
            background:
                radial-gradient(ellipse at 50% 0%, rgba(244,114,182,.16), transparent 62%),
                linear-gradient(135deg, rgba(57,28,51,.96), rgba(28,20,36,.98));
            box-shadow: 0 8px 22px rgba(0,0,0,.2), inset 0 1px 0 rgba(255,255,255,.05);
            color: #FFF1F7 !important;
            font-size: 1.02rem;
            font-weight: 850;
            letter-spacing: .045em;
            transition: transform .22s ease, box-shadow .22s ease, border-color .22s ease;
        }
        [data-testid="stPageLink"] a:hover {
            border-color: rgba(244,114,182,.78);
            background: linear-gradient(135deg, rgba(131,24,67,.72), rgba(48,32,51,.98));
            box-shadow: 0 12px 28px rgba(0,0,0,.26), 0 0 20px rgba(244,114,182,.16);
            transform: translateY(-3px);
        }
        .eb-period-card {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: .55rem;
            min-height: 66px;
            box-sizing: border-box;
            border: 1px solid rgba(244,114,182,.38);
            border-top: 2px solid #F472B6;
            border-radius: 13px;
            padding: .7rem 1rem;
            background: linear-gradient(135deg, rgba(57,28,51,.96), rgba(28,20,36,.98));
            box-shadow: 0 8px 22px rgba(0,0,0,.2);
        }
        .eb-period-card span {
            color: #F9A8D4;
            font-size: .65rem;
            font-weight: 850;
            letter-spacing: .12em;
        }
        .eb-period-card strong {
            color: #FFF1F7;
            font-size: 1.25rem;
            font-weight: 900;
        }
        /* Three-dimensional rose lighting for the top banking navigation. */
        .eb-bankbar-main {
            position: relative;
            overflow: hidden;
            isolation: isolate;
            transform: perspective(900px) rotateX(.35deg);
            animation: eb-masthead-glow 5.5s ease-in-out infinite alternate;
        }
        .eb-bankbar-main::before {
            content: "";
            position: absolute;
            z-index: -1;
            top: -80%;
            left: -35%;
            width: 38%;
            height: 260%;
            transform: rotate(24deg);
            background: linear-gradient(90deg, transparent, rgba(255,225,242,.12), rgba(244,114,182,.2), transparent);
            animation: eb-light-sweep 8s ease-in-out infinite;
            pointer-events: none;
        }
        @keyframes eb-masthead-glow {
            from { box-shadow: 0 13px 30px rgba(0,0,0,.24), 0 0 14px rgba(244,114,182,.09); }
            to { box-shadow: 0 16px 38px rgba(0,0,0,.3), 0 0 30px rgba(244,114,182,.22); }
        }
        @keyframes eb-light-sweep {
            0%, 18% { left: -38%; opacity: 0; }
            35% { opacity: 1; }
            72%, 100% { left: 115%; opacity: 0; }
        }
        /* Star particles sit precisely in the gaps between Portfolio, Reports and Period. */
        div[data-testid="stHorizontalBlock"]:has(.eb-period-card) {
            position: relative;
            perspective: 1000px;
            isolation: isolate;
        }
        div[data-testid="stHorizontalBlock"]:has(.eb-period-card)::before,
        div[data-testid="stHorizontalBlock"]:has(.eb-period-card)::after {
            position: absolute;
            z-index: 8;
            top: 50%;
            display: block;
            color: #FFD8EE;
            font-size: 1.15rem;
            line-height: 1;
            pointer-events: none;
            text-shadow: 0 0 6px #F472B6, 0 0 15px #EC4899, 0 0 27px rgba(244,114,182,.9);
            animation: eb-gap-star 2.2s ease-in-out infinite;
        }
        div[data-testid="stHorizontalBlock"]:has(.eb-period-card)::before {
            content: "✦";
            left: calc(33.333% - .42rem);
        }
        div[data-testid="stHorizontalBlock"]:has(.eb-period-card)::after {
            content: "✧";
            left: calc(66.666% - .42rem);
            animation-delay: 1.05s;
        }
        @keyframes eb-gap-star {
            0%, 100% { opacity: .28; transform: translateY(-50%) scale(.62) rotate(0deg); }
            48% { opacity: 1; transform: translateY(-58%) scale(1.32) rotate(28deg); }
        }
        [data-testid="stPageLink"] a,
        .eb-period-card {
            position: relative;
            overflow: hidden;
            isolation: isolate;
            transform-style: preserve-3d;
            transition: transform .28s ease, box-shadow .28s ease, border-color .28s ease;
            animation: eb-nav-card-breathe 4.8s ease-in-out infinite alternate;
        }
        [data-testid="stPageLink"] a::before,
        .eb-period-card::before {
            content: "";
            position: absolute;
            z-index: -1;
            inset: -70% -35%;
            background: linear-gradient(112deg, transparent 39%, rgba(255,225,242,.13) 48%, rgba(244,114,182,.2) 51%, transparent 61%);
            transform: translateX(-65%) rotate(8deg);
            animation: eb-card-light-pass 6.5s ease-in-out infinite;
            pointer-events: none;
        }
        [data-testid="stPageLink"] a:hover,
        .eb-period-card:hover {
            transform: translateY(-5px) perspective(700px) rotateX(3deg) scale(1.015);
            border-color: rgba(255,190,225,.9);
            box-shadow: 0 17px 34px rgba(0,0,0,.32), 0 0 27px rgba(244,114,182,.3), inset 0 1px 0 rgba(255,255,255,.15);
        }
        @keyframes eb-nav-card-breathe {
            from { box-shadow: 0 8px 22px rgba(0,0,0,.2), 0 0 8px rgba(244,114,182,.06), inset 0 1px 0 rgba(255,255,255,.04); }
            to { box-shadow: 0 10px 26px rgba(0,0,0,.24), 0 0 18px rgba(244,114,182,.16), inset 0 1px 0 rgba(255,255,255,.08); }
        }
        @keyframes eb-card-light-pass {
            0%, 24% { transform: translateX(-70%) rotate(8deg); opacity: 0; }
            42% { opacity: 1; }
            70%, 100% { transform: translateX(70%) rotate(8deg); opacity: 0; }
        }
        @media (max-width: 600px) {
            .eb-bankbar-main {
                min-height: 78px;
                padding: .9rem .85rem;
            }
            .eb-bankbar-main .eb-bankbar-brand { font-size: 1.12rem; }
            .eb-bankbar-main .eb-bankbar-sub { font-size: .52rem; letter-spacing: .1em; }
            .eb-bankbar-main .eb-bankbar-status { font-size: .55rem; }
            [data-testid="stPageLink"] a {
                min-height: 58px;
                padding: .6rem .35rem;
                font-size: .78rem;
            }
            .eb-period-card {
                min-height: 58px;
                flex-direction: column;
                gap: .1rem;
                padding: .4rem .2rem;
            }
            .eb-period-card span { font-size: .48rem; }
            .eb-period-card strong { font-size: .95rem; }
        }
        .eb-bankbar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            margin: 0 0 1rem;
            padding: .8rem 1.1rem;
            border: 1px solid rgba(244,114,182,.24);
            border-radius: 13px;
            background: linear-gradient(100deg, rgba(48,32,51,.94), rgba(25,18,31,.94));
            box-shadow: 0 8px 24px rgba(0,0,0,.18), inset 0 1px 0 rgba(255,255,255,.045);
        }
        .eb-bankbar-brand {
            color: var(--eb-pearl);
            font-size: .88rem;
            font-weight: 850;
            letter-spacing: .13em;
        }
        .eb-bankbar-sub {
            color: var(--eb-rose);
            font-size: .61rem;
            font-weight: 750;
            letter-spacing: .16em;
            margin-top: .18rem;
        }
        .eb-bankbar-status {
            color: var(--eb-muted);
            font-size: .68rem;
            letter-spacing: .07em;
            text-align: right;
        }
        .eb-bankbar-status strong { color: var(--eb-rose); font-weight: 800; }
        [data-testid="stPageLink"] a {
            border: 1px solid rgba(244,114,182,.25);
            border-radius: 10px;
            background: rgba(48,32,51,.58);
            padding: .45rem .7rem;
            transition: transform .2s ease, background .2s ease;
        }
        [data-testid="stPageLink"] a:hover {
            background: rgba(244,114,182,.13);
            transform: translateY(-2px);
        }
        [data-testid="stPlotlyChart"] {
            border: 1px solid rgba(244,114,182,.13);
            border-radius: 14px;
            padding: 4px;
            background: rgba(33,24,39,.34);
        }
        .eb-command-head {
            display:flex; align-items:center; justify-content:space-between; gap:1rem;
            margin:1.1rem 0 .75rem; padding:1rem 1.2rem;
            border:1px solid rgba(244,114,182,.34); border-radius:15px;
            border-left:4px solid #F472B6;
            background:radial-gradient(ellipse at 90% 45%,rgba(244,114,182,.18),transparent 34%),
                       linear-gradient(110deg,rgba(55,23,46,.98),rgba(24,17,31,.98));
            box-shadow:0 12px 28px rgba(0,0,0,.22),inset 0 1px 0 rgba(255,255,255,.06);
        }
        .eb-command-head span {display:block;color:#F472B6;font-size:.58rem;font-weight:850;letter-spacing:.16em;}
        .eb-command-head strong {display:block;color:#FFF1F7;font-size:clamp(1.05rem,2.2vw,1.42rem);font-weight:850;margin:.16rem 0;}
        .eb-command-head small {display:block;color:#D6B7C7;font-size:.58rem;font-weight:750;letter-spacing:.12em;}
        .eb-command-seal {
            display:grid;place-items:center;flex:0 0 48px;width:48px;height:48px;
            border:1px solid rgba(255,241,247,.48);border-radius:50%;
            color:#FFF1F7;background:linear-gradient(145deg,#BE185D,#351126);
            box-shadow:0 0 0 5px rgba(244,114,182,.07),0 0 22px rgba(244,114,182,.18);
            font-weight:900;letter-spacing:.08em;
        }
        .eb-command-seal i {color:#F9A8D4;font-size:.48rem;font-style:normal;}
        .eb-country-plaque {
            position: relative;
            display: flex;
            align-items: center;
            gap: 1rem;
            overflow: hidden;
            margin: .35rem 0 1.15rem;
            padding: 1rem 1.15rem;
            border: 1px solid rgba(244,114,182,.38);
            border-left: 4px solid var(--eb-rose);
            border-radius: 15px;
            background:
                radial-gradient(ellipse at 88% 45%, rgba(244,114,182,.20), transparent 32%),
                linear-gradient(112deg, rgba(61,26,51,.96), rgba(24,17,31,.98) 72%);
            box-shadow: 0 13px 32px rgba(0,0,0,.24), inset 0 1px 0 rgba(255,255,255,.07);
            transform-style: preserve-3d;
            animation: eb-plaque-enter .65s ease-out both;
        }
        .eb-country-plaque::after {
            content: "";
            position: absolute;
            right: 7%;
            top: -65%;
            width: 180px;
            height: 220px;
            border: 1px solid rgba(244,114,182,.18);
            border-radius: 50%;
            box-shadow: 0 0 0 18px rgba(244,114,182,.035), 0 0 34px rgba(244,114,182,.13);
            pointer-events: none;
            animation: eb-plaque-orbit 18s linear infinite;
        }
        .eb-country-seal {
            display: grid;
            place-items: center;
            flex: 0 0 54px;
            width: 54px;
            height: 54px;
            border: 1px solid rgba(255,241,247,.55);
            border-radius: 50%;
            color: var(--eb-pearl);
            background: linear-gradient(145deg, #BE185D, #4A1238);
            box-shadow: 0 0 0 5px rgba(244,114,182,.08), 0 7px 20px rgba(0,0,0,.28);
            font-size: .86rem;
            font-weight: 900;
            letter-spacing: .08em;
        }
        .eb-country-copy { min-width: 0; flex: 1; }
        .eb-country-kicker {
            color: var(--eb-rose);
            font-size: .59rem;
            font-weight: 850;
            letter-spacing: .16em;
        }
        .eb-country-name {
            color: var(--eb-pearl);
            font-size: clamp(1.12rem, 2.3vw, 1.52rem);
            font-weight: 850;
            line-height: 1.25;
            margin: .16rem 0;
            text-shadow: 0 2px 18px rgba(244,114,182,.16);
        }
        .eb-country-name span {
            color: #F9A8D4;
            font-size: .78rem;
            font-weight: 600;
            letter-spacing: .025em;
        }
        .eb-country-desc {
            color: var(--eb-muted);
            font-size: .58rem;
            font-weight: 750;
            letter-spacing: .13em;
        }
        .eb-country-live {
            position: relative;
            z-index: 1;
            color: var(--eb-rose);
            font-size: .58rem;
            font-weight: 850;
            letter-spacing: .1em;
            white-space: nowrap;
        }
        .eb-country-live i {
            display: inline-block;
            width: 7px;
            height: 7px;
            margin-right: .35rem;
            border-radius: 50%;
            background: #F472B6;
            box-shadow: 0 0 0 4px rgba(244,114,182,.12), 0 0 12px rgba(244,114,182,.8);
            animation: eb-live-pulse 1.8s ease-in-out infinite;
        }
        @keyframes eb-plaque-enter {
            from { opacity: .55; transform: translateY(7px) perspective(700px) rotateX(2deg); }
            to { opacity: 1; transform: translateY(0) perspective(700px) rotateX(0); }
        }
        @keyframes eb-plaque-orbit { to { transform: rotate(360deg); } }
        @keyframes eb-live-pulse {
            0%, 100% { opacity: .75; box-shadow: 0 0 0 3px rgba(244,114,182,.10), 0 0 8px rgba(244,114,182,.55); }
            50% { opacity: 1; box-shadow: 0 0 0 6px rgba(244,114,182,.05), 0 0 16px rgba(244,114,182,.9); }
        }
        @media (max-width: 900px) {
            .block-container { padding: 1.1rem .9rem 2rem; }
            [data-testid="stMetric"] { padding: 12px; }
            .eb-hero::before { opacity: .17; width: 48%; }
        }
        @media (max-width: 600px) {
            .block-container { padding: .8rem .65rem 1.5rem; }
            .eb-hero { min-height: 170px; }
            .eb-bankbar { align-items: flex-start; padding: .7rem .8rem; }
            .eb-bankbar-status { font-size: .59rem; }
            .eb-terminal-head { align-items: flex-start; flex-direction: column; gap: .25rem; }
            .eb-terminal-meta { text-align: left; }
            .eb-hero::before { width: 58%; right: -8%; opacity: .12; }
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
        
        /* Rotating 3D banking landmark in the Executive Intelligence hero. */
        .eb-hero > :not(.eb-lobby-architecture) {
            position: relative;
            z-index: 2;
        }
        .eb-lobby-architecture {
            z-index: 1;
            right: clamp(1rem, 5vw, 5rem);
            top: 5%;
            width: min(39%, 450px);
            height: 90%;
            min-height: 165px;
            opacity: 1;
            transform: scale(.78);
            transform-origin: center right;
            perspective: 1050px;
            transform-style: preserve-3d;
            filter: drop-shadow(0 8px 20px rgba(244,114,182,.12));
        }
        .eb-lobby-halo {
            position: absolute;
            left: 50%; top: 48%;
            width: 205px; height: 145px;
            transform: translate(-50%,-50%);
            border-radius: 50%;
            background: radial-gradient(ellipse, rgba(244,114,182,.22), rgba(190,24,93,.09) 42%, transparent 72%);
            filter: blur(8px);
            animation: eb-bank-halo 3.8s ease-in-out infinite alternate;
        }
        .eb-lobby-orbit {
            position: absolute;
            left: 50%; top: 48%;
            width: 225px; height: 94px;
            border: 1px solid rgba(255,190,225,.72);
            border-radius: 50%;
            box-shadow: 0 0 10px rgba(244,114,182,.4), inset 0 0 12px rgba(244,114,182,.15);
            transform-style: preserve-3d;
            pointer-events: none;
        }
        .eb-lobby-orbit-a {
            transform: translate(-50%,-50%) rotateX(68deg) rotateZ(-18deg);
            animation: eb-bank-orbit-a 9s linear infinite;
        }
        .eb-lobby-orbit-b {
            width: 190px; height: 112px;
            border-color: rgba(249,168,212,.48);
            transform: translate(-50%,-50%) rotateY(68deg) rotateZ(22deg);
            animation: eb-bank-orbit-b 12s linear infinite;
        }
        .eb-lobby-rotator {
            position: absolute;
            left: 50%; top: 48%;
            width: 220px; height: 150px;
            transform: translate(-50%,-50%);
            transform-style: preserve-3d;
            animation: eb-bank-rotate 14s linear infinite;
        }
        .eb-lobby-dome {
            position: absolute;
            left: 50%; top: 7%;
            width: 142px; height: 118px;
            border: 1px solid rgba(255,225,242,.58);
            border-radius: 50% 50% 17% 17%;
            transform: translateX(-50%) translateZ(2px);
            background:
                repeating-linear-gradient(90deg, transparent 0 13%, rgba(255,241,247,.24) 14% 15%, transparent 16% 25%),
                linear-gradient(110deg, rgba(255,241,247,.2), rgba(190,24,93,.22) 48%, rgba(17,16,27,.78));
            box-shadow: inset 0 0 24px rgba(244,114,182,.24), 0 0 24px rgba(244,114,182,.2);
        }
        .eb-lobby-pillars {
            position: absolute;
            left: 50%; top: 18%;
            width: 1px; height: 104px;
            transform-style: preserve-3d;
        }
        .eb-lobby-pillars i {
            position: absolute;
            left: -9px; top: 0;
            display: block;
            width: 18px; height: 104px;
            border: 1px solid rgba(255,225,242,.58);
            border-top: 3px solid rgba(255,241,247,.85);
            background: linear-gradient(90deg, rgba(131,24,67,.78), rgba(244,114,182,.55), rgba(17,16,27,.72));
            box-shadow: 0 0 13px rgba(244,114,182,.24), inset 0 0 9px rgba(255,241,247,.12);
            transform-origin: center center;
        }
        .eb-lobby-pillars i:nth-child(1) { transform: rotateY(0deg) translateZ(72px); }
        .eb-lobby-pillars i:nth-child(2) { transform: rotateY(45deg) translateZ(72px); }
        .eb-lobby-pillars i:nth-child(3) { transform: rotateY(90deg) translateZ(72px); }
        .eb-lobby-pillars i:nth-child(4) { transform: rotateY(135deg) translateZ(72px); }
        .eb-lobby-pillars i:nth-child(5) { transform: rotateY(180deg) translateZ(72px); }
        .eb-lobby-pillars i:nth-child(6) { transform: rotateY(225deg) translateZ(72px); }
        .eb-lobby-pillars i:nth-child(7) { transform: rotateY(270deg) translateZ(72px); }
        .eb-lobby-pillars i:nth-child(8) { transform: rotateY(315deg) translateZ(72px); }
        .eb-lobby-ring {
            position: absolute;
            left: 50%;
            width: 172px; height: 30px;
            border: 2px solid rgba(255,190,225,.72);
            border-radius: 50%;
            box-shadow: 0 0 14px rgba(244,114,182,.36);
            transform: translateX(-50%) translateZ(4px);
        }
        .eb-lobby-ring-top { top: 15%; }
        .eb-lobby-ring-bottom { top: 78%; width: 202px; height: 36px; border-color: rgba(244,114,182,.48); }
        .eb-lobby-seal {
            z-index: 3;
            top: 34%; left: 50%;
            width: 66px; height: 66px;
            transform: translateX(-50%) translateZ(70px);
            background: radial-gradient(circle at 32% 25%, #F472B6, #9D174D 48%, #24101F 82%);
            box-shadow: 0 0 0 6px rgba(244,114,182,.12), 0 0 28px rgba(244,114,182,.72), inset 0 2px 8px rgba(255,255,255,.3);
            animation: eb-seal-glow 2.8s ease-in-out infinite alternate;
        }
        .eb-lobby-seal small { font-size: .36rem; }
        .eb-lobby-base { z-index: 4; bottom: 0; }
        @keyframes eb-bank-rotate { from { transform: translate(-50%,-50%) rotateY(0deg); } to { transform: translate(-50%,-50%) rotateY(360deg); } }
        @keyframes eb-bank-orbit-a { from { rotate: 0deg; } to { rotate: 360deg; } }
        @keyframes eb-bank-orbit-b { from { rotate: 360deg; } to { rotate: 0deg; } }
        @keyframes eb-bank-halo { from { opacity: .55; scale: .88; } to { opacity: 1; scale: 1.12; } }
        /* Bright, clearly centered star lights in both navigation gaps. */
        div[data-testid="stHorizontalBlock"]:has(.eb-period-card)::before,
        div[data-testid="stHorizontalBlock"]:has(.eb-period-card)::after {
            top: 50%;
            font-size: 1.45rem;
            color: #FFF1F7;
            filter: drop-shadow(0 0 5px #FFF1F7);
            text-shadow: 0 0 7px #FFF1F7, 0 0 16px #F472B6, 0 0 30px #EC4899, 0 0 42px rgba(244,114,182,.95);
        }
        div[data-testid="stHorizontalBlock"]:has(.eb-period-card)::before {
            left: calc(33.333% - .45rem);
        }
        div[data-testid="stHorizontalBlock"]:has(.eb-period-card)::after {
            left: calc(66.666% - .45rem);
        }
        @media (max-width: 700px) {
            .eb-lobby-architecture {
                right: -1.4rem;
                width: 48%;
                opacity: .72;
                transform: scale(.64);
                transform-origin: center right;
            }
            .eb-hero > :not(.eb-lobby-architecture) { max-width: 72%; }
            .eb-lobby-base { font-size: .38rem; }
        }

                /* Explicit rotating EB seal: spin the logo itself inside the fixed orbital rings. */
        .eb-lobby-seal {
            transform-origin: 50% 50%;
            animation: eb-seal-spin 8s linear infinite, eb-seal-glow 2.8s ease-in-out infinite alternate !important;
            backface-visibility: visible;
        }
        @keyframes eb-seal-spin {
            from { transform: translateX(-50%) translateZ(70px) rotateY(0deg); }
            to   { transform: translateX(-50%) translateZ(70px) rotateY(360deg); }
        }
        /* Stars are real middle columns, not pseudo-elements positioned on the row. */
        div[data-testid="stHorizontalBlock"]:has(.eb-nav-star)::before,
        div[data-testid="stHorizontalBlock"]:has(.eb-nav-star)::after { content: none !important; display: none !important; }
        .eb-nav-star {
            display: flex;
            align-items: center;
            justify-content: center;
            min-height: 66px;
            width: 100%;
            color: #FFF1F7;
            font-size: clamp(1.15rem, 2vw, 1.55rem);
            line-height: 1;
            text-shadow: 0 0 5px #FFF1F7, 0 0 12px #F472B6, 0 0 24px #EC4899, 0 0 38px rgba(244,114,182,.95);
            filter: drop-shadow(0 0 8px rgba(244,114,182,.95));
            animation: eb-nav-star-pulse 1.8s ease-in-out infinite;
            pointer-events: none;
        }
        div[data-testid="stHorizontalBlock"]:has(.eb-nav-star) [data-testid="column"]:nth-child(4) .eb-nav-star {
            animation-delay: .9s;
        }
        @keyframes eb-nav-star-pulse {
            0%, 100% { opacity: .45; transform: scale(.72) rotate(0deg); }
            50% { opacity: 1; transform: scale(1.28) rotate(22deg); }
        }
        @media (max-width: 600px) {
            .eb-nav-star { min-height: 58px; font-size: 1rem; }
        }

        /* Unified rose-lit banking panels: banners, section headers and bordered layouts. */
        .eb-bankbar, .eb-bankbar-main, .eb-terminal-head,
        .eb-command-head, .eb-country-plaque, .eb-period-card {
            position: relative;
            isolation: isolate;
            overflow: hidden;
            border: 1px solid rgba(244,114,182,.48) !important;
            box-shadow: 0 12px 32px rgba(0,0,0,.25), 0 0 0 1px rgba(244,114,182,.08),
                        0 0 22px rgba(244,114,182,.13), inset 0 1px 0 rgba(255,255,255,.10) !important;
            background-size: 180% 180%;
            animation: eb-panel-light-flow 8s ease-in-out infinite alternate;
        }
        .eb-hero {
            border-radius: 22px;
            box-shadow: 0 20px 48px rgba(0,0,0,.34), 0 0 28px rgba(244,114,182,.18),
                        inset 0 1px 0 rgba(255,255,255,.12) !important;
        }
        .eb-bankbar, .eb-bankbar-main { border-radius: 16px; }
        .eb-terminal-head, .eb-command-head, .eb-country-plaque, .eb-period-card { border-radius: 13px; }
        .eb-bankbar::after, .eb-bankbar-main::after,
        .eb-terminal-head::after, .eb-command-head::after,
        .eb-country-plaque::after, .eb-period-card::after {
            content: "";
            position: absolute;
            z-index: -1;
            width: 190px;
            height: 150px;
            right: -58px;
            top: -78px;
            border-radius: 50%;
            pointer-events: none;
            background: radial-gradient(circle, rgba(255,190,225,.30) 0%, rgba(244,114,182,.18) 34%, transparent 72%);
            filter: blur(8px);
            animation: eb-banner-orb 3.6s ease-in-out infinite alternate;
        }
        .eb-hero > *, .eb-bankbar > *, .eb-bankbar-main > *,
        .eb-terminal-head > *, .eb-command-head > *,
        .eb-country-plaque > *, .eb-period-card > * {
            position: relative;
            z-index: 1;
        }
        @keyframes eb-panel-light-flow {
            0% { background-position: 0% 45%; filter: brightness(.98); }
            100% { background-position: 100% 55%; filter: brightness(1.08); }
        }
        @keyframes eb-banner-orb {
            from { opacity: .42; transform: scale(.82) translate(-4px, 2px); }
            to { opacity: .98; transform: scale(1.18) translate(5px, -3px); }
        }
        /* KPI-style rose frame for Streamlit bordered layout containers. */
        [data-testid="stVerticalBlockBorderWrapper"] {
            border: 1px solid rgba(244,114,182,.34) !important;
            border-radius: 15px !important;
            background: radial-gradient(ellipse at 100% 0%, rgba(244,114,182,.10), transparent 42%),
                        linear-gradient(145deg, rgba(48,32,51,.52), rgba(28,20,34,.58)) !important;
            box-shadow: 0 9px 24px rgba(0,0,0,.18), inset 0 1px 0 rgba(255,255,255,.055) !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"]:hover {
            border-color: rgba(244,114,182,.58) !important;
            box-shadow: 0 13px 30px rgba(0,0,0,.24), 0 0 18px rgba(244,114,182,.10) !important;
        }
        @media (prefers-reduced-motion: reduce) {
            .eb-bankbar, .eb-bankbar-main, .eb-terminal-head,
            .eb-command-head, .eb-country-plaque, .eb-period-card,
            .eb-bankbar::after, .eb-bankbar-main::after,
            .eb-terminal-head::after, .eb-command-head::after,
            .eb-country-plaque::after, .eb-period-card::after {
                animation: none !important;
            }
        }

        /* Executive Intelligence hero: balanced two-zone banking banner. */
        .eb-hero {
            position: relative !important;
            display: flex !important;
            flex-direction: column !important;
            align-items: flex-end !important;
            justify-content: center !important;
            gap: .16rem !important;
            min-height: 176px !important;
            padding: 1.25rem 2rem 1.25rem 42% !important;
            margin: .15rem 0 1rem !important;
            border-radius: 20px !important;
            overflow: hidden !important;
            text-align: center !important;
            background:
                radial-gradient(ellipse at 18% 50%, rgba(244,114,182,.16), transparent 32%),
                radial-gradient(ellipse at 92% 15%, rgba(131,24,67,.28), transparent 42%),
                linear-gradient(112deg, #211321 0%, #17111D 54%, #11101B 100%) !important;
            border: 1px solid rgba(244,114,182,.42) !important;
            box-shadow: 0 16px 38px rgba(0,0,0,.32), inset 0 1px 0 rgba(255,255,255,.10) !important;
            animation: none !important;
        }
        .eb-hero::before {
            right: 1.5% !important;
            bottom: -55% !important;
            width: 30% !important;
            height: 165% !important;
            opacity: .14 !important;
            pointer-events: none !important;
        }
        .eb-hero > .eb-eyebrow,
        .eb-hero > .eb-brand,
        .eb-hero > .eb-hero-title,
        .eb-hero > .eb-hero-copy,
        .eb-hero > .eb-hero-meta {
            position: relative !important;
            z-index: 5 !important;
            display: block !important;
            width: 100% !important;
            max-width: 100% !important;
            align-self: flex-end !important;
            margin-left: 0 !important;
            margin-right: 0 !important;
            text-align: center !important;
        }
        .eb-hero > .eb-eyebrow {
            margin-bottom: .28rem !important;
            color: #F9A8D4 !important;
            font-size: .60rem !important;
            letter-spacing: .17em !important;
        }
        .eb-hero > .eb-brand {
            color: #FFF1F7 !important;
            font-size: clamp(1.55rem, 3vw, 2.35rem) !important;
            line-height: 1.05 !important;
            letter-spacing: .09em !important;
            text-shadow: 0 0 22px rgba(244,114,182,.22) !important;
        }
        .eb-hero > .eb-hero-title {
            margin-top: .28rem !important;
            color: #F472B6 !important;
            font-size: clamp(1rem, 1.9vw, 1.32rem) !important;
            font-weight: 750 !important;
        }
        .eb-hero > .eb-hero-copy {
            margin-top: .18rem !important;
            color: #E8C8D9 !important;
            font-size: .78rem !important;
        }
        .eb-hero > .eb-hero-meta {
            display: flex !important;
            flex-wrap: wrap !important;
            justify-content: center !important;
            gap: .18rem .38rem !important;
            margin-top: .48rem !important;
            color: #FCE7F3 !important;
            font-size: .59rem !important;
            line-height: 1.45 !important;
        }
        /* Keep the 3D bank landmark and rotating EB seal together in the left zone. */
        .eb-hero .eb-lobby-architecture {
            position: absolute !important;
            z-index: 2 !important;
            left: 0 !important;
            right: auto !important;
            top: 0 !important;
            bottom: 0 !important;
            width: 40% !important;
            height: 100% !important;
            min-height: 0 !important;
            opacity: .98 !important;
            transform: none !important;
            transform-origin: center center !important;
            overflow: visible !important;
            pointer-events: none !important;
        }
        .eb-hero .eb-hero-orb {
            left: 50% !important;
            right: auto !important;
            top: 50% !important;
            transform: translate(-50%, -50%) scale(.82) !important;
        }
        .eb-hero .eb-lobby-rotator {
            transform-origin: 50% 50% !important;
        }
        @media (max-width: 700px) {
            .eb-hero {
                min-height: 150px !important;
                padding: .9rem .8rem .9rem 37% !important;
                border-radius: 15px !important;
            }
            .eb-hero .eb-lobby-architecture {
                left: -2% !important;
                width: 39% !important;
                opacity: .9 !important;
            }
            .eb-hero .eb-hero-orb {
                transform: translate(-50%, -50%) scale(.64) !important;
            }
            .eb-hero > .eb-eyebrow {
                font-size: .43rem !important;
                letter-spacing: .09em !important;
                line-height: 1.35 !important;
            }
            .eb-hero > .eb-brand {
                font-size: clamp(1.05rem, 4.6vw, 1.5rem) !important;
                letter-spacing: .045em !important;
            }
            .eb-hero > .eb-hero-title {
                font-size: .88rem !important;
            }
            .eb-hero > .eb-hero-copy {
                font-size: .58rem !important;
                line-height: 1.35 !important;
            }
            .eb-hero > .eb-hero-meta {
                margin-top: .3rem !important;
                font-size: .43rem !important;
                gap: .1rem .2rem !important;
            }
            .eb-hero .eb-lobby-base { font-size: .32rem !important; }
        }
        @media (prefers-reduced-motion: reduce) {
            .eb-hero, .eb-hero .eb-lobby-rotator,
            .eb-hero .eb-lobby-orbit { animation: none !important; }
        }

        /* Performance pass: keep the 3D bank landmark, remove costly ambient panel animations. */
        .eb-bankbar, .eb-bankbar-main, .eb-terminal-head,
        .eb-command-head, .eb-country-plaque, .eb-period-card {
            animation: none !important;
            background-size: 100% 100% !important;
        }
        .eb-bankbar::after, .eb-bankbar-main::after,
        .eb-terminal-head::after, .eb-command-head::after,
        .eb-country-plaque::after, .eb-period-card::after,
        [data-testid="stMetric"]::before {
            animation: none !important;
            filter: none !important;
            opacity: .62 !important;
            transform: none !important;
        }
        .eb-nav-star {
            animation: none !important;
            filter: drop-shadow(0 0 5px rgba(244,114,182,.55)) !important;
        }
        /* The rotating 3D architecture and EB seal remain animated. */
        /* Mobile layout safety: wrap column grids, keep charts/tables inside the viewport. */
        @media (max-width: 640px) {
            .block-container {
                padding: .75rem .65rem 2rem !important;
            }
            div[data-testid="stHorizontalBlock"] {
                flex-wrap: wrap !important;
                gap: .6rem !important;
            }
            div[data-testid="stHorizontalBlock"] > [data-testid="column"] {
                flex: 1 1 calc(50% - .6rem) !important;
                width: auto !important;
                min-width: min(100%, 145px) !important;
            }
            [data-testid="stDataFrame"],
            [data-testid="stTable"] {
                max-width: 100% !important;
                overflow-x: auto !important;
            }
            [data-testid="stPlotlyChart"],
            .js-plotly-plot,
            .plot-container {
                width: 100% !important;
                max-width: 100% !important;
                min-width: 0 !important;
            }
            .eb-terminal-head {
                align-items: flex-start !important;
                flex-direction: column !important;
                gap: .35rem !important;
            }
            .eb-terminal-meta {
                text-align: left !important;
                overflow-wrap: anywhere !important;
            }
            .eb-hero {
                min-height: 132px !important;
                padding: .9rem .75rem !important;
                text-align: center !important;
            }
            .eb-hero > .eb-eyebrow,
            .eb-hero > .eb-brand,
            .eb-hero > .eb-hero-title,
            .eb-hero > .eb-hero-copy,
            .eb-hero > .eb-hero-meta {
                max-width: 100% !important;
                width: 100% !important;
                align-self: center !important;
                overflow-wrap: anywhere !important;
            }
            .eb-hero .eb-lobby-architecture {
                opacity: .16 !important;
                width: 42% !important;
            }
            .eb-hero .eb-hero-orb {
                opacity: .28 !important;
            }
            [data-testid="stFileUploader"] {
                padding: .2rem !important;
            }
        }
        @media (max-width: 380px) {
            div[data-testid="stHorizontalBlock"] > [data-testid="column"] {
                flex-basis: 100% !important;
                min-width: 100% !important;
            }
            .eb-hero > .eb-brand {
                font-size: 1.12rem !important;
            }
        }

</style>
        """,
        unsafe_allow_html=True,
    )


def apply_plotly_theme(fig):
    """Apply the shared pink-on-plum chart styling."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT, family="Arial, sans-serif"),
        title_font=dict(color=ROSE, size=17),
        legend_title_font=dict(color=MUTED),
        margin=dict(l=12, r=12, t=58, b=12),
        colorway=["#F472B6", "#BE185D", "#FDA4AF", "#E879F9", "#FB7185", "#FFF1F7", "#9D174D"],
        hoverlabel=dict(
            bgcolor=PANEL,
            bordercolor=ROSE,
            font=dict(color=TEXT),
        ),
    )
    fig.update_xaxes(gridcolor="rgba(244,114,182,.12)", zerolinecolor=BORDER)
    fig.update_yaxes(gridcolor="rgba(244,114,182,.12)", zerolinecolor=BORDER)
    return fig
