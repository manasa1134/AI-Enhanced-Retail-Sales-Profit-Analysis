"""Custom HTML / CSS / JavaScript UI pieces for the Streamlit dashboard.

* ``APP_CSS``            - global CSS theme injected with ``st.markdown``.
* ``hero_html``          - gradient header banner.
* ``kpi_cards_html``     - KPI cards.
* ``insights_html``      - calculated business insights as cards.
* ``forecast_cards_html``- forecast results as cards.
* ``charts_html``        - self-contained interactive charts (vanilla JS + SVG,
                           no CDN or extra Python packages) for ``components.html``.
"""
import html
import json

import pandas as pd

# Height (px) to give the charts component in ``components.html``.
CHARTS_HEIGHT = 1370

APP_CSS = """<style>
.block-container{padding-top:1.2rem;max-width:1400px;}
.rs-hero{background:linear-gradient(120deg,#312e81 0%,#4f46e5 45%,#0ea5e9 100%);color:#fff;border-radius:18px;padding:26px 30px;margin:0 0 18px;box-shadow:0 10px 30px rgba(79,70,229,.25);}
.rs-hero-title{font-size:1.9rem;font-weight:800;line-height:1.2;margin:0 0 6px;color:#fff;}
.rs-hero-sub{margin:0;opacity:.92;font-size:1rem;color:#fff;}
.rs-chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px;}
.rs-chip{background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.3);padding:4px 12px;border-radius:999px;font-size:.82rem;color:#fff;}
.rs-kpis{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px;margin:6px 0 8px;}
@media(max-width:1100px){.rs-kpis{grid-template-columns:repeat(2,minmax(0,1fr));}}
.rs-kpi{background:#fff;border:1px solid #e5e7eb;border-left:5px solid var(--c,#4f46e5);border-radius:16px;padding:16px 18px;box-shadow:0 2px 10px rgba(15,23,42,.06);display:flex;gap:14px;align-items:center;transition:transform .15s ease,box-shadow .15s ease;}
.rs-kpi:hover{transform:translateY(-2px);box-shadow:0 8px 22px rgba(15,23,42,.12);}
.rs-kpi-icon{font-size:1.6rem;width:46px;height:46px;border-radius:12px;display:flex;align-items:center;justify-content:center;background:color-mix(in srgb,var(--c,#4f46e5) 14%,#fff);flex:none;}
.rs-kpi-label{font-size:.78rem;font-weight:600;text-transform:uppercase;letter-spacing:.04em;color:#6b7280;}
.rs-kpi-value{font-size:1.45rem;font-weight:800;color:#111827;line-height:1.25;}
.rs-kpi-sub{font-size:.78rem;color:#6b7280;}
.rs-pos{color:#16a34a !important;}
.rs-neg{color:#dc2626 !important;}
.rs-section{display:flex;align-items:center;gap:12px;margin:28px 0 10px;}
.rs-section-icon{font-size:1.4rem;}
.rs-section-title{font-size:1.3rem;font-weight:700;line-height:1.2;}
.rs-section-sub{font-size:.88rem;opacity:.7;}
.rs-insights{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;}
@media(max-width:900px){.rs-insights{grid-template-columns:1fr;}}
.rs-insight{background:#fff;border:1px solid #e5e7eb;border-left:4px solid #4f46e5;border-radius:12px;padding:12px 16px;color:#1f2937;font-size:.95rem;box-shadow:0 2px 8px rgba(15,23,42,.05);}
.rs-fc-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:10px 0;}
@media(max-width:700px){.rs-fc-grid{grid-template-columns:1fr;}}
.rs-fc{background:linear-gradient(135deg,#eef2ff,#e0f2fe);border:1px solid #c7d2fe;border-radius:16px;padding:16px 18px;text-align:center;}
.rs-fc-month{font-size:.85rem;font-weight:600;color:#4338ca;text-transform:uppercase;letter-spacing:.05em;}
.rs-fc-value{font-size:1.6rem;font-weight:800;color:#111827;}
.rs-fc-sub{font-size:.75rem;color:#6b7280;}
.rs-metrics{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 4px;}
.rs-metric{background:#fff;border:1px solid #e5e7eb;border-radius:999px;padding:4px 12px;font-size:.82rem;color:#374151;}
[data-testid="stSidebar"] h2{font-size:1.15rem;}
div.stButton > button{border-radius:10px;font-weight:600;}
</style>"""


def _esc(value) -> str:
    return html.escape(str(value), quote=True)


def _num(value, fmt: str) -> str:
    try:
        if value != value:  # NaN
            return "-"
        return format(value, fmt)
    except (TypeError, ValueError):
        return "-"


