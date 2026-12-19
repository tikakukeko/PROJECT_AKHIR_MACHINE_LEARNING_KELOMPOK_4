"""Gaya dan komponen tampilan AquaCheck.

Satu tempat untuk CSS dan potongan HTML. Tidak ada warna yang ditulis di app.py;
semua diambil dari token di bawah supaya DESIGN.md dan kode tidak berbeda.

Token (kontras diukur di DESIGN.md):
    navy #0E3A5C, accent #146C94, ink #0B2233, muted #48627A,
    surface #FFFFFF, surface alt #F4F8FB, border #DCEAF3, wave #7FC4DE
"""
import streamlit as st

NAVY = "#0E3A5C"
ACCENT = "#146C94"
INK = "#0B2233"
MUTED = "#48627A"
BORDER = "#DCEAF3"
SURFACE_ALT = "#F4F8FB"
WAVE = "#7FC4DE"

CSS = f"""
<style>
  :root {{
    --navy: {NAVY}; --accent: {ACCENT}; --ink: {INK}; --muted: {MUTED};
    --border: {BORDER}; --alt: {SURFACE_ALT}; --wave: {WAVE};
  }}
  html, body, [class*="css"] {{
    font-family: -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  }}
  .block-container {{ max-width: 1100px; padding: 1.6rem 20px 3rem; }}
  h1, h2, h3, h4 {{ color: var(--ink); letter-spacing: -0.01em; }}

  /* ---------- rel navigasi ---------- */
  [data-testid="stSidebar"] {{
    background: var(--alt); border-right: 1px solid var(--border);
  }}
  [data-testid="stSidebar"] .block-container {{ padding: 1.2rem 14px; }}
  [data-testid="stSidebar"] [role="radiogroup"] {{ gap: 2px; }}
  [data-testid="stSidebar"] label[data-testid="stRadioOption"] {{
    display: flex; align-items: center; width: 100%; min-height: 44px;
    padding: 9px 12px; border-radius: 10px; cursor: pointer;
    transition: background 120ms ease;
  }}
  [data-testid="stSidebar"] label[data-testid="stRadioOption"] p {{
    color: var(--ink); font-size: 15px; margin: 0;
  }}
  /* Buang lingkaran radio bawaan; status aktif dibawa warna latar, bukan titik. */
  [data-testid="stSidebar"] label[data-testid="stRadioOption"] > div > div:first-child {{
    display: none;
  }}
  [data-testid="stSidebar"] label[data-testid="stRadioOption"]:hover {{ background: #E7F1F7; }}
  [data-testid="stSidebar"] label[data-testid="stRadioOption"][data-selected="true"] {{
    background: var(--navy);
  }}
  [data-testid="stSidebar"] label[data-testid="stRadioOption"][data-selected="true"] p {{
    color: #FFFFFF; font-weight: 600;
  }}
  [data-testid="stSidebar"] label[data-testid="stRadioOption"]:focus-within {{
    outline: 3px solid var(--wave); outline-offset: 2px;
  }}

  /* ---------- hero beranda ---------- */
  .aq-hero {{
    position: relative; overflow: hidden; background: var(--navy);
    border-radius: 18px; padding: 34px 30px 58px; color: #FFFFFF;
  }}
  .aq-hero h1 {{ color: #FFFFFF; font-size: 34px; line-height: 1.15; margin: 0 0 10px; }}
  .aq-hero p {{ color: #DCEAF3; font-size: 16px; max-width: 52ch; margin: 0 0 4px; }}
  .aq-hero .aq-tag {{
    display: inline-block; font-size: 12.5px; letter-spacing: .06em;
    text-transform: uppercase; color: #BFE1EC; margin-bottom: 12px;
  }}
  .aq-wave {{ position: absolute; left: 0; bottom: -4px; width: 200%; height: 52px;
    animation: aq-drift 14s linear infinite; }}
  @keyframes aq-drift {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-50%); }} }}

  /* ---------- kepala halaman ---------- */
  .aq-kepala {{ border-bottom: 2px solid var(--wave); padding-bottom: 10px; margin-bottom: 18px; }}
  .aq-kepala h2 {{ font-size: 24px; margin: 0 0 4px; }}
  .aq-kepala p {{ color: var(--muted); font-size: 14.5px; margin: 0; }}

  /* ---------- kartu angka ---------- */
  .aq-stat {{
    background: #FFFFFF; border: 1px solid var(--border); border-radius: 14px;
    padding: 16px 18px; height: 100%;
  }}
  .aq-stat .n {{ font-size: 30px; font-weight: 700; color: var(--navy);
    font-variant-numeric: tabular-nums; line-height: 1.1; }}
  .aq-stat .l {{ font-size: 13.5px; color: var(--ink); margin-top: 4px; font-weight: 600; }}
  .aq-stat .k {{ font-size: 12.5px; color: var(--muted); margin-top: 2px; }}

  /* ---------- panel ---------- */
  .aq-panel {{
    background: var(--alt); border: 1px solid var(--border); border-radius: 14px;
    padding: 16px 18px; margin: 6px 0 18px;
  }}
  .aq-panel h3 {{ font-size: 16px; margin: 0 0 6px; }}
  .aq-panel p {{ color: var(--muted); font-size: 13.5px; margin: 0; }}

  /* ---------- kotak hasil ---------- */
  .aq-hasil {{
    background: #FFFFFF; border: 1px solid var(--border);
    border-left: 6px solid var(--warna, var(--accent));
    border-bottom: 3px solid var(--wave);
    border-radius: 14px; padding: 18px 20px; margin: 10px 0 4px;
  }}
  .aq-hasil .badge {{ font-size: 13px; letter-spacing: .04em; color: var(--muted); }}
  .aq-hasil .judul {{ font-size: 24px; font-weight: 700; color: var(--warna, var(--ink)); margin: 4px 0 6px; }}
  .aq-hasil .ket {{ font-size: 14.5px; color: var(--ink); }}

  /* ---------- kendali ---------- */
  /* Tombol buka rel di ponsel: bawaan Streamlit 28x28, di bawah target sentuh. */
  [data-testid="stExpandSidebarButton"] {{
    width: 44px; height: 44px; display: inline-flex;
    align-items: center; justify-content: center; border-radius: 10px;
  }}
  .stButton > button {{ min-height: 44px; border-radius: 10px; font-weight: 600; }}
  .stButton > button[kind="primary"] {{ background: var(--accent); border-color: var(--accent); }}
  .stButton > button:focus-visible {{ outline: 3px solid var(--wave); outline-offset: 2px; }}
  .stDownloadButton > button {{ min-height: 44px; border-radius: 10px; }}
  .stNumberInput input, .stTextInput input {{ min-height: 44px; border-radius: 10px; }}
  [data-testid="stDataFrame"] {{ border: 1px solid var(--border); border-radius: 12px; }}
  [data-testid="stAlertContainer"] {{ border-radius: 12px; }}
  .stCaption, [data-testid="stCaptionContainer"] {{ color: var(--muted); }}

  /* ---------- ponsel ---------- */
  @media (max-width: 640px) {{
    .block-container {{ padding: 1rem 14px 2.4rem; }}
    .aq-hero {{ padding: 26px 20px 50px; border-radius: 14px; }}
    .aq-hero h1 {{ font-size: 27px; }}
    .aq-hero p {{ font-size: 15px; }}
    .aq-stat .n {{ font-size: 25px; }}
    .aq-hasil .judul {{ font-size: 20px; }}
  }}
  @media (prefers-reduced-motion: reduce) {{
    .aq-wave {{ animation: none; }}
    * {{ transition: none !important; }}
  }}
</style>
"""


