"""Sistem Pemantauan Harga Pangan Nasional — Ringkasan Eksekutif (WFP Indonesia).

Aplikasi Visualisasi Interaktif · Visualisasi Data Lanjut (CAK7AGB4)
Pengguna sasaran : Kepala Badan Pangan Nasional
Sumber data      : Indonesia - Food Prices (World Food Programme / HDX)
                   https://data.humdata.org/dataset/wfp-food-prices-for-indonesia
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Konfigurasi Halaman & Palet Editorial Institusional
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Pemantauan Harga Pangan Nasional — Badan Pangan Nasional",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Palet terkendali ala briefing ekonomi / instansi pangan nasional
COLOR_PRIMARY = "#133A2E"     # Hijau tua institusional (sorotan utama)
COLOR_GOLD = "#C58B2A"        # Emas teduh (aksen penanda aktif)
COLOR_ALERT = "#B83B2A"       # Merah bata editorial (di atas rata-rata nasional)
COLOR_ALERT_SOFT = "#E5B4AD"  # Merah muda pucat (batang lollipop di atas nasional)
COLOR_CALM = "#4A7C6F"        # Hijau sage (di bawah / sama dengan nasional)
COLOR_CALM_SOFT = "#B7D0C9"   # Sage pucat (batang lollipop di bawah nasional)
COLOR_NAT = "#52606D"         # Abu batu tulis (acuan nasional)
COLOR_TEXT = "#1F2933"        # Arang gelap (tipografi utama)
COLOR_MUTED = "#616E7C"       # Abu sedang (keterangan)
COLOR_GRID = "#E6E9EE"        # Garis bantu sangat halus

BULAN_ID = {
    1: "Januari",
    2: "Februari",
    3: "Maret",
    4: "April",
    5: "Mei",
    6: "Juni",
    7: "Juli",
    8: "Agustus",
    9: "September",
    10: "Oktober",
    11: "November",
    12: "Desember",
}

BULAN_SHORT = {
    1: "Jan",
    2: "Feb",
    3: "Mar",
    4: "Apr",
    5: "Mei",
    6: "Jun",
    7: "Jul",
    8: "Agu",
    9: "Sep",
    10: "Okt",
    11: "Nov",
    12: "Des",
}

COMMODITY_ID_MAP = {
    "Rice (medium quality)": "Beras Medium",
    "Rice (high quality)": "Beras Premium",
    "Rice (low quality)": "Beras Kualitas Rendah",
    "Rice": "Beras (Umum)",
    "Chili (red, curly)": "Cabai Merah Keriting",
    "Chili (red, large)": "Cabai Merah Besar",
    "Chili (red)": "Cabai Merah",
    "Chili (green)": "Cabai Hijau",
    "Onions (shallot, medium)": "Bawang Merah",
    "Garlic (medium)": "Bawang Putih",
    "Eggs": "Telur Ayam Ras",
    "Meat (beef, first quality)": "Daging Sapi Kualitas I",
    "Meat (chicken)": "Daging Ayam Ras",
    "Oil (vegetable)": "Minyak Goreng",
    "Sugar (local)": "Gula Pasir Lokal",
    "Sugar (premium)": "Gula Pasir Premium",
    "Wheat flour": "Tepung Terigu",
}

DEFAULT_COMMODITY = "Rice (medium quality)"

st.markdown(
    """
    <style>
    /* Bersihkan elemen bawaan Streamlit yang tidak relevan untuk tampilan eksekutif */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {background: transparent; height: 2rem;}

    .block-container {
        padding-top: 0.75rem;
        padding-bottom: 2.2rem;
        padding-left: 2rem;
        padding-right: 2rem;
        max-width: 1460px;
    }

    /* Kepala Dokumen / Masthead Eksekutif */
    .exec-masthead {
        background: #133A2E;
        color: #FFFFFF;
        padding: 1.15rem 1.5rem 1.05rem 1.5rem;
        border-radius: 6px;
        border-bottom: 3px solid #C58B2A;
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        flex-wrap: wrap;
        gap: 1rem;
        margin-bottom: 0.9rem;
    }
    .exec-kicker {
        font-size: 0.72rem;
        letter-spacing: 0.10em;
        text-transform: uppercase;
        color: #E2C792;
        font-weight: 600;
        margin-bottom: 0.22rem;
    }
    .exec-title {
        font-size: 1.42rem;
        font-weight: 700;
        letter-spacing: -0.01em;
        margin: 0;
        color: #FFFFFF;
        line-height: 1.2;
    }
    .exec-sub {
        font-size: 0.84rem;
        color: #D2DFDB;
        margin-top: 0.22rem;
    }
    .exec-meta {
        text-align: right;
        font-size: 0.78rem;
        color: #D2DFDB;
        line-height: 1.55;
        font-variant-numeric: tabular-nums;
    }
    .exec-meta strong {
        color: #FFFFFF;
        font-weight: 600;
    }

    /* Strip Ringkasan Eksekutif (3 angka berpembanding, garis pemisah tipis) */
    .brief-strip {
        background: #FFFFFF;
        border: 1px solid #DDE2E8;
        border-radius: 6px;
        padding: 0.9rem 1.25rem;
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 1.25rem;
        margin-bottom: 0.9rem;
        font-variant-numeric: tabular-nums;
    }
    @media (max-width: 900px) {
        .brief-strip {grid-template-columns: 1fr;}
    }
    .brief-item {
        padding-right: 1rem;
        border-right: 1px solid #E6E9EE;
    }
    .brief-item:last-child {
        border-right: none;
        padding-right: 0;
    }
    .brief-label {
        font-size: 0.73rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #616E7C;
        font-weight: 600;
        margin-bottom: 0.25rem;
    }
    .brief-main {
        font-size: 1.22rem;
        font-weight: 700;
        color: #1F2933;
        line-height: 1.25;
    }
    .brief-detail {
        font-size: 0.82rem;
        color: #52606D;
        margin-top: 0.22rem;
    }
    .num-alert {color: #B83B2A; font-weight: 700;}
    .num-calm  {color: #2E6F5E; font-weight: 700;}

    /* Header Panel di dalam kartu */
    .panel-head {
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        gap: 0.75rem;
        border-bottom: 1px solid #EDF0F4;
        padding-bottom: 0.45rem;
        margin-bottom: 0.35rem;
    }
    .panel-title {
        font-size: 1.02rem;
        font-weight: 700;
        color: #1F2933;
        margin: 0;
    }
    .panel-code {
        font-size: 0.72rem;
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        color: #7B8794;
        letter-spacing: 0.04em;
        white-space: nowrap;
    }
    .panel-note {
        font-size: 0.80rem;
        color: #616E7C;
        margin-bottom: 0.35rem;
        line-height: 1.4;
    }
    .sub-section {
        font-size: 0.84rem;
        font-weight: 700;
        color: #334E68;
        margin-top: 0.4rem;
        margin-bottom: 0.15rem;
        padding-top: 0.55rem;
        border-top: 1px solid #EDF0F4;
    }

    /* Footer catatan cakupan data yang ringkas */
    .coverage-bar {
        background: #FFFFFF;
        border: 1px solid #DDE2E8;
        border-radius: 6px;
        padding: 0.65rem 1rem;
        font-size: 0.80rem;
        color: #52606D;
        margin-top: 0.5rem;
        margin-bottom: 0.5rem;
        display: flex;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    .coverage-bar strong {color: #1F2933;}

    /* Rapikan kontainer berbatas milik Streamlit */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFFFF;
        border-color: #DDE2E8 !important;
        border-radius: 6px !important;
        padding: 0.85rem 1rem 0.65rem 1rem !important;
    }
    div[data-testid="stSelectbox"] label,
    div[data-testid="stRadio"] > label {
        font-size: 0.76rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #52606D !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Utilitas Format Bahasa Indonesia
# ---------------------------------------------------------------------------
def fmt_rp(val: float | None) -> str:
    if val is None or pd.isna(val):
        return "—"
    return f"Rp {val:,.0f}".replace(",", ".")


def fmt_pct(val: float | None, signed: bool = True) -> str:
    if val is None or pd.isna(val):
        return "—"
    sign = "+" if (signed and val > 0) else ""
    return f"{sign}{val:.1f}%".replace(".", ",")


def fmt_date_id(dt: pd.Timestamp) -> str:
    return f"{BULAN_ID[dt.month]} {dt.year}"


def fmt_date_short(dt: pd.Timestamp) -> str:
    return f"{BULAN_SHORT[dt.month]} {dt.year}"


def fmt_commodity(name: str) -> str:
    id_name = COMMODITY_ID_MAP.get(name)
    return f"{id_name} ({name})" if id_name else name


def short_commodity(name: str) -> str:
    return COMMODITY_ID_MAP.get(name, name)


def title_prov(name: str) -> str:
    special = {
        "DKI JAKARTA": "DKI Jakarta",
        "DAERAH ISTIMEWA YOGYAKARTA": "DI Yogyakarta",
    }
    return special.get(name, name.title())


# ---------------------------------------------------------------------------
# Pemuatan & Pembersihan Data (dengan Caching < 5 detik)
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Menyiapkan data harga pangan...")
def load_data() -> tuple[pd.DataFrame, pd.DataFrame, list[str]]:
    root = Path(__file__).resolve().parent
    gz_path = root / "data" / "wfp_clean.csv.gz"
    raw_path = root / "data" / "opsi2_wfp_harga_pangan_indonesia" / "wfp_food_prices_idn.csv"

    if gz_path.exists():
        df = pd.read_csv(gz_path, compression="gzip")
    elif raw_path.exists():
        df = pd.read_csv(
            raw_path,
            skiprows=[1],
            usecols=[
                "date",
                "admin1",
                "admin2",
                "market",
                "category",
                "commodity",
                "unit",
                "priceflag",
                "price",
            ],
        )
        df["admin1"] = df["admin1"].fillna("NATIONAL_AVERAGE").replace("", "NATIONAL_AVERAGE")
    else:
        st.error(
            "Berkas data tidak ditemukan. Jalankan `python3 scripts/prepare_data.py --download` terlebih dahulu."
        )
        st.stop()

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df = df.dropna(subset=["date", "price"]).copy()
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month

    nat_ref_df = df[df["admin1"] == "NATIONAL_AVERAGE"].copy()
    prov_df = df[df["admin1"] != "NATIONAL_AVERAGE"].copy()
    all_provinces = sorted(prov_df["admin1"].unique().tolist())

    return prov_df, nat_ref_df, all_provinces


@st.cache_data(show_spinner=False)
def get_commodity_catalog(prov_df: pd.DataFrame) -> list[str]:
    latest_date = prov_df["date"].max()
    active_latest = set(prov_df.loc[prov_df["date"] == latest_date, "commodity"].unique())
    all_comms = sorted(prov_df["commodity"].unique().tolist())

    ordered = []
    if DEFAULT_COMMODITY in all_comms:
        ordered.append(DEFAULT_COMMODITY)
    ordered.extend([c for c in all_comms if c in active_latest and c != DEFAULT_COMMODITY])
    ordered.extend([c for c in all_comms if c not in active_latest and c != DEFAULT_COMMODITY])
    return ordered


def extract_selected_province(chart_state: dict | None) -> str | None:
    if not isinstance(chart_state, dict):
        return None
    selection = chart_state.get("selection")
    if not isinstance(selection, dict):
        return None
    points = selection.get("points")
    if not points:
        return None
    custom = points[0].get("customdata")
    if isinstance(custom, list) and custom:
        return str(custom[0])
    if isinstance(custom, str) and custom:
        return custom
    return None


# ---------------------------------------------------------------------------
# Agregasi Indikator
# ---------------------------------------------------------------------------
def compute_snapshot(
    comm_df: pd.DataFrame, target_date: pd.Timestamp, all_provinces: list[str]
) -> tuple[pd.DataFrame, float, list[str]]:
    snap = comm_df[comm_df["date"] == target_date].copy()
    if snap.empty:
        return pd.DataFrame(), np.nan, all_provinces

    nat_mean = float(snap["price"].mean())
    prov_agg = (
        snap.groupby("admin1", as_index=False)
        .agg(
            mean_price=("price", "mean"),
            median_price=("price", "median"),
            min_price=("price", "min"),
            max_price=("price", "max"),
            n_markets=("market", "nunique"),
        )
        .sort_values("mean_price", ascending=False)
        .reset_index(drop=True)
    )
    prov_agg["diff_rp"] = prov_agg["mean_price"] - nat_mean
    prov_agg["diff_pct"] = (prov_agg["mean_price"] - nat_mean) / nat_mean * 100.0
    prov_agg["label_prov"] = prov_agg["admin1"].map(title_prov)

    present = set(prov_agg["admin1"])
    missing_provs = [p for p in all_provinces if p not in present]
    return prov_agg, nat_mean, missing_provs


def compute_yoy_table(comm_df: pd.DataFrame, target_date: pd.Timestamp) -> tuple[pd.DataFrame, pd.Timestamp]:
    prev_date = target_date - pd.DateOffset(years=1)
    curr = (
        comm_df[comm_df["date"] == target_date]
        .groupby("admin1", as_index=False)["price"]
        .mean()
        .rename(columns={"price": "price_curr"})
    )
    prev = (
        comm_df[comm_df["date"] == prev_date]
        .groupby("admin1", as_index=False)["price"]
        .mean()
        .rename(columns={"price": "price_prev"})
    )
    yoy = curr.merge(prev, on="admin1", how="inner")
    if not yoy.empty:
        yoy["yoy_pct"] = (yoy["price_curr"] - yoy["price_prev"]) / yoy["price_prev"] * 100.0
        yoy["yoy_rp"] = yoy["price_curr"] - yoy["price_prev"]
        yoy["label_prov"] = yoy["admin1"].map(title_prov)
        yoy = yoy.sort_values("yoy_pct", ascending=False).reset_index(drop=True)
    return yoy, prev_date


def compute_volatility(comm_df: pd.DataFrame, target_year: int) -> pd.DataFrame:
    yr_df = comm_df[comm_df["year"] == target_year]
    if yr_df.empty:
        return pd.DataFrame()

    monthly = yr_df.groupby(["admin1", "date"], as_index=False)["price"].mean()
    vol = (
        monthly.groupby("admin1", as_index=False)
        .agg(
            mean_year=("price", "mean"),
            std_month=("price", lambda s: float(s.std(ddof=1)) if len(s) >= 2 else np.nan),
            n_months=("date", "nunique"),
        )
        .dropna(subset=["std_month"])
    )
    vol["cv_pct"] = vol["std_month"] / vol["mean_year"] * 100.0
    vol["label_prov"] = vol["admin1"].map(title_prov)
    return vol.sort_values("cv_pct", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Grafik Editorial (P1, P2, P3, P4)
# ---------------------------------------------------------------------------
def build_p1_dotplot(
    prov_agg: pd.DataFrame,
    nat_mean: float,
    selected_prov: str,
    use_normalized: bool,
    unit_label: str,
) -> go.Figure:
    ordered = prov_agg.sort_values("mean_price", ascending=True).reset_index(drop=True)
    x_col = "diff_pct" if use_normalized else "mean_price"
    ref_x = 0.0 if use_normalized else nat_mean

    fig = go.Figure()

    for _, row in ordered.iterrows():
        is_sel = row["admin1"] == selected_prov
        stem_color = COLOR_PRIMARY if is_sel else (COLOR_ALERT_SOFT if row["diff_pct"] > 0 else COLOR_CALM_SOFT)
        fig.add_trace(
            go.Scatter(
                x=[ref_x, row[x_col]],
                y=[row["label_prov"], row["label_prov"]],
                mode="lines",
                line=dict(color=stem_color, width=2.8 if is_sel else 1.4),
                hoverinfo="skip",
                showlegend=False,
            )
        )

    top3 = set(prov_agg.head(3)["admin1"])
    bot1 = {prov_agg.iloc[-1]["admin1"]}
    labeled_set = top3 | bot1 | {selected_prov}

    colors = [
        COLOR_PRIMARY
        if r["admin1"] == selected_prov
        else (COLOR_ALERT if r["diff_pct"] > 0 else COLOR_CALM)
        for _, r in ordered.iterrows()
    ]
    sizes = [12 if r["admin1"] == selected_prov else 8.5 for _, r in ordered.iterrows()]
    line_colors = [COLOR_GOLD if r["admin1"] == selected_prov else "#FFFFFF" for _, r in ordered.iterrows()]
    line_widths = [2.4 if r["admin1"] == selected_prov else 0.8 for _, r in ordered.iterrows()]

    # Label nilai langsung hanya untuk Top 3, Terendah 1, dan Provinsi Fokus agar bersih
    text_vals = []
    text_pos = []
    for _, r in ordered.iterrows():
        if r["admin1"] in labeled_set:
            val_txt = fmt_pct(r["diff_pct"]) if use_normalized else fmt_rp(r["mean_price"])
            text_vals.append(f"  {val_txt}" if r["diff_pct"] >= 0 else f"{val_txt}  ")
            text_pos.append("middle right" if r["diff_pct"] >= 0 else "middle left")
        else:
            text_vals.append("")
            text_pos.append("middle right")

    customdata = [
        [
            r["admin1"],
            r["label_prov"],
            fmt_rp(r["mean_price"]),
            fmt_pct(r["diff_pct"]),
            fmt_rp(abs(r["diff_rp"])),
            "di atas" if r["diff_rp"] >= 0 else "di bawah",
            int(r["n_markets"]),
        ]
        for _, r in ordered.iterrows()
    ]

    fig.add_trace(
        go.Scatter(
            x=ordered[x_col],
            y=ordered["label_prov"],
            mode="markers+text",
            text=text_vals,
            textposition=text_pos,
            textfont=dict(size=10, color=COLOR_TEXT),
            marker=dict(
                color=colors,
                size=sizes,
                line=dict(color=line_colors, width=line_widths),
            ),
            customdata=customdata,
            hovertemplate=(
                "<b>%{customdata[1]}</b><br>"
                f"Rata-rata: %{{customdata[2]}}/{unit_label}<br>"
                "Selisih vs Nasional: %{customdata[3]} (%{customdata[4]} %{customdata[5]})<br>"
                "Pasar tercatat: %{customdata[6]}<extra></extra>"
            ),
            showlegend=False,
        )
    )

    ref_label = (
        f"Nasional 0% ({fmt_rp(nat_mean)})"
        if use_normalized
        else f"Rata-rata Nasional ({fmt_rp(nat_mean)})"
    )
    fig.add_vline(
        x=ref_x,
        line_dash="dash",
        line_color=COLOR_NAT,
        line_width=1.4,
        annotation_text=ref_label,
        annotation_position="top",
        annotation_font=dict(size=10.5, color=COLOR_NAT),
    )

    x_min = float(ordered[x_col].min())
    x_max = float(ordered[x_col].max())
    pad = max((x_max - x_min) * 0.22, 4.0 if use_normalized else 1200.0)

    fig.update_layout(
        height=max(590, len(ordered) * 19 + 70),
        margin=dict(l=6, r=28, t=34, b=36),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color=COLOR_TEXT, size=11),
        xaxis=dict(
            title="% Selisih terhadap Rata-rata Nasional" if use_normalized else f"Rata-rata Harga (Rp/{unit_label})",
            showgrid=True,
            gridcolor=COLOR_GRID,
            zeroline=False,
            ticksuffix="%" if use_normalized else "",
            range=[x_min - pad * 0.85, x_max + pad],
        ),
        yaxis=dict(title="", showgrid=False, tickfont=dict(size=10.8, color=COLOR_TEXT)),
        clickmode="event+select",
        hovermode="closest",
    )
    return fig


def build_p2_trend(
    comm_df: pd.DataFrame,
    selected_prov: str,
    target_date: pd.Timestamp,
    trend_mode: str,
    unit_label: str,
) -> tuple[go.Figure, int]:
    if trend_mode == "13 Bulan":
        start_date = target_date - pd.DateOffset(months=12)
        sub = comm_df[(comm_df["date"] >= start_date) & (comm_df["date"] <= target_date)]
        all_dates = (
            pd.date_range(start=start_date.replace(day=1), end=target_date.replace(day=1), freq="MS")
            + pd.Timedelta(days=14)
        )
        grid = pd.DataFrame({"date": all_dates})

        nat_ts = sub.groupby("date", as_index=False)["price"].mean().rename(columns={"price": "nat_price"})
        prov_ts = (
            sub[sub["admin1"] == selected_prov]
            .groupby("date", as_index=False)["price"]
            .mean()
            .rename(columns={"price": "prov_price"})
        )
        ts = grid.merge(nat_ts, on="date", how="left").merge(prov_ts, on="date", how="left")
        missing_count = int(ts["prov_price"].isna().sum())
        x_vals = ts["date"]
        x_title = ""
        hover_x = "%b %Y"
    else:
        sub = comm_df[comm_df["year"] >= 2020]
        years = sorted(sub["year"].unique().tolist())
        grid = pd.DataFrame({"year": years})
        nat_ts = sub.groupby("year", as_index=False)["price"].mean().rename(columns={"price": "nat_price"})
        prov_ts = (
            sub[sub["admin1"] == selected_prov]
            .groupby("year", as_index=False)["price"]
            .mean()
            .rename(columns={"price": "prov_price"})
        )
        ts = grid.merge(nat_ts, on="year", how="left").merge(prov_ts, on="year", how="left")
        missing_count = int(ts["prov_price"].isna().sum())
        x_vals = ts["year"]
        x_title = ""
        hover_x = None

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=x_vals,
            y=ts["nat_price"],
            mode="lines+markers",
            name="Rata-rata Nasional",
            line=dict(color=COLOR_NAT, width=1.8, dash="dash"),
            marker=dict(size=4.5, color=COLOR_NAT),
            connectgaps=False,
            hovertemplate=(
                (f"<b>Nasional</b> · %{{x|%b %Y}}<br>Rp %{{y:,.0f}}/{unit_label}<extra></extra>")
                if hover_x
                else (f"<b>Nasional</b> · %{{x}}<br>Rp %{{y:,.0f}}/{unit_label}<extra></extra>")
            ),
        )
    )

    prov_label = title_prov(selected_prov)
    fig.add_trace(
        go.Scatter(
            x=x_vals,
            y=ts["prov_price"],
            mode="lines+markers",
            name=prov_label,
            line=dict(color=COLOR_PRIMARY, width=2.8),
            marker=dict(size=6.5, color=COLOR_PRIMARY, line=dict(color=COLOR_GOLD, width=1.5)),
            connectgaps=False,
            hovertemplate=(
                (f"<b>{prov_label}</b> · %{{x|%b %Y}}<br>Rp %{{y:,.0f}}/{unit_label}<extra></extra>")
                if hover_x
                else (f"<b>{prov_label}</b> · %{{x}}<br>Rp %{{y:,.0f}}/{unit_label}<extra></extra>")
            ),
        )
    )

    fig.update_layout(
        height=275,
        margin=dict(l=8, r=12, t=26, b=28),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color=COLOR_TEXT, size=11),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=11),
        ),
        xaxis=dict(title=x_title, showgrid=False, linecolor=COLOR_GRID),
        yaxis=dict(
            title=f"Rp/{unit_label}",
            showgrid=True,
            gridcolor=COLOR_GRID,
            tickformat=",.0f",
        ),
        hovermode="x unified",
    )
    if trend_mode != "13 Bulan":
        fig.update_xaxes(dtick=1)

    return fig, missing_count