def hero_html(title: str, subtitle: str, chips: list) -> str:
    chip_html = "".join('<span class="rs-chip">' + _esc(c) + "</span>" for c in chips)
    return (
        '<div class="rs-hero">'
        '<div class="rs-hero-title">' + _esc(title) + "</div>"
        '<p class="rs-hero-sub">' + _esc(subtitle) + "</p>"
        '<div class="rs-chips">' + chip_html + "</div>"
        "</div>"
    )


def section_header_html(icon: str, title: str, subtitle: str = "") -> str:
    sub = '<div class="rs-section-sub">' + _esc(subtitle) + "</div>" if subtitle else ""
    return (
        '<div class="rs-section">'
        '<div class="rs-section-icon">' + _esc(icon) + "</div>"
        "<div>"
        '<div class="rs-section-title">' + _esc(title) + "</div>" + sub + "</div></div>"
    )


def kpi_cards_html(data: pd.DataFrame) -> str:
    sales = float(data["Sales"].sum())
    profit = float(data["Profit"].sum())
    margin = (profit / sales * 100) if sales else float("nan")
    cards = [
        ("💰", "Total Sales", _num(sales, ",.0f"), _num(len(data), ",") + " records", "#4f46e5", ""),
        (
            "📈",
            "Total Profit",
            _num(profit, ",.0f"),
            "Margin " + _num(margin, ".1f") + "%",
            "#16a34a" if profit >= 0 else "#dc2626",
            "rs-pos" if profit >= 0 else "rs-neg",
        ),
        ("🧾", "Total Orders", _num(data["Order ID"].nunique(), ","), "unique order IDs", "#0ea5e9", ""),
        ("🏷️", "Average Discount", _num(data["Discount"].mean(), ".1%"), "per order line", "#f59e0b", ""),
        ("🚚", "Shipping Cost", _num(data["Shipping Cost"].sum(), ",.0f"), "total shipping spend", "#8b5cf6", ""),
    ]
    out = ['<div class="rs-kpis">']
    for icon, label, value, sub, colour, cls in cards:
        out.append(
            '<div class="rs-kpi" style="--c:' + colour + '">'
            '<div class="rs-kpi-icon">' + icon + "</div>"
            "<div>"
            '<div class="rs-kpi-label">' + _esc(label) + "</div>"
            '<div class="rs-kpi-value ' + cls + '">' + _esc(value) + "</div>"
            '<div class="rs-kpi-sub">' + _esc(sub) + "</div>"
            "</div></div>"
        )
    out.append("</div>")
    return "".join(out)


def insights_html(insights: list) -> str:
    return '<div class="rs-insights">' + "".join(
        '<div class="rs-insight">' + _esc(i) + "</div>" for i in insights
    ) + "</div>"


def forecast_cards_html(forecast: pd.DataFrame, scores: dict) -> str:
    cards = "".join(
        '<div class="rs-fc">'
        '<div class="rs-fc-month">' + _esc(row["Forecast Month"]) + "</div>"
        '<div class="rs-fc-value">' + _esc(_num(row["Predicted Sales"], ",.0f")) + "</div>"
        '<div class="rs-fc-sub">predicted sales</div></div>'
        for _, row in forecast.iterrows()
    )
    chips = (
        '<span class="rs-metric">MAE: ' + _esc(_num(scores.get("mae"), ",.0f")) + "</span>"
        '<span class="rs-metric">RMSE: ' + _esc(_num(scores.get("rmse"), ",.0f")) + "</span>"
        '<span class="rs-metric">R²: ' + _esc(_num(scores.get("r2"), ".3f")) + "</span>"
    )
    return '<div class="rs-fc-grid">' + cards + '</div><div class="rs-metrics">' + chips + "</div>"


def _dimension(df: pd.DataFrame, column: str) -> list:
    grouped = df.groupby(column).agg(sales=("Sales", "sum"), profit=("Profit", "sum")).reset_index()
    return [
        {"name": str(r[column]), "sales": round(float(r["sales"]), 2), "profit": round(float(r["profit"]), 2)}
        for _, r in grouped.iterrows()
    ]


def _yearly(df: pd.DataFrame) -> list:
    g = df.assign(year=df["Order Date"].dt.year.astype(str)).groupby("year").agg(
        sales=("Sales", "sum"), profit=("Profit", "sum")).reset_index().sort_values("year")
    return [
        {"name": r["year"], "sales": round(float(r["sales"]), 2), "profit": round(float(r["profit"]), 2)}
        for _, r in g.iterrows()
    ]


def _heatmap(df: pd.DataFrame) -> dict:
    sales = df.pivot_table(index="Region", columns="Product Category", values="Sales", aggfunc="sum", fill_value=0)
    profit = df.pivot_table(index="Region", columns="Product Category", values="Profit", aggfunc="sum", fill_value=0)
    return {
        "rows": [str(x) for x in sales.index],
        "cols": [str(x) for x in sales.columns],
        "sales": [[round(float(v), 2) for v in row] for row in sales.values.tolist()],
        "profit": [[round(float(v), 2) for v in row] for row in profit.reindex(index=sales.index, columns=sales.columns, fill_value=0).values.tolist()],
    }


