import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import date
from pathlib import Path

st.set_page_config(page_title="Bond Yield | Pakistan Bond Market", page_icon="📈", layout="wide")

# ---------------------------- Theme system ----------------------------
theme_choice = st.sidebar.radio("APPEARANCE", ["Dark theme", "Light theme"], horizontal=True)
DARK = theme_choice == "Dark theme"
if DARK:
    C = {
        "bg":"#0B1020", "panel":"#131D31", "panel2":"#19263D", "text":"#F4F7FC",
        "muted":"#C3CDDD", "border":"#344761", "accent":"#E6B85C",
        "accent2":"#8EC5FC", "grid":"#344761", "positive":"#55D6A5",
        "negative":"#FF8585", "input":"#17243A",
        "tag_bg":"#167A55", "tag_text":"#FFFFFF", "tag_border":"#27966D"
    }
else:
    C = {
        "bg":"#F4F6FA", "panel":"#FFFFFF", "panel2":"#EEF2F7", "text":"#172033",
        "muted":"#46536A", "border":"#C8D1DF", "accent":"#946200",
        "accent2":"#175E9B", "grid":"#D6DEE9", "positive":"#087A50",
        "negative":"#B42318", "input":"#FFFFFF",
        "tag_bg":"#DDF5E8", "tag_text":"#14532D", "tag_border":"#86CDA5"
    }

st.markdown(f"""
<style>
:root {{ color-scheme: {'dark' if DARK else 'light'}; }}
html, body, [data-testid="stAppViewContainer"], .stApp {{
  background:{C['bg']} !important; color:{C['text']} !important;
}}
[data-testid="stHeader"] {{ background:{C['bg']} !important; }}
[data-testid="stSidebar"] {{ background:{C['panel']} !important; border-right:1px solid {C['border']}; }}
[data-testid="stSidebar"] * {{ color:{C['text']} !important; opacity:1 !important; }}
.stMarkdown, .stText, p, li, label, .stCaption, small, span {{ color:{C['text']}; }}
h1,h2,h3,h4,h5 {{ color:{C['text']} !important; }}
[data-testid="stMetric"] {{
 background:{C['panel']} !important; border:1px solid {C['border']} !important;
 padding:14px 16px !important; border-radius:13px !important;
}}
[data-testid="stMetric"] label, [data-testid="stMetricValue"],
[data-testid="stMetricDelta"] {{ color:{C['text']} !important; opacity:1 !important; }}
[data-testid="stMetricLabel"] p {{ color:{C['muted']} !important; }}
.stSelectbox div[data-baseweb="select"] > div, .stMultiSelect div[data-baseweb="select"] > div,
.stNumberInput input, .stTextInput input, .stTextArea textarea {{
 background:{C['input']} !important; color:{C['text']} !important;
 border-color:{C['border']} !important;
}}
[data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"] {{
 background:{C['panel']} !important; color:{C['text']} !important;
}}
[data-baseweb="menu"] *, [role="option"] {{ color:{C['text']} !important; }}
.stButton > button {{
 background:{C['accent']} !important; color:{'#111827' if DARK else '#FFFFFF'} !important;
 border:1px solid {C['accent']} !important; border-radius:9px !important; font-weight:700 !important;
}}
.stButton > button p {{ color:{'#111827' if DARK else '#FFFFFF'} !important; }}
[data-testid="stAlert"] {{ background:{C['panel']} !important; color:{C['text']} !important; border:1px solid {C['border']} !important; }}
[data-testid="stAlert"] * {{ color:{C['text']} !important; }}
/* Consistent styling for selected Streamlit multiselect chips.
   Scope these rules to multiselect widgets so dropdowns and other controls
   retain their own theme colors. */
div[data-testid="stMultiSelect"] [data-baseweb="tag"],
div[data-testid="stMultiSelect"] [data-baseweb="tag"]:hover {{
 background: {C['tag_bg']} !important;
 background-color: {C['tag_bg']} !important;
 color: {C['tag_text']} !important;
 border: 1px solid {C['tag_border']} !important;
 border-radius: 7px !important;
 box-shadow: none !important;
}}
div[data-testid="stMultiSelect"] [data-baseweb="tag"] *,
div[data-testid="stMultiSelect"] [data-baseweb="tag"] span {{
 color: {C['tag_text']} !important;
}}
div[data-testid="stMultiSelect"] [data-baseweb="tag"] svg {{
 fill: {C['tag_text']} !important;
 stroke: {C['tag_text']} !important;
 color: {C['tag_text']} !important;
}}
div[data-testid="stMultiSelect"] [data-baseweb="tag"] button {{
 background: transparent !important;
 color: {C['tag_text']} !important;
 border: 0 !important;
 box-shadow: none !important;
}}
div[data-testid="stMultiSelect"] [data-baseweb="tag"] [role="presentation"] {{
 background: transparent !important;
}}
[data-testid="stWidgetLabel"] *, [data-testid="stMarkdownContainer"] p {{ color:{C['text']} !important; }}
[data-baseweb="select"] * {{ color:{C['text']} !important; }}
[data-testid="stDataFrame"], [data-testid="stTable"] {{ background:{C['panel']} !important; }}
[data-testid="stDataFrame"] * {{ color:{C['text']} !important; }}
.hero {{
 background:linear-gradient(120deg, {C['panel2']}, {C['panel']});
 border:1px solid {C['border']}; border-left:5px solid {C['accent']};
 border-radius:16px; padding:26px 30px; margin-bottom:18px;
}}
.hero h1 {{ color:{C['text']} !important; margin-bottom:5px; }}
.hero p {{ color:{C['muted']} !important; }}
div[data-testid="stExpander"] {{ background:{C['panel']} !important; border:1px solid {C['border']} !important; }}
hr {{ border-color:{C['border']} !important; }}
@media(max-width:700px) {{
 .block-container {{padding:1rem .75rem 2rem .75rem;}}
 .hero {{padding:18px 16px;}}
 h1 {{font-size:1.55rem !important;}}
 [data-testid="stMetric"] {{padding:9px !important;}}
 [data-testid="stMetricValue"] {{font-size:1.15rem !important;}}
}}
</style>
""", unsafe_allow_html=True)