def build_p2_yoy_bar(yoy_df: pd.DataFrame, selected_prov: str) -> go.Figure:
    top8 = yoy_df.head(8).copy()
    if selected_prov not in set(top8["admin1"]) and selected_prov in set(yoy_df["admin1"]):
        top8 = pd.concat([top8, yoy_df[yoy_df["admin1"] == selected_prov]], ignore_index=True)

    ordered = top8.sort_values("yoy_pct", ascending=True).reset_index(drop=True)
    colors = [
        COLOR_PRIMARY
        if r["admin1"] == selected_prov
        else (COLOR_ALERT if r["yoy_pct"] > 0 else COLOR_CALM)
        for _, r in ordered.iterrows()
    ]

    fig = go.Figure(
        go.Bar(
            x=ordered["yoy_pct"],
            y=ordered["label_prov"],
            orientation="h",
            marker_color=colors,
            width=0.62,
            text=[f" {fmt_pct(v)}" for v in ordered["yoy_pct"]],
            textposition="outside",
            textfont=dict(size=10.5, color=COLOR_TEXT),
            customdata=[
                [r["label_prov"], fmt_rp(r["price_prev"]), fmt_rp(r["price_curr"]), fmt_pct(r["yoy_pct"])]
                for _, r in ordered.iterrows()
            ],
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Tahun lalu: %{customdata[1]} → Kini: %{customdata[2]}<br>"
                "Perubahan YoY: %{customdata[3]}<extra></extra>"
            ),
        )
    )
    fig.add_vline(x=0, line_color=COLOR_NAT, line_width=1.1)
    max_x = max(float(ordered["yoy_pct"].max()), 5.0)
    min_x = min(0.0, float(ordered["yoy_pct"].min()))

    fig.update_layout(
        height=245,
        margin=dict(l=8, r=42, t=6, b=26),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color=COLOR_TEXT, size=10.5),
        xaxis=dict(
            title="% Perubahan Tahunan (YoY)",
            showgrid=True,
            gridcolor=COLOR_GRID,
            range=[min_x - 2, max_x * 1.24],
            ticksuffix="%",
        ),
        yaxis=dict(title="", tickfont=dict(size=10.5)),
        showlegend=False,
    )
    return fig