def _chart_payload(df: pd.DataFrame) -> dict:
    products = df.groupby("Product Name").agg(sales=("Sales", "sum"), profit=("Profit", "sum")).reset_index()

    def top(metric: str) -> list:
        return [
            {"name": str(r["Product Name"]), "sales": round(float(r["sales"]), 2), "profit": round(float(r["profit"]), 2)}
            for _, r in products.nlargest(10, metric).iterrows()
        ]

    monthly = (
        df.assign(month=df["Order Date"].dt.to_period("M").astype(str))
        .groupby("month")
        .agg(sales=("Sales", "sum"), profit=("Profit", "sum"))
        .reset_index()
        .sort_values("month")
    )
    return {
        "region": _dimension(df, "Region"),
        "category": _dimension(df, "Product Category"),
        "segment": _dimension(df, "Customer Segment"),
        "products": {"sales": top("sales"), "profit": top("profit")},
        "monthly": [
            {"name": r["month"], "sales": round(float(r["sales"]), 2), "profit": round(float(r["profit"]), 2)}
            for _, r in monthly.iterrows()
        ],
        "yearly": _yearly(df),
        "subcat": _dimension(df, "Product Sub-Category") if "Product Sub-Category" in df else [],
        "heat": _heatmap(df),
    }


def charts_html(df: pd.DataFrame) -> str:
    """Return a complete, self-contained HTML document with interactive charts."""
    payload = json.dumps(_chart_payload(df), ensure_ascii=False, default=str).replace("</", "<\\/")
    return _CHARTS_TEMPLATE.replace("__DATA__", payload)