WAVE_SVG = ('<svg class="aq-wave" viewBox="0 0 1440 60" preserveAspectRatio="none" '
            'aria-hidden="true" focusable="false">'
            '<path d="M0 34 C 180 8, 360 8, 540 34 C 720 60, 900 60, 1080 34 '
            'C 1260 8, 1380 14, 1440 22 L1440 60 L0 60 Z" fill="#7FC4DE" opacity="0.28"/>'
            '<path d="M0 44 C 200 22, 380 22, 560 44 C 740 66, 920 66, 1100 44 '
            'C 1260 26, 1360 30, 1440 36 L1440 60 L0 60 Z" fill="#BFE1EC" opacity="0.20"/>'
            '</svg>')


def suntik_css():
    st.markdown(CSS, unsafe_allow_html=True)


def _kartu(s):
    return (f'<div class="aq-stat"><div class="n">{s["angka"]}</div>'
            f'<div class="l">{s["label"]}</div><div class="k">{s["ket"]}</div></div>')


def hero(kicker, judul, sub, stats):
    """Hero navy di Beranda, dengan tiga angka nyata dari metrics.json."""
    st.markdown(
        f'<section class="aq-hero">{WAVE_SVG}'
        f'<span class="aq-tag">{kicker}</span>'
        f'<h1>{judul}</h1><p>{sub}</p>'
        f'</section>', unsafe_allow_html=True)
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    kolom = st.columns(len(stats))
    for i, s in enumerate(stats):
        kolom[i].markdown(_kartu(s), unsafe_allow_html=True)


def kepala(judul, sub):
    st.markdown(f'<div class="aq-kepala"><h2>{judul}</h2><p>{sub}</p></div>',
                unsafe_allow_html=True)


def panel(judul, teks=""):
    isi = f'<h3>{judul}</h3>' + (f"<p>{teks}</p>" if teks else "")
    st.markdown(f'<div class="aq-panel">{isi}</div>', unsafe_allow_html=True)


def kotak_hasil(badge, judul, ket, warna=ACCENT):
    st.markdown(
        f'<div class="aq-hasil" style="--warna:{warna}">'
        f'<div class="badge">{badge}</div>'
        f'<div class="judul">{judul}</div>'
        f'<div class="ket">{ket}</div></div>', unsafe_allow_html=True)


def pemisah():
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)