def build_p3_scatter(
    vol_df: pd.DataFrame, selected_prov: str, target_year: int, unit_label: str
) -> tuple[go.Figure, float]:
    mean_x = float(vol_df["mean_year"].mean())
    mean_y = float(vol_df["cv_pct"].mean())
    corr = float(vol_df["mean_year"].corr(vol_df["cv_pct"])) if len(vol_df) >= 2 else np.nan

    x_min, x_max = float(vol_df["mean_year"].min()), float(vol_df["mean_year"].max())
    y_min, y_max = 0.0, float(vol_df["cv_pct"].max())
    x_pad = max((x_max - x_min) * 0.10, 400.0)
    y_pad = max(y_max * 0.16, 0.8)

    fig = go.Figure()

    # Sorotan kuadran kanan-atas (wilayah mahal & bergejolak — prioritas operasi pasar)
    fig.add_shape(
        type="rect",
        x0=mean_x,
        x1=x_max + x_pad,
        y0=mean_y,
        y1=y_max + y_pad,
        fillcolor="rgba(184, 59, 42, 0.06)",
        line_width=0,
        layer="below",
    )

    fig.add_vline(x=mean_x, line_dash="dot", line_color="#9AA5B1", line_width=1.2)
    fig.add_hline(y=mean_y, line_dash="dot", line_color="#9AA5B1", line_width=1.2)

    colors, sizes, line_colors, line_widths = [], [], [], []
    for _, r in vol_df.iterrows():
        if r["admin1"] == selected_prov:
            colors.append(COLOR_PRIMARY)
            sizes.append(14)
            line_colors.append(COLOR_GOLD)
            line_widths.append(2.6)
        elif r["mean_year"] >= mean_x and r["cv_pct"] >= mean_y:
            colors.append(COLOR_ALERT)
            sizes.append(9.5)
            line_colors.append("#FFFFFF")
            line_widths.append(0.9)
        else:
            colors.append(COLOR_CALM)
            sizes.append(8.5)
            line_colors.append("#FFFFFF")
            line_widths.append(0.9)

    top_cv = set(vol_df.nlargest(3, "cv_pct")["admin1"])
    top_price = set(vol_df.nlargest(2, "mean_year")["admin1"])
    text_labels = [
        r["label_prov"] if (r["admin1"] == selected_prov or r["admin1"] in top_cv or r["admin1"] in top_price) else ""
        for _, r in vol_df.iterrows()
    ]

    customdata = [
        [r["admin1"], r["label_prov"], fmt_rp(r["mean_year"]), f"{r['cv_pct']:.2f}%".replace(".", ","), int(r["n_months"])]
        for _, r in vol_df.iterrows()
    ]

    fig.add_trace(
        go.Scatter(
            x=vol_df["mean_year"],
            y=vol_df["cv_pct"],
            mode="markers+text",
            text=text_labels,
            textposition="top center",
            textfont=dict(size=10, color=COLOR_TEXT),
            marker=dict(
                color=colors,
                size=sizes,
                line=dict(color=line_colors, width=line_widths),
            ),
            customdata=customdata,
            hovertemplate=(
                "<b>%{customdata[1]}</b><br>"
                f"Rata-rata {target_year}: %{{customdata[2]}}/{unit_label}<br>"
                "Volatilitas bulanan (CV): %{customdata[3]}<br>"
                "Bulan tercatat: %{customdata[4]}<extra></extra>"
            ),
            showlegend=False,
        )
    )

    fig.add_annotation(
        x=x_max + x_pad * 0.85,
        y=y_max + y_pad * 0.82,
        text="<b>Mahal & Bergejolak</b><br>Prioritas Operasi Pasar",
        showarrow=False,
        xanchor="right",
        yanchor="top",
        font=dict(size=9.8, color=COLOR_ALERT),
    )
    fig.add_annotation(
        x=x_max + x_pad * 0.85,
        y=y_min + 0.15,
        text="<b>Mahal & Stabil</b><br>Kendala Logistik Struktural",
        showarrow=False,
        xanchor="right",
        yanchor="bottom",
        font=dict(size=9.8, color=COLOR_MUTED),
    )

    fig.update_layout(
        height=420,
        margin=dict(l=8, r=14, t=14, b=38),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color=COLOR_TEXT, size=11),
        xaxis=dict(
            title=f"Rata-rata Harga {target_year} (Rp/{unit_label})",
            showgrid=True,
            gridcolor=COLOR_GRID,
            range=[x_min - x_pad * 0.6, x_max + x_pad],
            tickformat=",.0f",
        ),
        yaxis=dict(
            title="Volatilitas Harga Bulanan — CV (%)",
            showgrid=True,
            gridcolor=COLOR_GRID,
            range=[-0.2, y_max + y_pad],
            ticksuffix="%",
        ),
        clickmode="event+select",
        hovermode="closest",
    )
    return fig, corr