_CHARTS_TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{--ink:#111827;--muted:#6b7280;--line:#e5e7eb;--accent:#4f46e5;--pos:#16a34a;--neg:#dc2626;}
*{box-sizing:border-box;}
html,body{margin:0;padding:0;background:transparent;}
body{font-family:-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:var(--ink);padding:2px;}
.card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:14px 16px;box-shadow:0 2px 10px rgba(15,23,42,.06);min-width:0;}
.toolbar{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:14px;padding:10px 16px;}
.toolbar .lbl{font-size:14px;font-weight:700;}
.toolbar .hint{font-size:12px;color:var(--muted);}
.seg{display:inline-flex;background:#f3f4f6;border-radius:10px;padding:3px;}
.seg button{border:0;background:transparent;padding:6px 16px;border-radius:8px;font-size:13px;font-weight:600;color:#4b5563;cursor:pointer;font-family:inherit;}
.seg button.on{background:var(--accent);color:#fff;box-shadow:0 1px 4px rgba(79,70,229,.4);}
.grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:14px;}
.s2{grid-column:span 2;}.s3{grid-column:span 3;}
@media(max-width:900px){.s2,.s3{grid-column:span 6;}}
.ct{font-size:14px;font-weight:700;margin:0 0 2px;}
.cs{font-size:12px;color:var(--muted);margin:0 0 8px;}
.chart{width:100%;}
svg{display:block;overflow:visible;}
svg text{font-family:inherit;}
.bar-row rect.bar{transition:opacity .15s;}
.bar-row:hover rect.bar{opacity:.78;}
.legend{display:flex;flex-direction:column;gap:6px;font-size:12px;color:#374151;min-width:0;}
.legend div{display:flex;align-items:center;gap:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.legend i{width:10px;height:10px;border-radius:3px;flex:none;}
.donut-wrap{display:flex;align-items:center;gap:14px;flex-wrap:wrap;}
.tip{position:fixed;z-index:9;pointer-events:none;background:#111827;color:#fff;font-size:12px;line-height:1.45;padding:8px 10px;border-radius:8px;box-shadow:0 6px 18px rgba(0,0,0,.3);display:none;max-width:260px;}
.tip b{font-weight:700;}
</style></head>
<body>
<div class="card toolbar">
  <div><div class="lbl">Interactive charts</div><div class="hint">Hover over bars and points for details. Switch the measure below.</div></div>
  <div class="seg" id="seg"><button data-m="sales" class="on">Sales</button><button data-m="profit">Profit</button></div>
</div>
<div class="grid">
  <div class="card s2"><div class="ct" id="t-region"></div><div class="cs">All regions</div><div class="chart" id="c-region"></div></div>
  <div class="card s2"><div class="ct" id="t-category"></div><div class="cs">Share of total (donut)</div><div class="chart" id="c-category"></div></div>
  <div class="card s2"><div class="ct" id="t-segment"></div><div class="cs">Share of total (donut)</div><div class="chart" id="c-segment"></div></div>
  <div class="card s3"><div class="ct" id="t-products"></div><div class="cs" id="s-products"></div><div class="chart" id="c-products"></div></div>
  <div class="card s3"><div class="ct" id="t-monthly"></div><div class="cs">Month by month (area)</div><div class="chart" id="c-monthly"></div></div>
  <div class="card s2"><div class="ct">Yearly Sales vs Profit</div><div class="cs">Grouped columns</div><div class="chart" id="c-yearly"></div></div>
  <div class="card s2"><div class="ct">Sub-Category: Sales vs Profit</div><div class="cs">Sales and profit side by side (profit value on the right)</div><div class="chart" id="c-subcat"></div></div>
  <div class="card s2"><div class="ct" id="t-heat"></div><div class="cs">Region x Product Category (heatmap)</div><div class="chart" id="c-heat"></div></div>
</div>
<div class="tip" id="tip"></div>
<script>
const DATA = __DATA__;
const NS = "http://www.w3.org/2000/svg";
const MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const nf = new Intl.NumberFormat("en-US", {maximumFractionDigits: 0});
const cf = new Intl.NumberFormat("en-US", {notation: "compact", maximumFractionDigits: 1});
const tip = document.getElementById("tip");
const state = {metric: "sales"};

function esc(s){return String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
function el(name, attrs, text){
  const n = document.createElementNS(NS, name);
  for (const k in (attrs || {})) n.setAttribute(k, attrs[k]);
  if (text !== undefined) n.textContent = text;
  return n;
}
function trunc(s, n){ s = String(s); return s.length > n ? s.slice(0, Math.max(1, n - 1)) + "…" : s; }
function monthLabel(ym){ const p = String(ym).split("-"); const m = parseInt(p[1], 10); return (MONTHS[m-1] || ym) + " " + String(p[0]).slice(2); }
function monthLong(ym){ const p = String(ym).split("-"); const m = parseInt(p[1], 10); return (MONTHS[m-1] || ym) + " " + p[0]; }
function niceCeil(v){
  if (v <= 0) return 0;
  const p = Math.pow(10, Math.floor(Math.log10(v))), m = v / p;
  const n = m <= 1 ? 1 : m <= 2 ? 2 : m <= 2.5 ? 2.5 : m <= 5 ? 5 : 10;
  return n * p;
}
function showTip(html, ev){
  tip.innerHTML = html; tip.style.display = "block";
  const pad = 14, w = tip.offsetWidth, h = tip.offsetHeight;
  let x = ev.clientX + pad, y = ev.clientY + pad;
  if (x + w > window.innerWidth - 4) x = ev.clientX - w - pad;
  if (y + h > window.innerHeight - 4) y = ev.clientY - h - pad;
  tip.style.left = Math.max(4, x) + "px"; tip.style.top = Math.max(4, y) + "px";
}
function hideTip(){ tip.style.display = "none"; }
function tipHtml(r, label){
  return "<b>" + esc(label || r.name) + "</b><br>Sales: " + nf.format(r.sales) + "<br>Profit: " + nf.format(r.profit);
}
function barColour(metric, v){ return metric === "sales" ? "#4f46e5" : (v >= 0 ? "#16a34a" : "#dc2626"); }

function renderBars(host, rows, metric){
  host.innerHTML = "";
  if (!rows.length){ host.textContent = "No data"; return; }
  const w = host.clientWidth || 360, rowH = 28, padT = 4, padB = 22, valueW = 64;
  const labelW = Math.min(170, Math.max(84, Math.round(w * 0.3)));
  const h = padT + rows.length * rowH + padB;
  const svg = el("svg", {width: w, height: h, viewBox: "0 0 " + w + " " + h});
  const vals = rows.map(r => r[metric]);
  const min = Math.min(0, ...vals), max = Math.max(0, ...vals), span = (max - min) || 1;
  const x0 = labelW, x1 = Math.max(x0 + 40, w - valueW);
  const sx = v => x0 + (v - min) / span * (x1 - x0);
  const zero = sx(0);
  for (let k = 0; k <= 3; k++){
    const v = min + span * k / 3, gx = sx(v);
    svg.appendChild(el("line", {x1: gx, x2: gx, y1: padT, y2: h - padB, stroke: "#eef0f3"}));
    const t = el("text", {x: gx, y: h - 6, "text-anchor": k === 0 ? "start" : (k === 3 ? "end" : "middle"), "font-size": 10, fill: "#9ca3af"}, cf.format(v));
    svg.appendChild(t);
  }
  svg.appendChild(el("line", {x1: zero, x2: zero, y1: padT, y2: h - padB, stroke: "#cbd5e1"}));
  const maxChars = Math.floor((labelW - 10) / 6.2);
  rows.forEach((r, i) => {
    const y = padT + i * rowH, v = r[metric], bx = Math.min(zero, sx(v)), bw = Math.max(1, Math.abs(sx(v) - zero));
    const g = el("g", {"class": "bar-row"});
    g.appendChild(el("text", {x: labelW - 8, y: y + rowH / 2 + 4, "text-anchor": "end", "font-size": 12, fill: "#374151"}, trunc(r.name, maxChars)));
    g.appendChild(el("rect", {"class": "bar", x: bx, y: y + 5, width: bw, height: rowH - 10, rx: 4, fill: barColour(metric, v)}));
    g.appendChild(el("text", {x: w - 2, y: y + rowH / 2 + 4, "text-anchor": "end", "font-size": 12, "font-weight": 600, fill: v < 0 ? "#dc2626" : "#111827"}, cf.format(v)));
    const hit = el("rect", {x: 0, y: y, width: w, height: rowH, fill: "transparent"});
    hit.addEventListener("mousemove", ev => showTip(tipHtml(r), ev));
    hit.addEventListener("mouseleave", hideTip);
    g.appendChild(hit);
    svg.appendChild(g);
  });
  host.appendChild(svg);
}

function renderLine(host, rows, metric){
  host.innerHTML = "";
  if (!rows.length){ host.textContent = "No data"; return; }
  const w = host.clientWidth || 520, h = 280, pad = {l: 52, r: 14, t: 12, b: 30};
  const svg = el("svg", {width: w, height: h, viewBox: "0 0 " + w + " " + h});
  const vals = rows.map(r => r[metric]);
  const mn = Math.min(0, ...vals), mx = Math.max(0, ...vals);
  const hi = niceCeil(mx) || 1, lo = mn < 0 ? -niceCeil(-mn) : 0;
  const pw = w - pad.l - pad.r, ph = h - pad.t - pad.b, n = rows.length;
  const x = i => pad.l + (n === 1 ? pw / 2 : i * pw / (n - 1));
  const y = v => pad.t + (hi - v) / (hi - lo) * ph;
  for (let k = 0; k <= 4; k++){
    const v = lo + (hi - lo) * k / 4, gy = y(v);
    svg.appendChild(el("line", {x1: pad.l, x2: w - pad.r, y1: gy, y2: gy, stroke: "#eef0f3"}));
    svg.appendChild(el("text", {x: pad.l - 8, y: gy + 4, "text-anchor": "end", "font-size": 10, fill: "#9ca3af"}, cf.format(v)));
  }
  const stepEvery = Math.max(1, Math.ceil(n / Math.max(1, Math.floor(pw / 56))));
  rows.forEach((r, i) => {
    if (i % stepEvery === 0) svg.appendChild(el("text", {x: x(i), y: h - 8, "text-anchor": "middle", "font-size": 10, fill: "#9ca3af"}, monthLabel(r.name)));
  });
  const colour = metric === "sales" ? "#4f46e5" : "#16a34a";
  const pts = rows.map((r, i) => x(i) + "," + y(r[metric]));
  const base = y(Math.max(lo, Math.min(0, hi)));
  svg.appendChild(el("path", {d: "M" + x(0) + "," + base + " L" + pts.join(" L") + " L" + x(n - 1) + "," + base + " Z", fill: colour, "fill-opacity": 0.1}));
  svg.appendChild(el("polyline", {points: pts.join(" "), fill: "none", stroke: colour, "stroke-width": 2.5, "stroke-linejoin": "round", "stroke-linecap": "round"}));
  if (n <= 60) rows.forEach((r, i) => svg.appendChild(el("circle", {cx: x(i), cy: y(r[metric]), r: 3, fill: "#fff", stroke: colour, "stroke-width": 2})));
  const guide = el("line", {y1: pad.t, y2: h - pad.b, stroke: "#94a3b8", "stroke-dasharray": "3 3", visibility: "hidden"});
  const dot = el("circle", {r: 5.5, fill: colour, stroke: "#fff", "stroke-width": 2, visibility: "hidden"});
  svg.appendChild(guide); svg.appendChild(dot);
  const hit = el("rect", {x: pad.l, y: pad.t, width: pw, height: ph, fill: "transparent"});
  hit.addEventListener("mousemove", ev => {
    const box = svg.getBoundingClientRect();
    const mx2 = ev.clientX - box.left;
    const idx = n === 1 ? 0 : Math.max(0, Math.min(n - 1, Math.round((mx2 - pad.l) / pw * (n - 1))));
    const r = rows[idx];
    guide.setAttribute("x1", x(idx)); guide.setAttribute("x2", x(idx)); guide.setAttribute("visibility", "visible");
    dot.setAttribute("cx", x(idx)); dot.setAttribute("cy", y(r[metric])); dot.setAttribute("visibility", "visible");
    showTip(tipHtml(r, monthLong(r.name)), ev);
  });
  hit.addEventListener("mouseleave", () => { hideTip(); guide.setAttribute("visibility", "hidden"); dot.setAttribute("visibility", "hidden"); });
  svg.appendChild(hit);
  host.appendChild(svg);
}


const PALETTE = ["#4f46e5","#0ea5e9","#f59e0b","#16a34a","#ec4899","#8b5cf6","#14b8a6","#f97316","#64748b"];

function renderDonut(host, rows, metric){
  host.innerHTML = "";
  const pos = rows.filter(r => r[metric] > 0).sort((a, b) => b[metric] - a[metric]);
  const total = pos.reduce((t, r) => t + r[metric], 0);
  if (!pos.length || !total){ host.textContent = "No positive values to show"; return; }
  const wrap = document.createElement("div"); wrap.className = "donut-wrap";
  const size = Math.max(130, Math.min(170, Math.round((host.clientWidth || 360) * 0.46)));
  const R = size / 2 - 4, r0 = R * 0.6, cx = size / 2, cy = size / 2;
  const svg = el("svg", {width: size, height: size, viewBox: "0 0 " + size + " " + size});
  let ang = -Math.PI / 2;
  const centre = el("text", {x: cx, y: cy - 2, "text-anchor": "middle", "font-size": 15, "font-weight": 700, fill: "#111827"}, cf.format(total));
  const centreSub = el("text", {x: cx, y: cy + 13, "text-anchor": "middle", "font-size": 10, fill: "#9ca3af"}, "total");
  pos.forEach((r, i) => {
    const frac = r[metric] / total, a1 = ang + frac * 2 * Math.PI - (pos.length > 1 ? 0.012 : 0);
    const large = (a1 - ang) > Math.PI ? 1 : 0;
    const P = (rad, a) => (cx + rad * Math.cos(a)) + "," + (cy + rad * Math.sin(a));
    let d;
    if (pos.length === 1){
      d = "M" + (cx - R) + "," + cy + " a" + R + "," + R + " 0 1 0 " + (2 * R) + ",0 a" + R + "," + R + " 0 1 0 " + (-2 * R) + ",0 M" + (cx - r0) + "," + cy + " a" + r0 + "," + r0 + " 0 1 1 " + (2 * r0) + ",0 a" + r0 + "," + r0 + " 0 1 1 " + (-2 * r0) + ",0";
    } else {
      d = "M" + P(R, ang) + " A" + R + "," + R + " 0 " + large + " 1 " + P(R, a1) + " L" + P(r0, a1) + " A" + r0 + "," + r0 + " 0 " + large + " 0 " + P(r0, ang) + " Z";
    }
    const path = el("path", {d: d, fill: PALETTE[i % PALETTE.length], "fill-rule": "evenodd", style: "transition:opacity .15s;cursor:default"});
    path.addEventListener("mousemove", ev => {
      path.setAttribute("opacity", 0.8);
      centre.textContent = (frac * 100).toFixed(1) + "%"; centreSub.textContent = trunc(r.name, 14);
      showTip(tipHtml(r) + "<br>Share: " + (frac * 100).toFixed(1) + "%", ev);
    });
    path.addEventListener("mouseleave", () => { path.setAttribute("opacity", 1); centre.textContent = cf.format(total); centreSub.textContent = "total"; hideTip(); });
    svg.appendChild(path);
    ang += frac * 2 * Math.PI;
  });
  svg.appendChild(centre); svg.appendChild(centreSub);
  const legend = document.createElement("div"); legend.className = "legend";
  pos.forEach((r, i) => {
    const row = document.createElement("div");
    row.innerHTML = '<i style="background:' + PALETTE[i % PALETTE.length] + '"></i>' + esc(trunc(r.name, 18)) + ' <b style="margin-left:auto;padding-left:8px">' + (r[metric] / total * 100).toFixed(1) + '%</b>';
    legend.appendChild(row);
  });
  wrap.appendChild(svg); wrap.appendChild(legend); host.appendChild(wrap);
}

function renderColumns(host, rows){
  host.innerHTML = "";
  if (!rows.length){ host.textContent = "No data"; return; }
  const w = host.clientWidth || 360, h = 260, pad = {l: 46, r: 8, t: 22, b: 26};
  const svg = el("svg", {width: w, height: h, viewBox: "0 0 " + w + " " + h});
  const all = rows.flatMap(r => [r.sales, r.profit]);
  const mx = niceCeil(Math.max(0, ...all)) || 1, mnRaw = Math.min(0, ...all), mn = mnRaw < 0 ? -niceCeil(-mnRaw) : 0;
  const pw = w - pad.l - pad.r, ph = h - pad.t - pad.b;
  const y = v => pad.t + (mx - v) / (mx - mn) * ph;
  for (let k = 0; k <= 4; k++){
    const v = mn + (mx - mn) * k / 4, gy = y(v);
    svg.appendChild(el("line", {x1: pad.l, x2: w - pad.r, y1: gy, y2: gy, stroke: "#eef0f3"}));
    svg.appendChild(el("text", {x: pad.l - 6, y: gy + 4, "text-anchor": "end", "font-size": 10, fill: "#9ca3af"}, cf.format(v)));
  }
  const band = pw / rows.length, bw = Math.min(26, band * 0.34);
  rows.forEach((r, i) => {
    const cxm = pad.l + band * (i + 0.5);
    [["sales", "#4f46e5", -bw - 1], ["profit", "#16a34a", 1]].forEach(([k, col, off]) => {
      const v = r[k], top = Math.min(y(v), y(0)), hgt = Math.max(1, Math.abs(y(v) - y(0)));
      const rect = el("rect", {x: cxm + off, y: top, width: bw, height: hgt, rx: 3, fill: v < 0 && k === "profit" ? "#dc2626" : col});
      rect.addEventListener("mousemove", ev => showTip(tipHtml(r, r.name), ev));
      rect.addEventListener("mouseleave", hideTip);
      svg.appendChild(rect);
    });
    svg.appendChild(el("text", {x: cxm, y: h - 8, "text-anchor": "middle", "font-size": 11, fill: "#6b7280"}, r.name));
  });
  svg.appendChild(el("line", {x1: pad.l, x2: w - pad.r, y1: y(0), y2: y(0), stroke: "#cbd5e1"}));
  svg.appendChild(el("rect", {x: pad.l, y: 4, width: 9, height: 9, rx: 2, fill: "#4f46e5"}));
  svg.appendChild(el("text", {x: pad.l + 13, y: 12, "font-size": 11, fill: "#6b7280"}, "Sales"));
  svg.appendChild(el("rect", {x: pad.l + 62, y: 4, width: 9, height: 9, rx: 2, fill: "#16a34a"}));
  svg.appendChild(el("text", {x: pad.l + 75, y: 12, "font-size": 11, fill: "#6b7280"}, "Profit"));
  host.appendChild(svg);
}

function renderPaired(host, rows){
  host.innerHTML = "";
  if (!rows.length){ host.textContent = "No data"; return; }
  rows = rows.slice().sort((x, y) => y.sales - x.sales);
  const w = host.clientWidth || 360, rowH = 26, padT = 20, padB = 18, valueW = 44;
  const labelW = Math.min(130, Math.max(80, Math.round(w * 0.3)));
  const h = padT + rows.length * rowH + padB;
  const svg = el("svg", {width: w, height: h, viewBox: "0 0 " + w + " " + h});
  const vals = rows.flatMap(r => [r.sales, r.profit]);
  const min = Math.min(0, ...vals), max = Math.max(0, ...vals), span = (max - min) || 1;
  const x0 = labelW, x1 = Math.max(x0 + 40, w - valueW);
  const sx = v => x0 + (v - min) / span * (x1 - x0), zero = sx(0);
  svg.appendChild(el("rect", {x: x0, y: 4, width: 9, height: 9, rx: 2, fill: "#4f46e5"}));
  svg.appendChild(el("text", {x: x0 + 13, y: 12, "font-size": 11, fill: "#6b7280"}, "Sales"));
  svg.appendChild(el("rect", {x: x0 + 62, y: 4, width: 9, height: 9, rx: 2, fill: "#16a34a"}));
  svg.appendChild(el("text", {x: x0 + 75, y: 12, "font-size": 11, fill: "#6b7280"}, "Profit"));
  for (let k = 0; k <= 3; k++){
    const v = min + span * k / 3, gx = sx(v);
    svg.appendChild(el("line", {x1: gx, x2: gx, y1: padT, y2: h - padB, stroke: "#eef0f3"}));
    svg.appendChild(el("text", {x: gx, y: h - 4, "text-anchor": k === 0 ? "start" : (k === 3 ? "end" : "middle"), "font-size": 10, fill: "#9ca3af"}, cf.format(v)));
  }
  svg.appendChild(el("line", {x1: zero, x2: zero, y1: padT, y2: h - padB, stroke: "#cbd5e1"}));
  const maxChars = Math.floor((labelW - 10) / 6.2);
  rows.forEach((r, i) => {
    const y = padT + i * rowH;
    const g = el("g", {"class": "bar-row"});
    g.appendChild(el("text", {x: labelW - 8, y: y + rowH / 2 + 4, "text-anchor": "end", "font-size": 11, fill: "#374151"}, trunc(r.name, maxChars)));
    [["sales", "#4f46e5", 3], ["profit", r.profit >= 0 ? "#16a34a" : "#dc2626", 13]].forEach(([k, col, off]) => {
      const v = r[k], bx = Math.min(zero, sx(v)), bw = Math.max(1, Math.abs(sx(v) - zero));
      g.appendChild(el("rect", {"class": "bar", x: bx, y: y + off - 2, width: bw, height: 8, rx: 2, fill: col}));
    });
    g.appendChild(el("text", {x: w - 2, y: y + rowH / 2 + 4, "text-anchor": "end", "font-size": 11, "font-weight": 600, fill: r.profit < 0 ? "#dc2626" : "#16a34a"}, cf.format(r.profit)));
    const hit = el("rect", {x: 0, y: y, width: w, height: rowH, fill: "transparent"});
    hit.addEventListener("mousemove", ev => showTip(tipHtml(r), ev));
    hit.addEventListener("mouseleave", hideTip);
    g.appendChild(hit);
    svg.appendChild(g);
  });
  host.appendChild(svg);
}

function renderHeat(host, heat, metric){
  host.innerHTML = "";
  if (!heat.rows.length || !heat.cols.length){ host.textContent = "No data"; return; }
  const M = heat[metric], flat = M.flat(), mx = Math.max(1, ...flat.map(Math.abs));
  const w = host.clientWidth || 360, rowH = 34, labelW = Math.min(110, Math.max(70, w * 0.26)), headH = 28;
  const cw = (w - labelW) / heat.cols.length, h = headH + heat.rows.length * rowH;
  const svg = el("svg", {width: w, height: h, viewBox: "0 0 " + w + " " + h});
  heat.cols.forEach((c, j) => svg.appendChild(el("text", {x: labelW + cw * (j + 0.5), y: 17, "text-anchor": "middle", "font-size": 11, fill: "#6b7280"}, trunc(c, Math.floor(cw / 6.5)))));
  heat.rows.forEach((rn, i) => {
    svg.appendChild(el("text", {x: labelW - 8, y: headH + i * rowH + rowH / 2 + 4, "text-anchor": "end", "font-size": 11, fill: "#374151"}, trunc(rn, Math.floor((labelW - 10) / 6.2))));
    heat.cols.forEach((cn, j) => {
      const v = M[i][j], t = Math.min(1, Math.abs(v) / mx);
      const col = metric === "sales" ? "rgba(79,70,229," + (0.08 + 0.85 * t) + ")" : (v >= 0 ? "rgba(22,163,74," + (0.08 + 0.85 * t) + ")" : "rgba(220,38,38," + (0.08 + 0.85 * t) + ")");
      const g = el("g", {});
      const rect = el("rect", {x: labelW + cw * j + 1.5, y: headH + i * rowH + 1.5, width: cw - 3, height: rowH - 3, rx: 5, fill: col});
      g.appendChild(rect);
      g.appendChild(el("text", {x: labelW + cw * (j + 0.5), y: headH + i * rowH + rowH / 2 + 4, "text-anchor": "middle", "font-size": 11, "font-weight": 600, fill: t > 0.55 ? "#fff" : "#111827", "pointer-events": "none"}, cf.format(v)));
      rect.addEventListener("mousemove", ev => showTip("<b>" + esc(rn) + " / " + esc(cn) + "</b><br>" + (metric === "sales" ? "Sales: " : "Profit: ") + nf.format(v), ev));
      rect.addEventListener("mouseleave", hideTip);
      svg.appendChild(g);
    });
  });
  host.appendChild(svg);
}

function byMetric(rows, metric){ return rows.slice().sort((a, b) => b[metric] - a[metric]); }

function render(){
  const m = state.metric, M = m === "sales" ? "Sales" : "Profit";
  document.getElementById("t-region").textContent = M + " by Region";
  document.getElementById("t-category").textContent = M + " by Product Category";
  document.getElementById("t-segment").textContent = M + " by Customer Segment";
  document.getElementById("t-products").textContent = "Top 10 Products by " + M;
  document.getElementById("s-products").textContent = "Ranked by total " + m;
  document.getElementById("t-monthly").textContent = "Monthly " + M + " Trend";
  renderBars(document.getElementById("c-region"), byMetric(DATA.region, m), m);
  renderDonut(document.getElementById("c-category"), DATA.category, m);
  renderDonut(document.getElementById("c-segment"), DATA.segment, m);
  renderBars(document.getElementById("c-products"), DATA.products[m], m);
  renderLine(document.getElementById("c-monthly"), DATA.monthly, m);
  document.getElementById("t-heat").textContent = M + " Heatmap";
  renderColumns(document.getElementById("c-yearly"), DATA.yearly);
  renderPaired(document.getElementById("c-subcat"), DATA.subcat);
  renderHeat(document.getElementById("c-heat"), DATA.heat, m);
}

document.getElementById("seg").addEventListener("click", ev => {
  const b = ev.target.closest("button");
  if (!b) return;
  state.metric = b.dataset.m;
  document.querySelectorAll("#seg button").forEach(x => x.classList.toggle("on", x === b));
  render();
});
let lastW = 0;
new ResizeObserver(() => { const w = document.body.clientWidth; if (w !== lastW){ lastW = w; render(); } }).observe(document.body);
render();
</script>
</body></html>
"""
