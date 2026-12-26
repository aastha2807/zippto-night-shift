from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ORANGE, RED, TEAL, GREY, CARD, INK = "#D9531E", "#C4364B", "#0F8B7E", "#8A8178", "#FFFDFA", "#2A231E"

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700&display=swap');
.stApp {{background:linear-gradient(140deg,#F9D5C4,#F4BFAE 55%,#F6CDB0)}}
header[data-testid="stHeader"] {{background:transparent}}
.block-container {{max-width:1150px; background:#FBF6F0; border-radius:22px; padding:2.2rem 2.4rem; margin:2.5rem auto;
  box-shadow:0 24px 60px rgba(120,60,30,.18)}}
[data-testid="stSidebar"] {{background:#F5EDE4; border-right:1px solid #E8DCCF}}
.stApp p, .stApp label, .stApp button, h1, h2, h3, .tile, .brand {{font-family:'Figtree',system-ui,sans-serif !important}}
h1 {{font-size:2.1rem !important; font-weight:700 !important; letter-spacing:-.02em; padding-bottom:0 !important}}
.brand {{font-weight:700; font-size:1.3rem; color:{INK}}}
.tiles {{display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:14px; margin:8px 0 16px}}
.tile {{background:{CARD}; border:1px solid #EADFD3; border-radius:14px; padding:14px 16px; color:{GREY}; font-size:.92rem}}
.tile b {{display:block; font-size:2rem; font-weight:700; color:{INK}; letter-spacing:-.02em; line-height:1.3}}
[class*="st-key-box"] {{background:{CARD}; border:1px solid #EADFD3; border-radius:14px; padding:18px}}
.verdict {{background:#2A231E; border-radius:16px; padding:22px 26px; margin:6px 0 16px}}
.verdict div, .verdict b {{color:#FBF6F0; font-family:'Figtree',system-ui,sans-serif}}
.verdict b {{display:block; font-size:1.45rem; margin-bottom:6px}}
.meter {{height:14px; border-radius:9px; background:#5A4C41; margin:14px 0 6px; overflow:hidden}}
.meter i {{display:block; height:100%; width:70%; background:#FF8A4C}}
</style>""", unsafe_allow_html=True)


@st.cache_data
def load():
    return pd.read_parquet(Path(__file__).parent / "orders.parquet")


def money(x):
    return f"-₹{abs(x):,.2f}" if x < 0 else f"₹{x:,.2f}"


def hero(title, note):
    st.title(title)
    st.caption(note)


def spark(v):
    lo, span = v.min(), (v.max() - v.min()) or 1
    pts = " ".join(f"{i * 100 / max(len(v) - 1, 1):.1f},{26 - 22 * (x - lo) / span:.1f}" for i, x in enumerate(v))
    return (f'<svg width="100%" height="34" viewBox="0 0 100 30" preserveAspectRatio="none">'
            f'<polygon points="0,30 {pts} 100,30" fill="#D9531E18"/><polyline points="{pts}" fill="none" '
            f'stroke="#D9531E" stroke-width="1.6" vector-effect="non-scaling-stroke"/></svg>')


def tiles(items):
    st.markdown('<div class="tiles">' + "".join(
        f'<div class="tile">{n}<b>{v}</b>{extra if isinstance(extra, str) and extra.startswith("<svg") else ""}</div>'
        for n, v, extra in items) + "</div>", unsafe_allow_html=True)


def draw(key, fig, title, height=380):
    with st.container(key=f"box_{key}"):
        st.markdown(f"**{title}**")
        fig.update_layout(height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font=dict(family="Figtree, sans-serif", size=13, color=INK), margin=dict(l=10, r=10, t=36, b=10),
                          legend=dict(orientation="h", y=1.12, x=1, xanchor="right"), hovermode="x unified")
        fig.update_xaxes(showgrid=False, zeroline=False, automargin=True, linecolor="#D9CDBF")
        fig.update_yaxes(gridcolor="#EFE6DC", zeroline=False, automargin=True)
        st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})


data = load()
with st.sidebar:
    st.markdown('<div class="brand">🦉 night owl</div>', unsafe_allow_html=True)
    cities = st.multiselect("City", sorted(data.city.unique()), placeholder="All cities")
    bands = {"12–4 AM": range(0, 4), "4 AM–12 PM": range(4, 12), "12–6 PM": range(12, 18), "6 PM–12 AM": range(18, 24)}
    picked = st.multiselect("Hour band", list(bands), placeholder="All day")
    first, last = st.select_slider("Weeks (nights open in week 9)", list(range(1, 17)), value=(9, 16))
    group = st.selectbox("Experiment group (control = paid delivery)", ["Everyone", "free_delivery", "control", "not assigned"])

page = st.radio("Page", ["Overview", "Cities and stores", "Experiment", "Bonus"], horizontal=True, label_visibility="collapsed")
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
        hero(f"Every night order {'loses' if m < 0 else 'earns'} {money(abs(m))}",
             "Midnight to 4 AM, for the filters you have picked. Is the habit worth the cost?")
    else:
        hero(f"Every order here earns {money(view.margin.mean())}", "No night orders in this selection.")
    st.markdown('<div class="verdict"><b>Verdict: stop free delivery. Keep nights on trial, not on trust.</b>'
                '<div>Trial Bengaluru and Mumbai with the fee back on. Pause or merge night stores in Hyderabad and Gurugram.</div>'
                '<div class="meter"><i></i></div><div>A night store gets about 33 orders a night. It needs 47 to break even. '
                '(All launch weeks, not filtered.)</div></div>', unsafe_allow_html=True)
    w = view.groupby("week")
    st.markdown("**Everything you have filtered, day and night together**")
    st.caption("The headline is night only. Unless you pick only night hours, these cards include day orders, which make money, so the profit here is higher. "
               "Profit means what Zippto keeps after rider, packaging and night store costs (also called margin). "
               "Each small line shows how the number changed week by week.")
    repeat = (view.customer.value_counts() >= 2).mean()
    tiles([("Orders", f"{len(view):,}", spark(w.size())), ("Total sales (GMV)", f"₹{view.gmv.sum() / 1e7:.2f} cr", spark(w.gmv.sum())),
           ("Average order value", f"₹{view.gmv.mean():.0f}", spark(w.gmv.mean())),
           ("Profit per order", money(view.margin.mean()), spark(w.margin.mean())),
           ("Customers who ordered 2+ times", f"{repeat:.1%}", spark(w.customer.apply(lambda c: (c.value_counts() >= 2).mean()))),
           ("Delivered on time", f"{view.on_time.mean():.1%}", spark(w.on_time.mean()))])
    h = view.groupby("hour").margin.mean().reindex(range(24))
    fig = go.Figure()
    fig.add_scatter(x=h.index, y=h, name="Profit per order", mode="lines+markers",
                    line=dict(color=ORANGE, width=2.5),
                    marker=dict(size=7, color=[RED if v < 0 else ORANGE for v in h]), hovertemplate="₹%{y:.2f}")
    fig.add_hline(y=0, line=dict(color=TEAL, width=1.5, dash="dash"), annotation_text="Break-even")
    fig.add_vrect(x0=-.4, x1=3.5, fillcolor=RED, opacity=.08, line_width=0, annotation_text="Night", annotation_position="top left")
    fig.update_xaxes(tickvals=list(range(0, 24, 3)), ticktext=["12 AM", "3 AM", "6 AM", "9 AM", "12 PM", "3 PM", "6 PM", "9 PM"])
    fig.update_yaxes(tickprefix="₹")
    draw("hours", fig, "Profit per order, hour by hour")
    st.caption("How to read: above the dashed line Zippto makes money on an order, below it Zippto loses money. "
               "The gap at 4 and 5 AM is because the data has no orders in those hours.")

elif page == "Cities and stores":
    if night.empty:
        st.info("Pick an hour band that includes 12–4 AM to compare night stores.")
        st.stop()
    by_city = night.groupby("city").margin.mean().sort_values()
    hero(f"{by_city.index[0]} has the weakest nights", "What Zippto keeps on one night order after rider, packaging and store cost. A minus sign means a loss.")
    tiles([(c, money(v), "") for c, v in by_city.items()])
    city = st.selectbox("Open a city", list(by_city.index))
    s = night[night.city == city].groupby("store_id").margin.mean().sort_values()
    fig = go.Figure(go.Bar(y=s.index.astype(str), x=s, orientation="h", width=.45, text=[money(v) for v in s],
                           textposition="outside", cliponaxis=False, marker=dict(color=RED if s.mean() < 0 else TEAL, cornerradius=6)))
    fig.update_xaxes(range=[min(s.min() * 1.35, -5), max(s.max() * 1.35, 5)], tickprefix="₹")
    draw("stores", fig, f"Profit per night order, stores in {city}", 90 + 55 * len(s))
    opened = night[night.week >= 9]
    if len(opened):
        earns = (opened.margin + opened.store_cost).mean()
        cost = st.slider("Cost to run one store for a night (₹)", 500, 3000, 2300, 100)
        if earns > 0:
            tiles([("Orders each store needs per night to break even", f"{cost / earns:.0f}", ""),
                   ("Orders each store gets now, all cities", "33", "")])

elif page == "Experiment":
    hero("Free delivery worked, then wore off", "All eight launch weeks. The filters don’t change this page.")
    tiles([("Extra night orders with free delivery", "+14.85%", ""), ("Night profit per user with free delivery (before store cost)", "₹27.82", ""),
           ("Night profit per user when they paid for delivery (before store cost)", "₹40.30", "")])
    test = data[(data.week >= 9) & (data.hour < 4) & (data.group != "not assigned")]
    counts = pd.crosstab(test.week - 8, test.group)
    fig = go.Figure()
    for col, name, size, colour, dash in [("free_delivery", "Free delivery", 21098, ORANGE, "solid"),
                                          ("control", "Paid delivery", 20902, GREY, "dot")]:  # users per group
        fig.add_scatter(x=[f"Week {w}" for w in counts.index], y=counts[col] / size, name=name, mode="lines+markers",
                        line=dict(color=colour, width=2.5, dash=dash), hovertemplate="%{y:.3f}")
    draw("lift", fig, "Night orders per user: the gap closes by week 8")
    st.caption("How to read: users were split at random. Half got free delivery, half paid as usual (the control group). "
               "The space between the two lines is the effect of free delivery.")
    hero("Verdict: stop free delivery", "Keep Bengaluru and Mumbai on trial. Pause or merge night stores in Hyderabad and Gurugram.")

else:
    hero("Beyond the brief", "Two extra checks on all the data. The filters don’t change this page.")
    d = data.assign(night=data.hour < 4, after=data.week >= 9)
    owls = set(d[d.night & d.after].customer)
    day = d[~d.night]
    counts = day.groupby(["customer", "after"]).size().unstack(fill_value=0)
    counts = counts.reindex(d.customer.unique(), fill_value=0)
    avg = counts.groupby(counts.index.isin(owls)).mean() / 8  # day orders per user per week
    change = 100 * (avg[True] / avg[False] - 1)
    st.subheader("Do night users also order more in the day?")
    tiles([("Night users: change in weekly day orders", f"{change[True]:+.1f}%", ""),
           ("Everyone else: change in weekly day orders", f"{change[False]:+.1f}%", ""),
           ("Do night users order more in the day?", "No", "")])
    st.caption("Day orders barely moved for either group after launch. This compares users who chose to order at night with those who didn’t, so it shows a link, not proof of cause.")

    weekly = d[d.night & d.after].groupby("week").size()
    weekly.index = weekly.index - 8
    slope, start = np.polyfit(weekly.index, weekly.values, 1)
    spread = 1.96 * np.std(weekly.values - (slope * weekly.index + start), ddof=2)
    ahead = np.arange(9, 13)
    guess = slope * ahead + start
    fig = go.Figure()
    fig.add_scatter(x=ahead, y=guess + spread, mode="lines", line_width=0, showlegend=False, hoverinfo="skip")
    fig.add_scatter(x=ahead, y=guess - spread, mode="lines", line_width=0, fill="tonexty", fillcolor="rgba(217,83,30,.15)", name="Likely range")
    fig.add_scatter(x=weekly.index, y=weekly, name="Actual", line=dict(color=INK, width=2.5))
    fig.add_scatter(x=ahead, y=guess, name="Forecast", line=dict(color=ORANGE, width=2.5, dash="dash"))
    fig.update_xaxes(title="Week since launch")
    draw("forecast", fig, "Night orders per week: the next four weeks")
    st.caption("How to read: the solid line is what happened, the dashed line is the estimate, and the shaded area is where it could reasonably land.")
    st.caption("A straight-line trend on eight weeks of data. The range is rough, and an end to free delivery or a holiday would break it.")

    st.subheader("Ask the data")
    st.caption("A simple keyword search over the numbers, not an AI model. Try: night profit in Mumbai, or day orders in Hyderabad. Covers the launch weeks.")
    q = st.text_input("Your question").lower()
    if q:
        metrics = {"profit": ("Profit per order", lambda x: money(x.margin.mean())), "margin": ("Profit per order", lambda x: money(x.margin.mean())),
                   "average": ("Average order value", lambda x: money(x.gmv.mean())), "sales": ("Total sales", lambda x: money(x.gmv.sum())),
                   "on time": ("Delivered on time", lambda x: f"{x.on_time.mean():.1%}"), "order": ("Orders", lambda x: f"{len(x):,}")}
        found = next((v for k, v in metrics.items() if k in q), None)
        if not found:
            st.info("I can answer about profit, average order, sales, on time or orders.")
        else:
            x, scope = data[data.week >= 9], []
            for c in data.city.unique():
                if c.lower() in q:
                    x = x[x.city == c]
                    scope.append(c)
            if "night" in q:
                x, scope = x[x.hour < 4], scope + ["night"]
            elif "day" in q:
                x, scope = x[x.hour >= 4], scope + ["day"]
            if len(scope) and len(x):
                st.success(f"{found[0]} ({', '.join(scope)}): {found[1](x)}")
            else:
                st.success(f"{found[0]} (all cities, all hours): {found[1](x)}")