def build_p4_markets_bar(mkt_df: pd.DataFrame, nat_mean: float, unit_label: str) -> go.Figure:
    ordered = mkt_df.sort_values("price", ascending=True).reset_index(drop=True)
    colors = [COLOR_ALERT if p > nat_mean else COLOR_CALM for p in ordered["price"]]

    fig = go.Figure(
        go.Bar(
            x=ordered["price"],
            y=ordered["market"],
            orientation="h",
            marker_color=colors,
            width=0.62,
            text=[f" {fmt_rp(p)}" for p in ordered["price"]],
            textposition="outside",
            textfont=dict(size=10.5, color=COLOR_TEXT),
            customdata=[
                [r["market"], r["admin2"], fmt_rp(r["price"]), fmt_pct((r["price"] - nat_mean) / nat_mean * 100)]
                for _, r in ordered.iterrows()
            ],
            hovertemplate=(
                "<b>%{customdata[0]}</b> (%{customdata[1]})<br>"
                f"Harga: %{{customdata[2]}}/{unit_label}<br>"
                "Selisih vs Nasional: %{customdata[3]}<extra></extra>"
            ),
        )
    )
    fig.add_vline(
        x=nat_mean,
        line_dash="dash",
        line_color=COLOR_NAT,
        line_width=1.4,
        annotation_text=f"Nasional ({fmt_rp(nat_mean)})",
        annotation_position="top",
        annotation_font=dict(size=10, color=COLOR_NAT),
    )

    max_x = max(float(ordered["price"].max()), nat_mean) * 1.24
    fig.update_layout(
        height=max(210, min(320, len(ordered) * 27 + 65)),
        margin=dict(l=6, r=58, t=28, b=28),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(color=COLOR_TEXT, size=10.5),
        xaxis=dict(
            title=f"Harga Eceran Pasar (Rp/{unit_label})",
            showgrid=True,
            gridcolor=COLOR_GRID,
            range=[0, max_x],
            tickformat=",.0f",
        ),
        yaxis=dict(title="", tickfont=dict(size=10.5)),
        showlegend=False,
    )
    return fig


