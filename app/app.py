from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

GOLD, VIOLET, MINT, ROSE, CARD, TEXT = "#4DA3FF", "#1E2A4A", "#2EE6A6", "#FF5C8A", "#0F1424", "#F2F5FF"
BLUE, DIM, PINK = GOLD, "#243152", "#B14DFF"

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;700;800&display=swap');
.stApp {{background:#080B14}} header[data-testid="stHeader"] {{background:transparent}}
[data-testid="stSidebar"] {{background:#0B0F1D; border-right:1px solid #182038}}
.stApp p, .stApp label, h1, h2, h3, .card, .brand, table {{font-family:'Plus Jakarta Sans',sans-serif !important}}
h1 {{font-size:1.7rem !important; font-weight:600 !important}}
[data-testid="stSidebar"] [role="radiogroup"] label {{width:100%; padding:9px 14px; border-radius:10px}}
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {{display:none}}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{background:linear-gradient(90deg,#1565E8,#2F8BFF)}}
[class*="st-key-box"] {{background:{CARD}; border:1px solid #1C2540; border-radius:14px; padding:16px}}
.cards {{display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:12px; margin-bottom:14px}}
.card {{background:linear-gradient(135deg,#16213F,{CARD} 70%); border:1px solid #22305A; border-radius:14px; padding:14px 16px}}
.card small {{color:#8791B3}} .card b {{display:block; font-size:2rem; font-weight:800; letter-spacing:-.03em; margin:2px 0}}
.brand {{display:flex; align-items:center; gap:10px; font-weight:600; font-size:1.25rem; margin-bottom:10px}}
.even {{background:linear-gradient(125deg,#1E63FF,#7B3CFF 55%,#E04DC0); border-radius:16px; padding:18px 20px; margin-bottom:14px}}
.even b {{display:block; font-size:2.4rem; font-weight:600}}
.receipt {{background:{CARD}; border:1px solid #22305A; border-radius:14px; padding:14px 16px; margin-bottom:12px; font-family:'Plus Jakarta Sans',sans-serif}}
.receipt div {{display:flex; justify-content:space-between; color:#A9B2D0; font-size:.88rem; padding:2px 0}}
.receipt .total {{border-top:1px solid #2A365F; margin-top:8px; padding-top:8px; color:white; font-weight:600; font-size:1.1rem}}
.bar-label {{display:flex; justify-content:space-between; font-size:.85rem; color:#A9B2D0; margin:8px 0 5px}}
.bar {{height:12px; border-radius:9px; background:#B14DFF55; margin-bottom:6px; overflow:hidden}}
.bar i {{display:block; height:100%; background:linear-gradient(90deg,#1E63FF,#4DA3FF); border-radius:9px}}
</style>""", unsafe_allow_html=True)

OWL = f"""<svg width="42" height="42" viewBox="0 0 42 42"><path d="M5 6l9 4h14l9-4v20a16 14 0 0 1-32 0z" fill="{VIOLET}"/>
<circle cx="14" cy="20" r="7" fill="white"/><circle cx="28" cy="20" r="7" fill="white"/>
<circle cx="14" cy="20" r="3" fill="#0A0E24"/><circle cx="28" cy="20" r="3" fill="#0A0E24"/>
<path d="M18 27h6l-3 5z" fill="{GOLD}"/></svg>"""


@st.cache_data
def load():
    return pd.read_parquet(Path(__file__).parent / "orders.parquet")


def money(x):
    return f"-₹{abs(x):,.2f}" if x < 0 else f"₹{x:,.2f}"


def spark(values, colour):
    lo, span = values.min(), (values.max() - values.min()) or 1
    pts = " ".join(f"{i * 100 / max(len(values) - 1, 1):.1f},{28 - 24 * (v - lo) / span:.1f}"
                   for i, v in enumerate(values))
    return (f'<svg width="100%" height="32" viewBox="0 0 100 32" preserveAspectRatio="none"><polyline '
            f'points="{pts}" fill="none" stroke="{colour}" stroke-width="2" vector-effect="non-scaling-stroke"/></svg>')


def draw(fig, title, height=340):
    fig.update_layout(title=title, height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#A9B2D0", family="Plus Jakarta Sans", size=14), margin=dict(l=60, r=20, t=60, b=50))
    st.plotly_chart(fig, width="stretch", theme=None)


def receipt(df, title):
    lines = [("Our 22% cut", df.commission.mean()), ("Delivery fee", df.fee.mean()),
             ("Rider", -df.rider.mean()), ("Packaging", -7), ("Night store", -df.store_cost.mean())]
    body = "".join(f"<div><span>{n}</span><span>{money(v)}</span></div>" for n, v in lines)
    st.markdown(f'<div class="receipt"><b>{title}</b><br><br>{body}<div class="total"><span>You keep</span>'
                f'<span>{money(df.margin.mean())}</span></div></div>', unsafe_allow_html=True)


data = load()
with st.sidebar:
    st.markdown(f'<div class="brand">{OWL}Night Owl</div>', unsafe_allow_html=True)
    page = st.radio("Menu", ["Overview", "Cities and stores", "Experiment"])
    cities = st.multiselect("City", sorted(data.city.unique()), placeholder="All cities")
    bands = {"12–4 AM": range(0, 4), "4 AM–12 PM": range(4, 12), "12–6 PM": range(12, 18), "6 PM–12 AM": range(18, 24)}
    picked = st.multiselect("Hour band", list(bands), placeholder="All day")
    first, last = st.select_slider("Weeks (nights open in week 9)", list(range(1, 17)), value=(9, 16))
    group = st.selectbox("Experiment group", ["Everyone", "free_delivery", "control", "not assigned"])

view = data[data.week.between(first, last)]
if cities:
    view = view[view.city.isin(cities)]
if picked:
    view = view[view.hour.isin([h for p in picked for h in bands[p]])]
if group != "Everyone":
    view = view[view.group == group]

st.title("Home" if page == "Overview" else page)
if view.empty:
    st.info("No orders match these filters. Widen the weeks or clear a filter.")
    st.stop()
night, day = view[view.hour < 4], view[view.hour >= 4]

if page == "Overview":
    w = view.groupby("week")
    repeat = (view.customer.value_counts() >= 2).mean()
    cards = [
        ("Orders", f"{len(view):,}", w.size(), BLUE),
        ("GMV", f"₹{view.gmv.sum() / 1e7:.2f} cr", w.gmv.sum(), MINT),
        ("Average order", f"₹{view.gmv.mean():.0f}", w.gmv.mean(), GOLD),
        ("Margin per order", money(view.margin.mean()), w.margin.mean(), ROSE),
        ("Repeat rate", f"{repeat:.1%}", w.customer.apply(lambda c: (c.value_counts() >= 2).mean()), PINK),
        ("On time", f"{view.on_time.mean():.1%}", w.on_time.mean(), MINT)]
    st.markdown('<div class="cards">' + "".join(
        f'<div class="card"><small>{n}</small><b>{v}</b>{spark(s, c)}</div>' for n, v, s, c in cards) + "</div>",
        unsafe_allow_html=True)

    main, rail = st.columns([2.4, 1])
    hourly = view.groupby("hour").margin.mean()
    with main:
        with st.container(key="box_hours"):
            hrs = list(hourly.index)
            fig = go.Figure()
            for width, fade in [(14, .10), (8, .18)]:  # soft glow under the line
                fig.add_scatter(x=hrs, y=hourly, mode="lines", line=dict(color=f"rgba(77,163,255,{fade})", width=width, shape="spline", smoothing=.6), hoverinfo="skip")
            fig.add_scatter(x=hrs, y=hourly, mode="lines+markers", fill="tozeroy", fillcolor="rgba(77,163,255,.14)",
                line=dict(color=BLUE, width=3, shape="spline", smoothing=.6),
                marker=dict(size=9, color=[ROSE if m < 0 else MINT for m in hourly], line=dict(color=CARD, width=2)),
                hovertemplate="%{x}:00<br>₹%{y:.2f} per order<extra></extra>")
            fig.add_vrect(x0=-.5, x1=3.5, fillcolor=PINK, opacity=.12, line_width=0, annotation_text="☾ Night", annotation_position="top left")
            for part, pick in [(hourly[hourly.index < 4], "idxmin"), (hourly[hourly.index >= 4], "idxmax")]:
                if len(part):
                    h = getattr(part, pick)()
                    fig.add_annotation(x=h, y=part[h], text=f"<b>{money(part[h])}</b>", bgcolor="white", borderpad=6,
                                       font=dict(color="#0B0F1D"), ax=25, ay=-38, arrowcolor="white")
            fig.update_xaxes(tickvals=list(range(0, 24, 3)), ticktext=["12 AM", "3 AM", "6 AM", "9 AM", "12 PM", "3 PM", "6 PM", "9 PM"], showgrid=False, zeroline=False)
            fig.update_yaxes(gridcolor="#182038", tickprefix="₹", zerolinecolor="#4A567F")
            fig.update_layout(showlegend=False)
            draw(fig, "What one order earns, hour by hour", 420)
        with st.container(key="box_table"):
            st.markdown("**City summary**")
            v = view.assign(night=view.hour < 4)
            t = v.groupby("city").agg(Orders=("gmv", "size"), GMV=("gmv", "sum"), Margin=("margin", "mean"), Night=("night", "mean"))
            t["GMV"] = t.GMV.map(lambda x: f"₹{x / 1e7:.2f} cr")
            t["Margin"] = t.Margin.map(money)
            t["Night"] = t.Night.map("{:.1%}".format)
            st.dataframe(t.rename(columns={"Margin": "Margin / order", "Night": "Night share"}), width="stretch")
    with rail:
        opened = night[night.week >= 9]
        if len(opened) and (opened.margin + opened.store_cost).mean() > 0:
            need = 2300 / (opened.margin + opened.store_cost).mean()
            st.markdown(f'<div class="even">Break-even per store<b>{need:.0f} orders</b>each night</div>', unsafe_allow_html=True)
        with st.container(key="box_share"):
            st.markdown("**Night v. day**")
            for label in ["Orders", "Sales value"]:
                share = (view.hour < 4).mean() if label == "Orders" else view[view.hour < 4].gmv.sum() / view.gmv.sum()
                st.markdown(f'<div class="bar-label"><span>{label}</span><span>{share:.1%} night</span></div>'
                            f'<div class="bar"><i style="width:{share:.1%}"></i></div>', unsafe_allow_html=True)
        if len(night):
            receipt(night, "Night order")
        if len(day):
            receipt(day, "Day order")

elif page == "Cities and stores":
    v = view.assign(period=(view.hour < 4).map({True: "Night", False: "Day"}))
    by_city = v.pivot_table(index="city", columns="period", values="margin", aggfunc="mean")
    main_col = "Night" if "Night" in by_city else "Day"
    by_city = by_city.sort_values(main_col)

    st.markdown('<div class="cards">' + "".join(
        f'<div class="card"><small>{city}</small><b style="color:{ROSE if r[main_col] < 0 else MINT}">'
        f'{money(r[main_col])}</b><small>per {main_col.lower()} order</small></div>'
        for city, r in by_city.iterrows()) + "</div>", unsafe_allow_html=True)

    with st.container(key="box_city"):
        fig = go.Figure()
        for period, colour in [("Night", BLUE), ("Day", PINK)]:
            if period in by_city:
                fig.add_bar(x=by_city.index, y=by_city[period], name=period, text=[money(x) for x in by_city[period]],
                            textposition="outside", cliponaxis=False, marker=dict(color=colour, cornerradius=6))
        fig.update_yaxes(gridcolor="#182038", tickprefix="₹", zerolinecolor="#8791B3")
        fig.update_layout(bargap=.35, legend=dict(orientation="h", y=-.15))
        draw(fig, "Margin per order by city", 400)

    with st.container(key="box_stores"):
        city = st.selectbox("See the stores in", list(by_city.index))
        rows = v[v.city == city]
        t = rows.pivot_table(index="store_id", columns="period", values="margin", aggfunc="mean")
        if "Night" in t:
            t = t.sort_values("Night")
            t.insert(0, "Status", ["Losing at night" if x < 0 else "Earning at night" if x > 0 else "No night orders" for x in t.Night])
            t.insert(1, "Night orders", rows[rows.period == "Night"].groupby("store_id").size())
        for c in ["Night", "Day"]:
            if c in t:
                t[c] = t[c].map(lambda x: money(x) if pd.notna(x) else "–")
        t.index.name = "Store"
        st.dataframe(t.rename(columns={"Night": "Night margin / order", "Day": "Day margin / order"}), width="stretch")
    opened = night[night.week >= 9]
    if len(opened):
        earns = (opened.margin + opened.store_cost).mean()
        cost = st.slider("Cost to run one store for a night (₹)", 500, 3000, 2300, 100)
        if earns > 0:
            st.metric("Night orders each store needs to break even", f"{cost / earns:.0f}")

else:
    st.write("All eight launch weeks. The filters don’t change this page.")
    st.markdown('<div class="cards">' + "".join(
        f'<div class="card"><small>{n}</small><b>{v}</b><small>{s}</small></div>' for n, v, s in [
            ("Lift in night orders", "+14.85%", "0.747 vs 0.650 per user"),
            ("Night margin per user", "₹27.82", "₹40.30 without free delivery, before store cost"),
            ("Verdict", "Stop it", "Keep Bengaluru and Mumbai on trial")]) + "</div>", unsafe_allow_html=True)
    test = data[(data.week >= 9) & (data.hour < 4) & (data.group != "not assigned")]
    counts = pd.crosstab(test.week - 8, test.group)
    lift = 100 * ((counts.free_delivery / 21098) / (counts.control / 20902) - 1)  # users per group
    with st.container(key="box_lift"):
        draw(go.Figure(go.Scatter(x=lift.index, y=lift, fill="tozeroy", mode="lines+markers",
                                  line=dict(color=GOLD, width=4, shape="spline"))),
             "The free delivery lift faded away (% lift by week since launch)", 380)