plt.rcParams.update({
    "figure.facecolor": C["bg"], "axes.facecolor": C["panel"],
    "axes.edgecolor": C["border"], "axes.labelcolor": C["text"],
    "text.color": C["text"], "xtick.color": C["muted"],
    "ytick.color": C["muted"], "grid.color": C["grid"],
    "legend.facecolor": C["panel"], "legend.edgecolor": C["border"],
    "savefig.facecolor": C["bg"]
})

# ---------------------------- Data layer ----------------------------
DATA_URLS = {
    "MTB": "https://huggingface.co/datasets/opendoc-pakistan/pakistan_government_securities_auctions/resolve/main/data/processed/tbill_weighted_average_yields.csv",
    "PIB": "https://huggingface.co/datasets/opendoc-pakistan/pakistan_government_securities_auctions/resolve/main/data/processed/pib_weighted_average_yields.csv",
}
SBP_TB_XLSX = "https://www.sbp.org.pk/assets/document/tb.xlsx"
SBP_PIB_XLSX = "https://www.sbp.org.pk/assets/document/Pakinvestbonds.xlsx"

@st.cache_data(ttl=6*60*60, show_spinner=False)
def load_official_archive():
    frames = []
    errors = []
    for instrument, url in DATA_URLS.items():
        try:
            df = pd.read_csv(url)
            df.columns = [str(c).strip().lower() for c in df.columns]
            date_col = next((c for c in df.columns if c in ["auction_date","date","settlement_date"]), None)
            tenor_col = next((c for c in df.columns if "tenor" in c or "maturity" in c), None)
            yield_col = next((c for c in df.columns if "weighted_average_yield" in c or "yield_pct" in c or "cutoff_yield" in c), None)
            if not all([date_col, tenor_col, yield_col]):
                raise ValueError("The published CSV schema has changed.")
            out = pd.DataFrame({
                "Date": pd.to_datetime(df[date_col], errors="coerce"),
                "Instrument": instrument,
                "Tenor": df[tenor_col].astype(str).str.strip(),
                "Yield (%)": pd.to_numeric(df[yield_col], errors="coerce")
            })
            out = out.dropna(subset=["Date","Yield (%)"])
            out = out[(out["Yield (%)"] > 0) & (out["Yield (%)"] < 100)]
            frames.append(out)
        except Exception as exc:
            errors.append(f"{instrument}: {exc}")
    if not frames:
        raise RuntimeError("Could not load the published Pakistan auction-history archive. " + " | ".join(errors))
    data = pd.concat(frames, ignore_index=True)
    data = data.drop_duplicates(["Date","Instrument","Tenor"]).sort_values("Date")
    return data, errors