# ---------------------------------------------------------------------------
# Aplikasi Utama
# ---------------------------------------------------------------------------
def main() -> None:
    prov_df, nat_ref_df, all_provinces = load_data()
    commodities = get_commodity_catalog(prov_df)

    # 1. Sinkronisasi klik terkoordinasi dari P1 atau P3 sebelum kontrol dirender
    clicked_p1 = extract_selected_province(st.session_state.get("p1_chart"))
    clicked_p3 = extract_selected_province(st.session_state.get("p3_chart"))

    if clicked_p1 and clicked_p1 != st.session_state.get("last_p1_sel"):
        st.session_state["selected_province"] = clicked_p1
        st.session_state["last_p1_sel"] = clicked_p1
    elif clicked_p3 and clicked_p3 != st.session_state.get("last_p3_sel"):
        st.session_state["selected_province"] = clicked_p3
        st.session_state["last_p3_sel"] = clicked_p3

    # 2. Nilai sementara untuk masthead setelah kontrol dipilih
    #    Kita render masthead setelah mengetahui komoditas & bulan aktif, atau
    #    baca state terlebih dahulu agar masthead langsung berada di paling atas.
    cur_comm = st.session_state.get("commodity_sel", commodities[0])
    if cur_comm not in commodities:
        cur_comm = commodities[0]

    comm_df_pre = prov_df[prov_df["commodity"] == cur_comm]
    avail_dates_pre = sorted(comm_df_pre["date"].unique().tolist(), reverse=True)
    cur_date = st.session_state.get("date_sel", avail_dates_pre[0])
    if cur_date not in avail_dates_pre:
        cur_date = avail_dates_pre[0]
        st.session_state["date_sel"] = cur_date
    cur_ts = pd.Timestamp(cur_date)

    # Masthead Institusional (paling atas, bersih & berwibawa)
    st.markdown(
        f"""
        <div class="exec-masthead">
            <div>
                <div class="exec-kicker">Badan Pangan Nasional · Pemantauan Stabilisasi Harga</div>
                <h1 class="exec-title">Dashboard Harga Pangan Eceran Antarprovinsi</h1>
                <div class="exec-sub">Pendukung keputusan prioritas penyaluran cadangan beras &amp; operasi pasar bulanan</div>
            </div>
            <div class="exec-meta">
                Komoditas aktif: <strong>{short_commodity(cur_comm)}</strong><br>
                Periode acuan: <strong>{fmt_date_id(cur_ts)}</strong> · Rilis bulanan tgl 15<br>
                Sumber: WFP Indonesia Food Prices (HDX)
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 3. Bilah Kendali Eksekutif Horizontal (menggantikan sidebar standar yang terasa seperti template)
    with st.container(border=True):
        f1, f2, f3, f4, f5 = st.columns([1.45, 1.0, 1.15, 1.05, 0.95], gap="medium")

        with f1:
            commodity = st.selectbox(
                "Komoditas",
                options=commodities,
                index=commodities.index(cur_comm),
                key="commodity_sel",
                format_func=fmt_commodity,
            )

        comm_df = prov_df[prov_df["commodity"] == commodity].copy()
        avail_dates = sorted(comm_df["date"].unique().tolist(), reverse=True)
        unit_label = str(comm_df["unit"].mode().iloc[0]) if not comm_df.empty else "KG"

        if st.session_state.get("date_sel") not in avail_dates:
            st.session_state["date_sel"] = avail_dates[0]

        with f2:
            target_date = st.selectbox(
                "Bulan Acuan",
                options=avail_dates,
                key="date_sel",
                format_func=fmt_date_id,
            )
        target_ts = pd.Timestamp(target_date)

        prov_agg, nat_mean, missing_provs = compute_snapshot(comm_df, target_ts, all_provinces)
        if prov_agg.empty:
            st.warning("Tidak ada catatan provinsi pada komoditas dan bulan ini.")
            st.stop()

        avail_provs = prov_agg["admin1"].tolist()
        if st.session_state.get("selected_province") not in avail_provs:
            st.session_state["selected_province"] = avail_provs[0]

        with f3:
            selected_prov = st.selectbox(
                "Provinsi Fokus",
                options=avail_provs,
                key="selected_province",
                format_func=title_prov,
            )

        with f4:
            metric_mode = st.radio(
                "Skala Peringkat (P1)",
                options=["% vs Nasional", f"Rp/{unit_label}"],
                index=0,
                horizontal=True,
                key="metric_sel",
            )
        use_normalized = metric_mode.startswith("%")

        with f5:
            trend_mode = st.radio(
                "Rentang Tren (P2)",
                options=["13 Bulan", "Tahunan"],
                index=0,
                horizontal=True,
                key="trend_sel",
            )

    # 4. Hitung Tabel YoY, Volatilitas, dan Rincian Pasar Provinsi Fokus
    yoy_df, prev_date = compute_yoy_table(comm_df, target_ts)
    vol_df = compute_volatility(comm_df, target_ts.year)

    sel_row = prov_agg[prov_agg["admin1"] == selected_prov].iloc[0]
    sel_markets = (
        comm_df[(comm_df["date"] == target_ts) & (comm_df["admin1"] == selected_prov)]
        .fillna({"admin2": "—"})
        .groupby(["market", "admin2"], as_index=False, dropna=False)["price"]
        .mean()
        .sort_values("price", ascending=False)
        .reset_index(drop=True)
    )
    n_mkt_total = len(sel_markets)
    n_mkt_above = int((sel_markets["price"] > nat_mean).sum())
    top_mkt = sel_markets.iloc[0] if not sel_markets.empty else None

    top_prov_row = prov_agg.iloc[0]
    top_yoy_row = yoy_df.iloc[0] if not yoy_df.empty else None

    # 5. Strip Ringkasan Eksekutif (3 indikator berpembanding — bukan kartu KPI telanjang)
    cls_top = "num-alert" if top_prov_row["diff_pct"] > 0 else "num-calm"
    cls_sel = "num-alert" if sel_row["diff_pct"] > 0 else "num-calm"
    top_mkt_str = f"Tertinggi: {top_mkt['market']} ({fmt_rp(top_mkt['price'])})" if top_mkt is not None else "—"

    if top_yoy_row is not None:
        cls_yoy = "num-alert" if top_yoy_row["yoy_pct"] > 0 else "num-calm"
        yoy_main_html = f"{top_yoy_row['label_prov']} · <span class='{cls_yoy}'>{fmt_pct(top_yoy_row['yoy_pct'])}</span>"
        yoy_detail_html = (
            f"{fmt_date_short(prev_date)} ({fmt_rp(top_yoy_row['price_prev'])}) → "
            f"{fmt_date_short(target_ts)} ({fmt_rp(top_yoy_row['price_curr'])})"
        )
    else:
        yoy_main_html = "Pembanding YoY tidak tersedia"
        yoy_detail_html = "Belum ada data 12 bulan sebelumnya untuk komoditas ini"

    st.markdown(
        f"""
        <div class="brief-strip">
            <div class="brief-item">
                <div class="brief-label">Provinsi Termahal · {fmt_date_id(target_ts)}</div>
                <div class="brief-main">{top_prov_row['label_prov']} · {fmt_rp(top_prov_row['mean_price'])}/{unit_label}</div>
                <div class="brief-detail"><span class="{cls_top}">{fmt_pct(top_prov_row['diff_pct'])}</span> terhadap rata-rata nasional ({fmt_rp(nat_mean)})</div>
            </div>
            <div class="brief-item">
                <div class="brief-label">Kenaikan Tahunan Tertinggi (YoY)</div>
                <div class="brief-main">{yoy_main_html}</div>
                <div class="brief-detail">{yoy_detail_html}</div>
            </div>
            <div class="brief-item">
                <div class="brief-label">Tekanan Pasar · {title_prov(selected_prov)}</div>
                <div class="brief-main">{n_mkt_above} dari {n_mkt_total} pasar di atas nasional</div>
                <div class="brief-detail">Rata-rata <span class="{cls_sel}">{fmt_pct(sel_row['diff_pct'])}</span> vs nasional · {top_mkt_str}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 6. Baris Atas: P1 (Peringkat Antarprovinsi) & P2 (Tren + YoY)
    col_l, col_r = st.columns([1.12, 1.0], gap="medium")

    with col_l:
        with st.container(border=True):
            st.markdown(
                f"""
                <div class="panel-head">
                    <div class="panel-title">Sebaran Harga {short_commodity(commodity)} Antarprovinsi</div>
                    <div class="panel-code">P1 · {fmt_date_short(target_ts)}</div>
                </div>
                <div class="panel-note">
                    Diurutkan dari tertinggi terhadap rata-rata nasional ({fmt_rp(nat_mean)}/{unit_label}).
                    Klik titik provinsi mana saja untuk memfokuskan panel tren, risiko, dan daftar pasar.
                </div>
                """,
                unsafe_allow_html=True,
            )
            fig_p1 = build_p1_dotplot(prov_agg, nat_mean, selected_prov, use_normalized, unit_label)
            st.plotly_chart(
                fig_p1,
                width="stretch",
                key="p1_chart",
                on_select="rerun",
                selection_mode="points",
                config={"displayModeBar": False},
            )

    with col_r:
        with st.container(border=True):
            rentang_lbl = "13 Bulan Terakhir" if trend_mode == "13 Bulan" else "Tahunan 2020–2026"
            st.markdown(
                f"""
                <div class="panel-head">
                    <div class="panel-title">Pergerakan Harga: {title_prov(selected_prov)} vs Nasional</div>
                    <div class="panel-code">P2 · {rentang_lbl}</div>
                </div>
                <div class="panel-note">
                    Membandingkan lintasan harga provinsi terpilih terhadap acuan nasional. Bulan tanpa catatan memutus garis.
                </div>
                """,
                unsafe_allow_html=True,
            )
            fig_p2, miss_m = build_p2_trend(comm_df, selected_prov, target_ts, trend_mode, unit_label)
            st.plotly_chart(fig_p2, width="stretch", config={"displayModeBar": False})
            if miss_m > 0:
                st.caption(
                    f"Catatan: {miss_m} periode tidak tercatat pada {title_prov(selected_prov)} dalam rentang ini (garis sengaja diputus, tidak diisi nol)."
                )

            st.markdown(
                f'<div class="sub-section">Laju Kenaikan Tahunan Tertinggi (YoY · {fmt_date_short(prev_date)} → {fmt_date_short(target_ts)})</div>',
                unsafe_allow_html=True,
            )
            if not yoy_df.empty:
                fig_yoy = build_p2_yoy_bar(yoy_df, selected_prov)
                st.plotly_chart(fig_yoy, width="stretch", config={"displayModeBar": False})
            else:
                st.info("Data pembanding 12 bulan sebelumnya tidak tersedia untuk periode ini.")

    # 7. Baris Bawah: P3 (Peta Risiko Harga vs Volatilitas) & P4 (Rincian Pasar)
    bot_l, bot_r = st.columns([1.0, 1.12], gap="medium")

    with bot_l:
        with st.container(border=True):
            if not vol_df.empty:
                fig_p3, corr_val = build_p3_scatter(vol_df, selected_prov, target_ts.year, unit_label)
                corr_txt = f"{corr_val:.2f}".replace(".", ",") if not pd.isna(corr_val) else "—"
                arah = (
                    "lemah — wilayah mahal tidak otomatis bergejolak"
                    if abs(corr_val) < 0.3
                    else ("sedang" if abs(corr_val) < 0.6 else "kuat")
                ) if not pd.isna(corr_val) else "tidak terhitung"
                st.markdown(
                    f"""
                    <div class="panel-head">
                        <div class="panel-title">Peta Risiko: Tingkat Harga vs Gejolak Bulanan ({target_ts.year})</div>
                        <div class="panel-code">P3 · r = {corr_txt}</div>
                    </div>
                    <div class="panel-note">
                        Korelasi {arah} ({len(vol_df)} provinsi). Klik titik provinsi untuk menyinkronkan seluruh tampilan.
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.plotly_chart(
                    fig_p3,
                    width="stretch",
                    key="p3_chart",
                    on_select="rerun",
                    selection_mode="points",
                    config={"displayModeBar": False},
                )
            else:
                st.info(f"Minimal diperlukan 2 bulan catatan pada {target_ts.year} untuk menghitung volatilitas (CV%).")

    with bot_r:
        with st.container(border=True):
            st.markdown(
                f"""
                <div class="panel-head">
                    <div class="panel-title">Rincian Pasar Prioritas — {title_prov(selected_prov)}</div>
                    <div class="panel-code">P4 · {n_mkt_above}/{n_mkt_total} &gt; nasional</div>
                </div>
                <div class="panel-note">
                    Perbandingan harga eceran tiap pasar pada {fmt_date_id(target_ts)} terhadap rata-rata nasional ({fmt_rp(nat_mean)}/{unit_label}).
                </div>
                """,
                unsafe_allow_html=True,
            )
            if not sel_markets.empty:
                fig_p4 = build_p4_markets_bar(sel_markets, nat_mean, unit_label)
                st.plotly_chart(fig_p4, width="stretch", config={"displayModeBar": False})

                tbl = sel_markets.copy()
                tbl["Selisih"] = tbl["price"].apply(
                    lambda p: f"{fmt_pct((p - nat_mean) / nat_mean * 100)} ({fmt_rp(abs(p - nat_mean))})"
                )
                tbl["Status"] = np.where(tbl["price"] > nat_mean, "Di atas nasional", "Di bawah / sama")
                tbl["Harga"] = tbl["price"].apply(fmt_rp)
                tbl_show = tbl[["market", "admin2", "Harga", "Selisih", "Status"]].rename(
                    columns={"market": "Pasar", "admin2": "Kabupaten / Kota"}
                )
                st.dataframe(tbl_show, width="stretch", hide_index=True, height=205)
            else:
                st.info("Tidak ada catatan pasar pada provinsi dan bulan terpilih.")

    # 8. Bar Cakupan Data Ringkas & Metodologi (tersimpan rapi, tidak mengganggu layar utama)
    miss_str = ", ".join(title_prov(p) for p in missing_provs) if missing_provs else "tidak ada"
    st.markdown(
        f"""
        <div class="coverage-bar">
            <div><strong>Cakupan {fmt_date_id(target_ts)}:</strong> {len(prov_agg)} dari {len(all_provinces)} provinsi tercatat · Belum melapor: <strong>{miss_str}</strong> (tidak diganti nol)</div>
            <div>Data acuan nasional ({len(nat_ref_df):,} baris) dipisah agar tidak terhitung ganda</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Metodologi, Normalisasi & Batas Layanan", expanded=False):
        st.markdown(
            f"- **Normalisasi lintas komoditas:** P1 menggunakan **% selisih terhadap rata-rata nasional** sebagai bawaan (dengan opsi `Rp/{unit_label}`), P2 menggunakan **% perubahan tahunan (YoY)**, dan P3 menggunakan **Koefisien Variasi (`CV% = SD / Mean × 100%`)**.\n"
            f"- **Penanganan data hilang:** Provinsi atau bulan tanpa catatan tidak pernah diganti nol karena akan menurunkan rata-rata nasional secara semu dan mendistorsi volatilitas; pada P2 garis diputus otomatis (`connectgaps=False`).\n"
            f"- **Batas layanan:** Dashboard ini menyajikan pemantauan harga eceran historis WFP dan sengaja **tidak menetapkan harga pasar / HET atau volume impor** secara otomatis karena data tidak memuat biaya distribusi maupun stok gudang.\n"
            f"- **Sumber data:** [Indonesia - Food Prices (World Food Programme / HDX)](https://data.humdata.org/dataset/wfp-food-prices-for-indonesia)."
        )


if __name__ == "__main__":
    main()
