from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

GOLD, CORAL, MINT, LILAC, CARD, INK = "#FFC33C", "#FF5C7A", "#2FE3B0", "#A99BFF", "#211B54", "#FFFFFF"

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Sora:wght@600;800&display=swap');
.stApp {{background:linear-gradient(180deg,#2A1E6B 0,#130F36 520px)}}
header[data-testid="stHeader"] {{background:transparent}}
.block-container {{max-width:1250px; padding-top:2.5rem}}
[data-testid="stSidebar"] {{background:#0E0B2A}}
.stApp p, .stApp label, .hero, .tile {{font-family:'DM Sans',sans-serif !important; font-size:1.05rem}}
.hero {{position:relative; border-radius:28px; padding:34px 38px; margin-bottom:18px; overflow:hidden;
  background:radial-gradient(circle at 88% 30%, #FFE29A 0 52px, rgba(255,210,90,.25) 54px 90px, transparent 92px),
  radial-gradient(#ffffff99 1px, transparent 1.6px) 0 0/47px 41px, linear-gradient(120deg,#4B2FC9,#1B1550)}}
.hero h2 {{font:800 clamp(1.7rem,3.6vw,3rem)/1.2 'Sora',sans-serif; color:white; max-width:78%; margin:0; padding:0}}
.hero h2 em {{font-style:normal; color:{GOLD}}}
.hero p {{color:#D9D4FF; margin:14px 0 0; max-width:70%}}
.tiles {{display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:16px; margin-bottom:18px}}
.tile {{border-radius:22px; padding:20px 24px; background:{CARD}; color:#C9C3F5; border-top:6px solid var(--c)}}
.tile b {{display:block; font:800 2.2rem 'Sora',sans-serif; color:var(--c); margin-top:6px}}
[class*="st-key-box"] {{background:{CARD}; border-radius:24px; padding:22px}}
</style>""", unsafe_allow_html=True)


@st.cache_data
def load():
    return pd.read_parquet(Path(__file__).parent / "orders.parquet")


def money(x):
    return f"-₹{abs(x):,.2f}" if x < 0 else f"₹{x:,.2f}"


def hero(title, note):
    st.markdown(f'<div class="hero"><h2>{title}</h2><p>{note}</p></div>', unsafe_allow_html=True)


def tiles(items):
    st.markdown('<div class="tiles">' + "".join(
        f'<div class="tile" style="--c:{c}">{n}<b>{v}</b></div>' for n, v, c in items) + "</div>", unsafe_allow_html=True)


def draw(key, fig, title, height=420):
    with st.container(key=f"box_{key}"):
        st.markdown(f"**{title}**")
        fig.update_layout(height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(family="DM Sans", size=15, color=INK), margin=dict(l=20, r=20, t=30, b=20))
        fig.update_xaxes(showgrid=False, automargin=True)
        fig.update_yaxes(showgrid=False, showticklabels=False, zerolinecolor="#8B82D6", zerolinewidth=2, automargin=True)
        st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})


def bars(x, y, colours, labels, **extra):
    return go.Bar(x=x, y=y, text=labels, textposition="outside", cliponaxis=False,
                  marker=dict(color=colours, cornerradius=10), **extra)


data = load()
with st.sidebar:
    st.markdown("## 🦉 Night Owl")
    page = st.radio("Page", ["Overview", "Cities and stores", "Experiment"])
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
if view.empty:
    st.info("No orders match these filters. Widen the weeks or clear a filter.")
    st.stop()
night = view[view.hour < 4]

if page == "Overview":
    if len(night):
        m = night.margin.mean()
        hero(f"Every night order {'loses' if m < 0 else 'earns'} <em>{money(abs(m))}</em>",
             "Midnight to 4 AM, for the filters you have picked. Is the habit worth the cost?")
    else:
        hero(f"Every order here earns <em>{money(view.margin.mean())}</em>", "No night orders in this selection.")
    repeat = (view.customer.value_counts() >= 2).mean()
    tiles([("Orders", f"{len(view):,}", LILAC), ("GMV", f"₹{view.gmv.sum() / 1e7:.2f} cr", GOLD),
           ("Average order", f"₹{view.gmv.mean():.0f}", MINT), ("Margin per order", money(view.margin.mean()), CORAL if view.margin.mean() < 0 else MINT),
           ("Repeat rate", f"{repeat:.1%}", LILAC), ("On time", f"{view.on_time.mean():.1%}", MINT)])
    h = view.groupby("hour").margin.mean()
    names = [f"{(i % 12) or 12}{'a' if i < 12 else 'p'}" for i in h.index]
    fig = go.Figure(bars(names, h, [CORAL if v < 0 else MINT for v in h], [f"{v:.0f}" for v in h]))
    draw("hours", fig, "Money made per order (₹), hour by hour. Red hours lose money; hours with no orders are not shown.")

elif page == "Cities and stores":
    if night.empty:
        st.info("Pick an hour band that includes 12–4 AM to compare night stores.")
        st.stop()
    by_city = night.groupby("city").margin.mean().sort_values()
    hero(f"<em>{by_city.index[0]}</em> has the weakest nights", "Night margin per order, after rider, packaging and store cost.")
    tiles([(c, money(v), CORAL if v < 0 else MINT) for c, v in by_city.items()])
    city = st.selectbox("Open a city", list(by_city.index))
    s = night[night.city == city].groupby("store_id").margin.mean().sort_values()
    draw("stores", go.Figure(bars(s.index.astype(str), s, [CORAL if v < 0 else MINT for v in s], [money(v) for v in s])),
         f"Night stores in {city}: margin per order", 380)
    opened = night[night.week >= 9]
    if len(opened):
        earns = (opened.margin + opened.store_cost).mean()
        cost = st.slider("Cost to run one store for a night (₹)", 500, 3000, 2300, 100)
        if earns > 0:
            tiles([("Orders each store needs per night to break even", f"{cost / earns:.0f}", GOLD),
                   ("Orders each store gets now, all cities", "33", LILAC)])

else:
    hero("Free delivery worked, then <em>wore off</em>", "All eight launch weeks. The filters don’t change this page.")
    tiles([("Lift in night orders per user", "+14.85%", MINT), ("Night margin per user with free delivery", "₹27.82", CORAL),
           ("Night margin per user without it", "₹40.30", MINT)])
    test = data[(data.week >= 9) & (data.hour < 4) & (data.group != "not assigned")]
    counts = pd.crosstab(test.week - 8, test.group)
    lift = (100 * ((counts.free_delivery / 21098) / (counts.control / 20902) - 1)).round() + 0  # users per group
    fig = go.Figure(bars([f"Week {w}" for w in lift.index], lift, GOLD, [f"{v:.0f}%" for v in lift]))
    draw("lift", fig, "Extra night orders from free delivery, week by week")
    hero("Verdict: <em>stop free delivery</em>", "Keep Bengaluru and Mumbai on trial. Pause or merge night stores in Hyderabad and Gurugram.")