def tenor_label(value):
    s = str(value).strip().lower().replace(" ", "")
    aliases = {
        "1month":"1M","1-month":"1M","1m":"1M",
        "3month":"3M","3-month":"3M","3m":"3M",
        "6month":"6M","6-month":"6M","6m":"6M",
        "12month":"12M","12-month":"12M","12m":"12M","1year":"1Y","1-year":"1Y",
        "2year":"2Y","2-year":"2Y","3year":"3Y","3-year":"3Y",
        "5year":"5Y","5-year":"5Y","10year":"10Y","10-year":"10Y",
        "15year":"15Y","15-year":"15Y","20year":"20Y","20-year":"20Y",
        "30year":"30Y","30-year":"30Y"
    }
    return aliases.get(s, str(value).strip())

def fmt_pct(v):
    return "—" if pd.isna(v) else f"{v:.2f}%"

# Families are listed separately from data availability so users can see the
# full Pakistan government-securities universe without mistaking missing data
# for an application error. Only MTB and the combined PIB archive are loaded.
INSTRUMENT_FAMILIES = {
    "MTB": "Market Treasury Bills (MTB)",
    "PIB": "Pakistan Investment Bonds (PIB — combined archive)",
    "PIB Fixed": "PIB — Fixed Rate",
    "PIB Floating": "PIB — Floating Rate",
    "GIS FRR": "Government Ijara Sukuk — Fixed Rental Rate (FRR)",
    "GIS VRR": "Government Ijara Sukuk — Variable Rental Rate (VRR)",
}
FAMILY_DATA_STATUS = {
    "MTB": "Historical auction-yield observations are connected.",
    "PIB": "Historical PIB auction-yield observations are connected; the archive does not reliably separate fixed and floating PIB subtypes.",
    "PIB Fixed": "Separate fixed-rate PIB history is not yet connected.",
    "PIB Floating": "Separate floating-rate PIB history is not yet connected.",
    "GIS FRR": "GIS fixed-rental-rate historical series is not yet connected.",
    "GIS VRR": "GIS variable-rental-rate historical series is not yet connected.",
}

def draw_market_chart(df, title, y_col="Yield (%)", moving_average=False):
    fig, ax = plt.subplots(figsize=(10, 4.2))
    colors = [C["accent"], C["accent2"], C["positive"], "#C084FC", "#F28B82"]
    for i, (name, part) in enumerate(df.groupby("Tenor", sort=False)):
        part = part.sort_values("Date")
        ax.plot(part["Date"], part[y_col], marker="o", markersize=3.2,
                linewidth=2.0, label=str(name), color=colors[i % len(colors)])
        if moving_average and len(part) >= 3:
            ax.plot(part["Date"], part[y_col].rolling(3, min_periods=2).mean(),
                    linewidth=1.2, linestyle="--", alpha=.75, color=colors[i % len(colors)])
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", pad=12)
    ax.set_ylabel("Auction yield (% per annum)")
    ax.set_xlabel("Auction date")
    ax.grid(True, alpha=.65, linestyle="--")
    ax.legend(ncol=min(5, max(1, df["Tenor"].nunique())), frameon=True)
    ax.margins(x=.02)
    fig.autofmt_xdate()
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

