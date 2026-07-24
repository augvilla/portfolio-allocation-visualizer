"""
Portfolio Allocation Visualizer — Streamlit web app (terminal edition)
Enter any number of tickers + quantities (fractional shares supported) and
get a treemap of dollar-value distribution, priced off live quotes.
"""

from datetime import datetime, date, timedelta

import pandas as pd
import streamlit as st
import yfinance as yf
import plotly.graph_objects as go

st.set_page_config(page_title="Portfolio Allocation Visualizer", layout="wide", initial_sidebar_state="collapsed")

# ---------------------------------------------------------------------------
# Terminal styling — jet black, amber/orange monospace, no rounded corners.
# (identical system to the other Villalobos terminal apps)
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600;700&display=swap');

    html, body, [class*="css"]  {
        font-family: 'IBM Plex Mono', 'Consolas', monospace !important;
    }

    .stApp {
        background-color: #000000;
        color: #FF8C00;
    }
    section[data-testid="stSidebar"] { display: none; }
    header[data-testid="stHeader"] { background-color: #000000; }
    div.block-container { padding-top: 1.2rem; max-width: 1400px; }

    h1, h2, h3, h4, h5, h6 { color: #FF8C00 !important; letter-spacing: 0.5px; }
    p, span, label, .stMarkdown, .stCaption { color: #FFB84D !important; }

    .term-subtitle {
        color: #7A5A2E !important;
        font-size: 0.78rem;
        letter-spacing: 1px;
        margin-top: -6px;
        margin-bottom: 10px;
    }

    .term-title {
        color: #FF8C00 !important;
        font-family: 'IBM Plex Mono', monospace;
        font-weight: 700;
        font-size: 2.4rem;
        letter-spacing: 0.5px;
        margin-top: 0.6em;
        margin-bottom: 6px;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border: 1px solid #FF8C00 !important;
        border-radius: 0px !important;
        background-color: #050505 !important;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] > div { border-radius: 0px !important; }

    .term-label {
        color: #FF8C00 !important;
        font-size: 0.7rem;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 2px;
    }

    .stTextInput input {
        background-color: #000000 !important;
        color: #FF8C00 !important;
        border: 1px solid #FF8C00 !important;
        border-radius: 0px !important;
        font-family: 'IBM Plex Mono', monospace !important;
        font-weight: 600;
        font-size: 0.85rem;
        padding: 6px 8px;
        caret-color: #FF8C00;
    }
    .stTextInput input:focus {
        box-shadow: 0 0 0 1px #FF8C00 !important;
        border: 1px solid #FFB84D !important;
    }

    .stDateInput input {
        background-color: #000000 !important;
        color: #FF8C00 !important;
        border: 1px solid #FF8C00 !important;
        border-radius: 0px !important;
        font-family: 'IBM Plex Mono', monospace !important;
        font-weight: 600;
    }
    div[data-baseweb="calendar"] { background-color: #000000 !important; }

    .stButton button {
        background-color: #000000;
        color: #FF8C00;
        border: 1px solid #FF8C00;
        border-radius: 0px;
        font-family: 'IBM Plex Mono', monospace;
        font-weight: 700;
        letter-spacing: 1px;
        width: 100%;
        transition: none;
    }
    .stButton button:hover {
        background-color: #FF8C00;
        color: #000000;
        border: 1px solid #FF8C00;
    }

    div[data-testid="stMetric"] {
        background-color: #050505;
        border: 1px solid #FF8C00;
        padding: 10px 14px;
    }
    div[data-testid="stMetricLabel"] {
        color: #FF8C00 !important;
        font-size: 0.7rem;
        letter-spacing: 1.5px;
        text-transform: uppercase;
    }
    div[data-testid="stMetricValue"] {
        color: #FFFFFF !important;
        font-family: 'IBM Plex Mono', monospace !important;
        font-weight: 700;
    }

    .streamlit-expanderHeader {
        background-color: #050505 !important;
        color: #FF8C00 !important;
        border: 1px solid #FF8C00 !important;
        border-radius: 0px !important;
    }
    div[data-testid="stExpander"] { border: none; }

    div[data-testid="stDataFrame"] { border: 1px solid #FF8C00; }
    div[data-testid="stDataEditor"] { border: 1px solid #FF8C00; }
    table { color: #FF8C00 !important; border-color: #FF8C00 !important; }
    th, td { border-color: #331d00 !important; }

    div[data-testid="stAlert"] {
        background-color: #050505;
        color: #FF8C00;
        border: 1px solid #FF8C00;
        border-radius: 0px;
    }

    .stat-row {
        display: flex;
        gap: 40px;
        flex-wrap: wrap;
        margin: 6px 0 22px 0;
        padding-bottom: 16px;
        border-bottom: 1px solid #2a2a2a;
    }
    .stat-block { display: flex; flex-direction: column; }
    .stat-label {
        color: #7A5A2E !important;
        font-size: 0.62rem;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 3px;
    }
    .stat-value {
        color: #FFFFFF !important;
        font-size: 1.2rem;
        font-weight: 700;
        font-family: 'IBM Plex Mono', monospace;
    }
    .stat-value.accent { color: #FF8C00 !important; }

    .pillar-label-row {
        color: #7A5A2E !important;
        font-size: 0.62rem;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin: 4px 0 6px 0;
    }
    .pillar-row {
        display: flex;
        gap: 26px;
        flex-wrap: wrap;
        margin-bottom: 20px;
    }
    .pillar-block { display: flex; align-items: baseline; gap: 6px; }
    .pillar-name {
        color: #7A5A2E !important;
        font-size: 0.68rem;
        letter-spacing: 0.8px;
        text-transform: uppercase;
    }
    .pillar-score { color: #FF8C00 !important; font-size: 0.92rem; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Access control (identical scheme to the other Villalobos terminal apps)
# ---------------------------------------------------------------------------
DEFAULT_ALLOWED_USERS = {("augustine", "villalobos"), ("david", "villalobos")}

def get_allowed_users() -> set:
    try:
        configured = st.secrets.get("allowed_users", None)
    except Exception:
        configured = None
    if not configured:
        return DEFAULT_ALLOWED_USERS
    return {
        (entry["first_name"].strip().lower(), entry["last_name"].strip().lower())
        for entry in configured
    }


if "authenticated" not in st.session_state:
    st.session_state.authenticated = False


def render_login():
    st.markdown("<br>", unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 1.1, 1])
    with mid:
        with st.container(border=True):
            st.markdown("### RESTRICTED ACCESS")
            st.caption("ENTER YOUR FIRST AND LAST NAME TO CONTINUE")
            with st.form("login_form"):
                first = st.text_input("First name", placeholder="FIRST NAME")
                last = st.text_input("Last name", placeholder="LAST NAME")
                submitted = st.form_submit_button("ACCESS TERMINAL", use_container_width=True)

            if submitted:
                key = (first.strip().lower(), last.strip().lower())
                if key in get_allowed_users() and first.strip() and last.strip():
                    st.session_state.authenticated = True
                    st.rerun()
                else:
                    st.error("ACCESS DENIED — NAME NOT RECOGNIZED.")


if not st.session_state.authenticated:
    st.markdown('<div class="term-title">PORTFOLIO ALLOCATION VISUALIZER</div>', unsafe_allow_html=True)
    st.markdown('<div class="term-subtitle">CREATED BY AUGUSTINE VILLALOBOS</div>', unsafe_allow_html=True)
    render_login()
    st.stop()

# ---------------------------------------------------------------- helpers

GRAY = (150, 150, 150)       # flat / ~0%
GREEN_LIME = (144, 238, 144)  # ~1% up
GREEN_DEEP = (11, 102, 35)    # 15%+ up
RED_PINK = (247, 198, 199)    # ~1% down
RED_DEEP = (178, 34, 34)      # 10%+ down

NEUTRAL_BAND = 0.05  # % change within this band renders as flat gray


def _lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def _rgb_to_hex(rgb):
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def change_to_color(pct) -> str:
    """Red (down) -> gray (flat) -> green (up) gradient, scaled by magnitude."""
    if pct is None:
        return _rgb_to_hex(GRAY)
    if abs(pct) <= NEUTRAL_BAND:
        return _rgb_to_hex(GRAY)
    if pct > 0:
        if pct <= 1:
            t = pct / 1.0
            rgb = _lerp(GRAY, GREEN_LIME, t)
        else:
            t = min((pct - 1) / (15 - 1), 1.0)
            rgb = _lerp(GREEN_LIME, GREEN_DEEP, t)
    else:
        mag = abs(pct)
        if mag <= 1:
            t = mag / 1.0
            rgb = _lerp(GRAY, RED_PINK, t)
        else:
            t = min((mag - 1) / (10 - 1), 1.0)
            rgb = _lerp(RED_PINK, RED_DEEP, t)
    return _rgb_to_hex(rgb)


@st.cache_data(ttl=300, show_spinner=False)
def fetch_price_and_change(ticker: str):
    """Live price + % change vs previous close. When markets are closed,
    lastPrice holds at the last close, so this naturally reflects that
    day's close-to-close move rather than something stale."""
    t = yf.Ticker(ticker)
    price = None
    prev_close = None
    try:
        fi = t.fast_info
        price = fi.get("lastPrice")
        prev_close = fi.get("previousClose")
    except Exception:
        pass

    if not price or not prev_close:
        hist = t.history(period="5d")["Close"].dropna()
        if hist.empty:
            raise ValueError("no price data")
        price = float(hist.iloc[-1])
        prev_close = float(hist.iloc[-2]) if len(hist) > 1 else price

    change_pct = ((price - prev_close) / prev_close * 100) if prev_close else 0.0
    return float(price), float(change_pct)


def normalize_ticker(raw: str) -> str:
    t = raw.strip().upper()
    crypto_aliases = {
        "BTC": "BTC-USD", "ETH": "ETH-USD", "SOL": "SOL-USD",
        "DOGE": "DOGE-USD", "ADA": "ADA-USD", "XRP": "XRP-USD",
    }
    return crypto_aliases.get(t, t)


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_history_series(ticker: str, start, end) -> pd.Series:
    df = yf.download(ticker, start=start, end=end + timedelta(days=1),
                      progress=False, auto_adjust=True)
    if df.empty:
        return pd.Series(dtype=float)
    close = df["Close"]
    if isinstance(close, pd.DataFrame):
        close = close.iloc[:, 0]
    close = close.dropna()
    close = close[close > 0]
    if close.empty:
        return close

    # Guard against corrupted single-day ticks in Yahoo's feed (a known data
    # quality issue) — anything more than 10x above or below this ticker's
    # own median price over the range is almost certainly bad data, not a
    # real move, so drop it and carry the last good price forward instead.
    median = close.median()
    if median > 0:
        plausible = (close > median * 0.1) & (close < median * 10)
        close = close.where(plausible).ffill().bfill()

    return close




# ---------------------------------------------------------------- Header
st.markdown('<div class="term-title">PORTFOLIO ALLOCATION VISUALIZER</div>', unsafe_allow_html=True)
st.markdown('<div class="term-subtitle">CREATED BY AUGUSTINE VILLALOBOS</div>', unsafe_allow_html=True)
st.caption("UNLIMITED TICKERS  |  FRACTIONAL SHARES  |  DOLLAR-VALUE TREEMAP  |  LIVE PRICING VIA YAHOO FINANCE")

# ---------------------------------------------------------------- Top command bar
if "row_ids" not in st.session_state:
    st.session_state.row_ids = [0]
    st.session_state.next_id = 1
    st.session_state["ticker_0"] = "SPY"
    st.session_state["qty_0"] = "5"

default_start = date(date.today().year, 1, 1)  # YTD
default_end = date.today()

with st.container(border=True):
    st.markdown('<div class="term-label">HOLDINGS</div>', unsafe_allow_html=True)

    row_ids = list(st.session_state.row_ids)
    for chunk_start in range(0, len(row_ids), 3):
        chunk = row_ids[chunk_start:chunk_start + 3]
        cols = st.columns(3)
        for col, rid in zip(cols, chunk):
            with col:
                gc1, gc2, gc3 = st.columns([2, 1, 0.5])
                with gc1:
                    st.text_input(f"Ticker {rid}", key=f"ticker_{rid}",
                                  placeholder="TICKER", label_visibility="collapsed")
                with gc2:
                    st.text_input(f"Qty {rid}", key=f"qty_{rid}",
                                  placeholder="QTY", label_visibility="collapsed")
                with gc3:
                    remove_clicked = st.button("×", key=f"remove_{rid}", use_container_width=True)
                if remove_clicked and len(st.session_state.row_ids) > 1:
                    st.session_state.row_ids.remove(rid)
                    st.rerun()

    if st.button("+ ADD HOLDING", use_container_width=True):
        new_id = st.session_state.next_id
        st.session_state.next_id += 1
        st.session_state.row_ids.append(new_id)
        st.session_state[f"ticker_{new_id}"] = ""
        st.session_state[f"qty_{new_id}"] = ""
        st.rerun()

    st.markdown('<div class="term-label" style="margin-top:8px;">CHART DATE RANGE</div>', unsafe_allow_html=True)
    dc1, dc2 = st.columns(2)
    with dc1:
        chart_start = st.date_input("Start date", value=default_start,
                                     max_value=default_end, label_visibility="collapsed")
    with dc2:
        chart_end = st.date_input("End date", value=default_end,
                                   max_value=default_end, label_visibility="collapsed")

    run = st.button("ANALYZE", type="primary", use_container_width=True)
    st.caption("SUPPORTS ANY NUMBER OF DECIMAL PLACES (E.G. 0.00034521 BTC)  |  CRYPTO SHORTHAND BTC / ETH / SOL ETC. AUTO-CONVERTED")

st.write("")

# ---------------------------------------------------------------- Main logic
if run:
    rows = []
    bad_qty = []
    for rid in st.session_state.row_ids:
        raw_ticker = st.session_state.get(f"ticker_{rid}", "").strip()
        raw_qty = st.session_state.get(f"qty_{rid}", "").strip()
        if not raw_ticker or not raw_qty:
            continue
        try:
            qty = float(raw_qty)
        except ValueError:
            bad_qty.append(raw_ticker)
            continue
        if qty <= 0:
            continue
        rows.append({"TICKER": raw_ticker, "QUANTITY": qty})

    for t in bad_qty:
        st.warning(f"QUANTITY FOR '{t}' ISN'T A VALID NUMBER — SKIPPED.")

    if not rows:
        st.error("ADD AT LEAST ONE TICKER AND QUANTITY.")
        st.stop()

    results = []
    errors = []
    with st.spinner("FETCHING LIVE PRICES..."):
        for r in rows:
            raw_ticker = r["TICKER"]
            qty = r["QUANTITY"]
            ticker = normalize_ticker(raw_ticker)
            if qty <= 0:
                continue
            try:
                price, change_pct = fetch_price_and_change(ticker)
                results.append({
                    "Ticker": ticker, "Quantity": qty, "Price": price,
                    "Value": qty * price, "Change %": change_pct,
                })
            except Exception:
                errors.append(ticker)

    for e in errors:
        st.warning(f"NO PRICE DATA FOR '{e}' — SKIPPED.")

    if not results:
        st.error("NO VALID HOLDINGS TO CHART.")
        st.stop()

    df = pd.DataFrame(results).sort_values("Value", ascending=False).reset_index(drop=True)
    total_value = df["Value"].sum()
    df["Weight %"] = df["Value"] / total_value * 100

    st.markdown(
        f"""
<div class="stat-row">
  <div class="stat-block"><div class="stat-label">Total Value</div><div class="stat-value accent">${total_value:,.2f}</div></div>
  <div class="stat-block"><div class="stat-label">Holdings</div><div class="stat-value">{len(df)}</div></div>
  <div class="stat-block"><div class="stat-label">Largest Position</div><div class="stat-value">{df.iloc[0]['Ticker']} ({df.iloc[0]['Weight %']:.1f}%)</div></div>
</div>
""",
        unsafe_allow_html=True,
    )

    top5 = df.head(5)
    top5_items = "".join(
        f'<div class="pillar-block"><span class="pillar-name">{t} ({w:.1f}% wt)</span>'
        f'<span class="pillar-score">{c:+.2f}%</span></div>'
        for t, w, c in zip(top5["Ticker"], top5["Weight %"], top5["Change %"])
    )
    st.markdown(
        f'<div class="pillar-label-row">Top Holdings — Ticker (Weight) / Today\'s Change</div>'
        f'<div class="pillar-row">{top5_items}</div>',
        unsafe_allow_html=True,
    )

    box_colors = [change_to_color(v) for v in df["Change %"]]
    box_text = [
        f"<b>{t}</b><br>{w:.1f}% wt<br>chg {c:+.2f}%"
        for t, w, c in zip(df["Ticker"], df["Weight %"], df["Change %"])
    ]

    fig = go.Figure(go.Treemap(
        labels=df["Ticker"],
        parents=[""] * len(df),
        values=df["Value"],
        text=box_text,
        textinfo="text",
        marker=dict(
            colors=box_colors,
            line=dict(color="#000000", width=2),
            pad=dict(t=4, l=4, r=4, b=4),
        ),
        textfont=dict(family="IBM Plex Mono", color="#000000", size=14),
        hovertemplate="%{label}<br>$%{value:,.2f}<extra></extra>",
        pathbar=dict(visible=False),
    ))
    fig.update_layout(
        height=600,
        paper_bgcolor="#000000",
        plot_bgcolor="#000000",
        font=dict(family="IBM Plex Mono", color="#FF8C00"),
        margin=dict(l=4, r=4, t=4, b=4),
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption(
        "BOX COLOR = TODAY'S PRICE CHANGE (LIVE WHILE MARKETS ARE OPEN, "
        "OTHERWISE LAST CLOSE VS. THE PRIOR CLOSE)  |  "
        "GRAY ≈ FLAT  |  GREEN SCALES TO DEEP EVERGREEN AT +15% CHANGE  |  "
        "RED SCALES TO DEEP RED AT -10% CHANGE"
    )

    st.markdown(f"### PORTFOLIO VALUE — {chart_start} TO {chart_end}")
    with st.spinner("BUILDING COMBINED VALUE CHART..."):
        series_list = []
        for r in rows:
            ticker = normalize_ticker(r["TICKER"])
            qty = r["QUANTITY"]
            s = fetch_history_series(ticker, chart_start, chart_end)
            if not s.empty:
                series_list.append(s * qty)

        if series_list:
            combined = pd.concat(series_list, axis=1).sort_index().ffill().fillna(0)
            total_series = combined.sum(axis=1)
            # final sanity check: nothing in the combined line should be
            # wildly larger or smaller than today's known live value
            if total_value > 0:
                plausible_total = (total_series > total_value * 0.05) & (total_series < total_value * 20)
                total_series = total_series.where(plausible_total | (total_series == 0)).ffill().bfill()
            # trim the leading stretch before any holding had started trading
            nonzero = total_series[total_series > 0]
            if not nonzero.empty:
                total_series = total_series.loc[nonzero.index[0]:]
        else:
            total_series = pd.Series(dtype=float)

    if total_series.empty:
        st.warning("NOT ENOUGH PRICE HISTORY TO BUILD A COMBINED CHART FOR THIS RANGE.")
    else:
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(
            x=total_series.index, y=total_series.values, name="Portfolio Value", mode="lines",
            line=dict(color="#FF1E1E", width=2.4)
        ))
        fig2.update_layout(
            xaxis=dict(title="DATE", color="#FF8C00", gridcolor="#2a2a2a",
                       griddash="dot", showline=True, linecolor="#FF8C00"),
            yaxis=dict(title="TOTAL VALUE ($)", color="#FF8C00", gridcolor="#2a2a2a",
                       griddash="dot", showline=True, linecolor="#FF8C00"),
            showlegend=False,
            hovermode="x unified",
            height=450,
            paper_bgcolor="#000000",
            plot_bgcolor="#000000",
            font=dict(family="IBM Plex Mono", color="#FF8C00"),
        )
        st.plotly_chart(fig2, use_container_width=True)
        st.caption(
            "COMBINED VALUE = SUM OF (QUANTITY x CLOSING PRICE) ACROSS ALL HOLDINGS FOR EACH DAY  |  "
            "A TICKER CONTRIBUTES $0 FOR ANY DATE BEFORE IT EXISTED (E.G. A RECENT IPO) RATHER THAN "
            "BLOCKING THE WHOLE LINE — SO EARLY-RANGE VALUES MAY UNDERSTATE YOUR ACTUAL FULL POSITION"
        )

    st.markdown("### HOLDINGS DETAIL")
    display_df = df.copy()
    display_df["Price"] = display_df["Price"].map(lambda v: f"${v:,.2f}")
    display_df["Value"] = display_df["Value"].map(lambda v: f"${v:,.2f}")
    display_df["Weight %"] = display_df["Weight %"].map(lambda v: f"{v:.2f}%")
    display_df["Change %"] = display_df["Change %"].map(lambda v: f"{v:+.2f}%")
    display_df["Quantity"] = display_df["Quantity"].map(lambda v: f"{v:.4f}".rstrip("0").rstrip("."))
    display_df = display_df[["Ticker", "Quantity", "Price", "Change %", "Value", "Weight %"]]
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    st.caption(f"LAST RUN: {datetime.now():%Y-%m-%d %H:%M}  |  PRICES ARE LAST-TRADED QUOTES, NOT INTRADAY REAL-TIME")

else:
    st.info("ENTER TICKERS AND QUANTITIES ABOVE, THEN PRESS ANALYZE.")