# ---------------------------- Navigation ----------------------------
st.sidebar.markdown("## BOND YIELD")
st.sidebar.caption("PAKISTAN BOND MARKET ANALYTICS")
page = st.sidebar.radio("WORKSPACE", [
    "Market dashboard", "Historical market trends", "Yield curve",
    "Bond valuation calculator", "Portfolio builder", "Auction data explorer",
    "Beginner glossary"
])
st.sidebar.markdown("---")
st.sidebar.caption("Pakistan government securities • PKR market")
st.sidebar.caption("Educational analysis only; not a trading platform.")

st.markdown(f"""
<div class="hero">
<h1>Bond Yield</h1>
<p>Pakistan Bond Market Analytics • Explore yields, auction history, valuation and fixed-income portfolios.</p>
</div>
""", unsafe_allow_html=True)

try:
    market, load_errors = load_official_archive()
    market["Tenor"] = market["Tenor"].map(tenor_label)
    if load_errors:
        st.info("Some published data files are currently unavailable: " + " | ".join(load_errors))
    data_loaded = True
except Exception as exc:
    market = pd.DataFrame(columns=["Date","Instrument","Tenor","Yield (%)"])
    data_loaded = False
    st.warning("Historical auction data is temporarily unavailable.")
    st.info("No figures have been fabricated. Check your internet connection or retry when the published Pakistan data archive is reachable. Details: " + str(exc))

# ---------------------------- Dashboard ----------------------------
if page == "Market dashboard":
    st.subheader("Pakistan government securities — market snapshot")
    if data_loaded and not market.empty:
        latest_date = market["Date"].max()
        latest_all = market[market["Date"] == latest_date]
        mtb = market[market["Instrument"] == "MTB"]
        pib = market[market["Instrument"] == "PIB"]
        latest_mtb = mtb.sort_values("Date").groupby("Tenor").tail(1)
        latest_pib = pib.sort_values("Date").groupby("Tenor").tail(1)
        latest_3m = latest_mtb[latest_mtb["Tenor"].str.contains("3", case=False, na=False)]
        latest_10y = latest_pib[latest_pib["Tenor"].str.contains("10", case=False, na=False)]
        overall_latest = market.sort_values("Date").iloc[-1]
        obs_count = len(market)
        min_date = market["Date"].min()
        c1,c2,c3,c4 = st.columns(4)
        c1.metric("Latest published yield", fmt_pct(overall_latest["Yield (%)"]), help=f"{overall_latest['Instrument']} • {overall_latest['Tenor']} • {overall_latest['Date'].date()}")
        c2.metric("Latest 3M T-bill yield", fmt_pct(latest_3m.iloc[-1]["Yield (%)"]) if not latest_3m.empty else "—")
        c3.metric("Latest 10Y PIB yield", fmt_pct(latest_10y.iloc[-1]["Yield (%)"]) if not latest_10y.empty else "—")
        c4.metric("Historical observations", f"{obs_count:,}")
        st.caption(f"Latest source observation: {latest_date.date()}  |  Historical coverage: {min_date.date()} to {latest_date.date()}  |  Values are auction observations, not live intraday quotes.")
        # Latest by instrument and tenor
        st.subheader("Latest available auction yields")
        summary = market.sort_values("Date").groupby(["Instrument","Tenor"], as_index=False).tail(1)
        summary = summary.sort_values(["Instrument","Tenor"])[["Instrument","Tenor","Date","Yield (%)"]]
        summary["Yield (%)"] = summary["Yield (%)"].map(lambda x: f"{x:.4f}%")
        st.dataframe(summary, use_container_width=True, hide_index=True)
        st.subheader("Recent market movement")
        instrument_choice = st.selectbox("Instrument family", list(INSTRUMENT_FAMILIES), format_func=lambda x: INSTRUMENT_FAMILIES[x], key="dashboard_family")
        st.caption(FAMILY_DATA_STATUS[instrument_choice])
        source_instrument = "PIB" if instrument_choice in ("PIB Fixed", "PIB Floating") else instrument_choice
        recent = market[market["Instrument"] == source_instrument].copy() if source_instrument in ("MTB", "PIB") else market.iloc[0:0].copy()
        if not recent.empty:
            tenor_choices = sorted(recent["Tenor"].unique().tolist())
            selected = st.multiselect("Yield series / tenors", tenor_choices, default=tenor_choices[:min(4,len(tenor_choices))], key="dashboard_tenors")
            recent = recent[recent["Tenor"].isin(selected)]
            recent = recent[recent["Date"] >= (latest_date - pd.DateOffset(years=3))]
            if not recent.empty:
                draw_market_chart(recent, f"{INSTRUMENT_FAMILIES[instrument_choice]} auction-yield trend — latest 3 years", moving_average=True)
        else:
            st.info("This family is available in the instrument menu, but its separate historical yield series is not connected yet. No simulated data is displayed.")
        # numeric data-quality/coverage row
        a,b,c = st.columns(3)
        a.metric("MTB observations", f"{len(mtb):,}")
        b.metric("PIB observations", f"{len(pib):,}")
        c.metric("Tenors represented", f"{market['Tenor'].nunique():,}")
        st.caption("Source lineage: SBP government-securities auction workbooks, normalized in the OpenDoc Pakistan historical archive. Auction yields are not secondary-market daily prices.")
    else:
        st.warning("No verified Pakistan auction observations are currently available. No market values are fabricated.")

# ---------------------------- Historical trends ----------------------------
elif page == "Historical market trends":
    st.header("Historical auction-yield trends")
    st.write("Track how accepted auction yields changed over time. Each point represents a published Pakistan government-security auction observation.")
    if data_loaded and not market.empty:
        instrument = st.selectbox("Instrument family", list(INSTRUMENT_FAMILIES), format_func=lambda x: INSTRUMENT_FAMILIES[x], key="history_family")
        st.caption(FAMILY_DATA_STATUS[instrument])
        source_instrument = "PIB" if instrument in ("PIB Fixed", "PIB Floating") else instrument
        subset = market[market["Instrument"] == source_instrument].copy() if source_instrument in ("MTB", "PIB") else market.iloc[0:0].copy()
        if not subset.empty:
            tenors = sorted(subset["Tenor"].unique())
            chosen = st.multiselect("Tenor series", tenors, default=tenors[:min(5,len(tenors))])
            period = st.selectbox("Historical time range", ["1 year","3 years","5 years","10 years","All available history"], index=2)
            end = subset["Date"].max()
            years = {"1 year":1,"3 years":3,"5 years":5,"10 years":10}.get(period)
            if years:
                subset = subset[subset["Date"] >= end - pd.DateOffset(years=years)]
            subset = subset[subset["Tenor"].isin(chosen)]
            if subset.empty:
                st.info("No observations match this selection.")
            else:
                draw_market_chart(subset, f"{INSTRUMENT_FAMILIES[instrument]} auction yield history ({period})", moving_average=True)
                pivot = subset.pivot_table(index="Date", columns="Tenor", values="Yield (%)", aggfunc="last").sort_index()
                st.subheader("Numeric historical observations")
                st.dataframe(pivot.round(4), use_container_width=True)
                stats = subset.groupby("Tenor")["Yield (%)"].agg(["count","min","max","mean","last"])
                stats = stats.rename(columns={"count":"Observations","min":"Low (%)","max":"High (%)","mean":"Average (%)","last":"Latest (%)"})
                st.subheader("Period statistics")
                st.dataframe(stats.round(4), use_container_width=True)
                st.caption("Moving-average overlays are calculated from actual observations for the selected tenor. Missing auction dates remain missing; the app does not fill them with synthetic prices.")
    else:
        st.warning("Historical series cannot be displayed until the Pakistan archive is reachable.")

# ---------------------------- Yield curve ----------------------------
elif page == "Yield curve":
    st.header("Pakistan government securities yield curve")
    st.write("A yield curve compares yields across maturities. The curve below uses the most recent available auction observation for each tenor; it is not a daily PKRV secondary-market curve.")
    if data_loaded and not market.empty:
        inst = st.selectbox("Instrument family", list(INSTRUMENT_FAMILIES), format_func=lambda x: INSTRUMENT_FAMILIES[x], key="curve_family")
        st.caption(FAMILY_DATA_STATUS[inst])
        source_instrument = "PIB" if inst in ("PIB Fixed", "PIB Floating") else inst
        subset = market[market["Instrument"] == source_instrument].sort_values("Date").groupby("Tenor", as_index=False).tail(1).copy() if source_instrument in ("MTB", "PIB") else market.iloc[0:0].copy()
        subset = subset.sort_values("Date")
        if not subset.empty:
            fig, ax = plt.subplots(figsize=(9,4))
            ax.plot(subset["Tenor"], subset["Yield (%)"], marker="o", linewidth=2.6, color=C["accent"])
            for _, row in subset.iterrows():
                ax.annotate(f"{row['Yield (%)']:.2f}%", (row["Tenor"],row["Yield (%)"]), xytext=(0,9), textcoords="offset points", ha="center", color=C["text"], fontsize=9)
            ax.set_title(f"Latest available {INSTRUMENT_FAMILIES[inst]} auction yield by tenor", loc="left", fontweight="bold")
            ax.set_ylabel("Yield (% per annum)")
            ax.grid(True, linestyle="--", alpha=.6)
            fig.tight_layout()
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
            st.dataframe(subset[["Tenor","Date","Yield (%)"]].sort_values("Tenor"), use_container_width=True, hide_index=True)
            st.caption("Tenors can have different latest auction dates. The observation date is shown for each point so the curve's as-of dates are transparent.")
    else:
        st.info("A separate yield-curve history for this family is not connected yet. Select MTB or the combined PIB archive to view available observations.")

# ---------------------------- Bond valuation calculator ----------------------------
elif page == "Bond valuation calculator":
    st.header("Bond valuation and return calculator")
    st.info("This calculator estimates a bond's theoretical clean price from its cash flows and a user-entered required yield. It is not a quoted Pakistani secondary-market price.")
    c1,c2 = st.columns(2)
    with c1:
        face = st.number_input("Face value (PKR)", min_value=1.0, value=100000.0, step=1000.0)
        coupon = st.number_input("Annual coupon rate (%)", min_value=0.0, max_value=100.0, value=12.0, step=.25)/100
        years = st.number_input("Years to maturity", min_value=.25, max_value=50.0, value=5.0, step=.25)
    with c2:
        required = st.number_input("Required yield / YTM (%)", min_value=0.0, max_value=100.0, value=11.0, step=.25)/100
        frequency = st.selectbox("Coupon frequency", ["Annual","Semi-annual","Quarterly"], index=1)
        periods_per_year = {"Annual":1,"Semi-annual":2,"Quarterly":4}[frequency]
        periods = max(1, int(round(years*periods_per_year)))
        coupon_payment = face*coupon/periods_per_year
        period_yield = required/periods_per_year
        cashflows = np.repeat(coupon_payment, periods).astype(float)
        cashflows[-1] += face
        price = sum(cf/(1+period_yield)**(i+1) for i,cf in enumerate(cashflows))
        annual_income = face*coupon
        current_yield = annual_income/price if price else np.nan
        premium_discount = price-face
        d1,d2,d3 = st.columns(3)
        d1.metric("Estimated bond price", f"PKR {price:,.2f}")
        d2.metric("Current yield", fmt_pct(current_yield*100))
        d3.metric("Premium / discount", f"PKR {premium_discount:,.2f}")
        st.write(f"Coupon cash payment: **PKR {coupon_payment:,.2f}** per period • Total scheduled coupons: **PKR {coupon_payment*periods:,.2f}**")
        years_axis = np.arange(0, periods+1)
        discounted = [sum(cashflows[j]/(1+period_yield)**(j+1) for j in range(min(k,periods))) for k in years_axis]
        fig, ax = plt.subplots(figsize=(8,3.5))
        ax.plot(years_axis, discounted, marker="o", color=C["accent"], linewidth=2)
        ax.set_title("Cumulative present value of scheduled cash flows", loc="left")
        ax.set_xlabel("Coupon periods"); ax.set_ylabel("PKR")
        ax.grid(True, alpha=.6, linestyle="--")
        fig.tight_layout(); st.pyplot(fig, use_container_width=True); plt.close(fig)
    st.caption("Assumes fixed coupon payments, regular periods and repayment of face value at maturity. Taxes, fees, accrued interest, day-count conventions, and floating-rate reset mechanics are not included.")

# ---------------------------- Portfolio builder ----------------------------
elif page == "Portfolio builder":
    st.header("Fixed-income portfolio builder")
    st.write("Compare selected Pakistan government-security yield series. This is a historical yield-based comparison, not a full total-return optimization because auction yield observations are not daily bond total-return prices.")
    if data_loaded and not market.empty:
        st.caption("Family options with connected history are selectable here. Other Pakistan government-security families appear in the Historical Trends and Yield Curve menus with their data status.")
        instruments = sorted(market["Instrument"].unique())
        selected_inst = st.multiselect("Instrument families with available history", instruments, default=instruments, format_func=lambda x: INSTRUMENT_FAMILIES.get(x, x))
        sub = market[market["Instrument"].isin(selected_inst)].copy()
        sub["Series"] = sub["Instrument"].map(lambda x: "MTB" if x == "MTB" else "PIB") + " • " + sub["Tenor"]
        options = sorted(sub["Series"].unique())
        selected_series = st.multiselect("Yield series", options, default=options[:min(6,len(options))], help="Each option is an observed instrument-and-tenor auction-yield series. These are yields, not daily bond-price returns.")
        lookback = st.selectbox("Comparison period", ["1 year","3 years","5 years","All available"], index=1)
        if lookback != "All available":
            n_years = int(lookback.split()[0])
            sub = sub[sub["Date"] >= sub["Date"].max()-pd.DateOffset(years=n_years)]
        sub = sub[sub["Series"].isin(selected_series)]
        wide = sub.pivot_table(index="Date", columns="Series", values="Yield (%)", aggfunc="last").sort_index()
        if wide.shape[1] >= 2:
            st.subheader("Yield movement comparison")
            fig, ax = plt.subplots(figsize=(10,4))
            for col in wide.columns:
                ax.plot(wide.index, wide[col], marker=".", linewidth=1.8, label=col)
            ax.set_ylabel("Auction yield (%)"); ax.grid(True, alpha=.6, linestyle="--"); ax.legend(ncol=2)
            fig.autofmt_xdate(); fig.tight_layout()
            st.pyplot(fig, use_container_width=True); plt.close(fig)
            changes = wide.apply(lambda s: s.dropna().iloc[-1]-s.dropna().iloc[0] if s.notna().sum()>1 else np.nan)
            stats = pd.DataFrame({"First-to-last yield change (pp)":changes, "Latest yield (%)":wide.ffill().iloc[-1]})
            st.subheader("Numeric comparison")
            st.dataframe(stats.round(4), use_container_width=True)
            st.caption("Yield changes are percentage-point differences, not bond price returns. A rising yield generally pressures the market price of an existing fixed-rate bond, all else equal.")
        else:
            st.info("Choose at least two series with overlapping historical observations.")
    else:
        st.warning("Historical yield archive is unavailable.")

# ---------------------------- Auction explorer ----------------------------
elif page == "Auction data explorer":
    st.header("Auction data explorer")
    st.write("Inspect the underlying published auction observations and export the filtered dataset.")
    if data_loaded and not market.empty:
        c1,c2,c3 = st.columns(3)
        with c1:
            inst_filter = st.multiselect("Instrument", sorted(market["Instrument"].unique()), default=sorted(market["Instrument"].unique()))
        with c2:
            tenor_filter = st.multiselect("Tenor", sorted(market["Tenor"].unique()), default=sorted(market["Tenor"].unique()))
        with c3:
            min_date = market["Date"].min().date()
            max_date = market["Date"].max().date()
            date_range = st.date_input("Date range", value=(min_date,max_date), min_value=min_date, max_value=max_date)
        filtered = market[market["Instrument"].isin(inst_filter) & market["Tenor"].isin(tenor_filter)].copy()
        if isinstance(date_range, tuple) and len(date_range)==2:
            filtered = filtered[(filtered["Date"].dt.date>=date_range[0]) & (filtered["Date"].dt.date<=date_range[1])]
        st.metric("Rows in current selection", f"{len(filtered):,}")
        st.dataframe(filtered.sort_values("Date",ascending=False), use_container_width=True, hide_index=True)
        st.download_button("Download filtered CSV", filtered.to_csv(index=False).encode("utf-8"), "bond_yield_pakistan_auction_history.csv", "text/csv")
    else:
        st.warning("No historical auction observations to explore.")

# ---------------------------- Glossary ----------------------------
elif page == "Beginner glossary":
    st.header("Beginner glossary")
    glossary = [
        ("Bond","A debt security: an investor lends money to an issuer, which promises payments under stated terms."),
        ("Market Treasury Bill (MTB)","A short-term Government of Pakistan security, generally issued at a discount and redeemed at face value."),
        ("Pakistan Investment Bond (PIB)","A Government of Pakistan medium- or long-term debt security. Fixed- and floating-rate structures exist."),
        ("Government Ijara Sukuk (GIS)","A Shariah-compliant government security structured around an Ijara/lease arrangement."),
        ("Coupon","The stated interest payment on a fixed-coupon bond."),
        ("Yield to maturity (YTM)","The annualized return implied when a bond is held to maturity, assuming scheduled payments and reinvestment assumptions."),
        ("Cut-off yield","The yield corresponding to the accepted auction price at the cut-off point."),
        ("Weighted-average yield","The average accepted auction yield weighted by the accepted amount."),
        ("Face value","The principal amount repaid at maturity, subject to the issuer meeting its obligations."),
        ("Maturity","The date when the principal is due to be repaid."),
        ("Yield curve","A comparison of yields across different maturities."),
        ("Duration","A measure of a bond's sensitivity to interest-rate changes; modified duration approximates percentage price sensitivity."),
        ("Price-yield relationship","For a fixed-coupon bond, price generally moves opposite to its required market yield."),
        ("Premium","A bond price above its face value."),
        ("Discount","A bond price below its face value."),
        ("Primary market","The market where securities are issued, including government auctions."),
        ("Secondary market","The market where previously issued securities are traded between investors."),
        ("PKRV","Pakistan Revaluation Rates, a benchmark yield curve used by market participants to revalue government securities."),
        ("Percentage point","The arithmetic difference between two percentage rates; a move from 10% to 11% is one percentage point.")
    ]
    for term, definition in glossary:
        with st.expander(term):
            st.write(definition)
    st.info("Historical auction yields are not the same as daily secondary-market trading prices. A reliable analysis must identify which market measure is being shown.")

st.markdown("---")
st.caption("BOND YIELD • Pakistan bond-market learning and analysis • Data attribution: State Bank of Pakistan (SBP) / InvestPak historical auction publications, distributed in normalized form by OpenDoc Pakistan. No synthetic market observations are generated.")
st.caption("Educational prototype only. Historical observations and calculator outputs do not guarantee future performance.")
