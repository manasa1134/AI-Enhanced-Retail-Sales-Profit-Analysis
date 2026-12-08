"""Custom HTML / CSS / JavaScript UI pieces for the Streamlit dashboard.

* ``APP_CSS``            - global CSS theme injected with ``st.markdown``.
* ``hero_html``          - header banner.
* ``kpi_cards_html``     - KPI cards with SVG icons and trend sparklines.
* ``insights_html``      - calculated business insights as cards.
* ``forecast_cards_html``- forecast results as cards.
* ``charts_html``        - self-contained interactive charts (vanilla JS + SVG,
                           no CDN or extra Python packages) for ``components.html``.
"""
import html
import json

import pandas as pd

# Height (px) to give the charts component in ``components.html``.
CHARTS_HEIGHT = 820

APP_CSS = """<style>
.block-container{padding-top:1.4rem;max-width:1400px;}
.rs-hero{background:#0f172a;color:#fff;border-radius:10px;padding:22px 28px;margin:0 0 16px;display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;border-bottom:3px solid #2563eb;}
.rs-hero-title{font-size:1.55rem;font-weight:700;line-height:1.25;margin:0 0 4px;color:#fff;letter-spacing:-.01em;}
.rs-hero-sub{margin:0;color:#cbd5e1;font-size:.92rem;}
.rs-chips{display:flex;flex-wrap:wrap;gap:8px;}
.rs-chip{background:#1e293b;border:1px solid #334155;padding:4px 11px;border-radius:6px;font-size:.78rem;color:#e2e8f0;white-space:nowrap;}
.rs-kpis{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px;margin:0 0 6px;}
@media(max-width:1100px){.rs-kpis{grid-template-columns:repeat(2,minmax(0,1fr));}}
.rs-kpi{background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:14px 16px;box-shadow:0 1px 3px rgba(15,23,42,.06);}
.rs-kpi-top{display:flex;align-items:center;gap:8px;color:#64748b;}
.rs-kpi-top svg{width:16px;height:16px;flex:none;stroke:#2563eb;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;}
.rs-kpi-label{font-size:.72rem;font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:#64748b;}
.rs-kpi-value{font-size:1.6rem;font-weight:700;color:#0f172a;line-height:1.3;margin-top:4px;letter-spacing:-.01em;}
.rs-kpi-row{display:flex;align-items:flex-end;justify-content:space-between;gap:8px;}
.rs-kpi-sub{font-size:.76rem;color:#64748b;}
.rs-spark{width:84px;height:30px;flex:none;}
.rs-spark polyline{fill:none;stroke:#2563eb;stroke-width:1.6;stroke-linejoin:round;stroke-linecap:round;}
.rs-pos{color:#15803d !important;}
.rs-neg{color:#b91c1c !important;}
.rs-section{margin:18px 0 12px;padding-bottom:8px;border-bottom:1px solid #e2e8f0;}
.rs-section-title{font-size:1.1rem;font-weight:700;line-height:1.3;color:#0f172a;}
.rs-section-sub{font-size:.85rem;color:#64748b;margin-top:2px;}
.rs-insights{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;}
@media(max-width:900px){.rs-insights{grid-template-columns:1fr;}}
.rs-insight{background:#fff;border:1px solid #e2e8f0;border-left:3px solid #2563eb;border-radius:8px;padding:12px 16px;color:#1e293b;font-size:.92rem;box-shadow:0 1px 3px rgba(15,23,42,.05);}
.rs-fc-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:10px 0;}
@media(max-width:700px){.rs-fc-grid{grid-template-columns:1fr;}}
.rs-fc{background:#fff;border:1px solid #e2e8f0;border-top:3px solid #2563eb;border-radius:10px;padding:14px 18px;box-shadow:0 1px 3px rgba(15,23,42,.06);}
.rs-fc-month{font-size:.72rem;font-weight:600;color:#64748b;text-transform:uppercase;letter-spacing:.06em;}
.rs-fc-value{font-size:1.5rem;font-weight:700;color:#0f172a;margin-top:2px;}
.rs-fc-sub{font-size:.75rem;color:#64748b;}
.rs-metrics{display:flex;flex-wrap:wrap;gap:8px;margin:6px 0 4px;}
.rs-metric{background:#f1f5f9;border:1px solid #e2e8f0;border-radius:6px;padding:3px 10px;font-size:.8rem;color:#334155;}
.rs-footer{margin-top:28px;padding-top:12px;border-top:1px solid #e2e8f0;color:#94a3b8;font-size:.78rem;text-align:center;}
[data-testid="stSidebar"] h2{font-size:1.05rem;}
div.stButton > button,div.stDownloadButton > button{border-radius:8px;font-weight:600;}
button[data-baseweb="tab"]{font-weight:600;}
</style>"""

_ICONS = {
    "sales": '<path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>',
    "profit": '<path d="M22 7l-8.5 8.5-5-5L2 17"/><path d="M16 7h6v6"/>',
    "orders": '<path d="M4 2v20l3-2 3 2 3-2 3 2 3-2V2l-3 2-3-2-3 2-3-2-3 2z"/><path d="M8 8h8M8 12h8"/>',
    "discount": '<path d="M19 5L5 19"/><circle cx="7" cy="7" r="2.2"/><circle cx="17" cy="17" r="2.2"/>',
    "shipping": '<path d="M1 3h15v13H1z"/><path d="M16 8h4l3 3v5h-7z"/><circle cx="5.5" cy="18.5" r="2"/><circle cx="18.5" cy="18.5" r="2"/>',
}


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
        '<div class="rs-hero"><div>'
        '<div class="rs-hero-title">' + _esc(title) + "</div>"
        '<p class="rs-hero-sub">' + _esc(subtitle) + "</p></div>"
        '<div class="rs-chips">' + chip_html + "</div></div>"
    )


def section_header_html(title: str, subtitle: str = "") -> str:
    sub = '<div class="rs-section-sub">' + _esc(subtitle) + "</div>" if subtitle else ""
    return '<div class="rs-section"><div class="rs-section-title">' + _esc(title) + "</div>" + sub + "</div>"


def footer_html(text: str) -> str:
    return '<div class="rs-footer">' + _esc(text) + "</div>"


def _sparkline(values) -> str:
    values = [float(v) for v in values if v == v]
    if len(values) < 2:
        return ""
    lo, hi = min(values), max(values)
    span = (hi - lo) or 1.0
    w, h, pad = 84.0, 30.0, 2.0
    pts = " ".join(
        "{:.1f},{:.1f}".format(pad + i * (w - 2 * pad) / (len(values) - 1), h - pad - (v - lo) / span * (h - 2 * pad))
        for i, v in enumerate(values)
    )
    return '<svg class="rs-spark" viewBox="0 0 84 30" preserveAspectRatio="none"><polyline points="' + pts + '"/></svg>'


def kpi_cards_html(data: pd.DataFrame) -> str:
    sales = float(data["Sales"].sum())
    profit = float(data["Profit"].sum())
    margin = (profit / sales * 100) if sales else float("nan")
    month = data["Order Date"].dt.to_period("M")
    by_month = data.groupby(month)
    sp_sales = by_month["Sales"].sum().tolist()
    sp_profit = by_month["Profit"].sum().tolist()
    sp_orders = by_month["Order ID"].nunique().tolist()
    sp_disc = by_month["Discount"].mean().tolist()
    sp_ship = by_month["Shipping Cost"].sum().tolist()
    cards = [
        ("sales", "Total Sales", _num(sales, ",.0f"), _num(len(data), ",") + " records", sp_sales, ""),
        ("profit", "Total Profit", _num(profit, ",.0f"), "Margin " + _num(margin, ".1f") + "%", sp_profit,
         "rs-pos" if profit >= 0 else "rs-neg"),
        ("orders", "Total Orders", _num(data["Order ID"].nunique(), ","), "unique order IDs", sp_orders, ""),
        ("discount", "Average Discount", _num(data["Discount"].mean(), ".1%"), "per order line", sp_disc, ""),
        ("shipping", "Shipping Cost", _num(data["Shipping Cost"].sum(), ",.0f"), "total shipping spend", sp_ship, ""),
    ]
    out = ['<div class="rs-kpis">']
    for icon, label, value, sub, spark, cls in cards:
        out.append(
            '<div class="rs-kpi"><div class="rs-kpi-top">'
            '<svg viewBox="0 0 24 24">' + _ICONS[icon] + "</svg>"
            '<span class="rs-kpi-label">' + _esc(label) + "</span></div>"
            '<div class="rs-kpi-value ' + cls + '">' + _esc(value) + "</div>"
            '<div class="rs-kpi-row"><span class="rs-kpi-sub">' + _esc(sub) + "</span>" + _sparkline(spark) + "</div></div>"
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
    }


def charts_html(df: pd.DataFrame) -> str:
    """Return a complete, self-contained HTML document with interactive charts."""
    payload = json.dumps(_chart_payload(df), ensure_ascii=False, default=str).replace("</", "<\\/")
    return _CHARTS_TEMPLATE.replace("__DATA__", payload)


_CHARTS_TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{--ink:#0f172a;--muted:#6b7280;--line:#e5e7eb;--accent:#2563eb;--pos:#15803d;--neg:#b91c1c;}
*{box-sizing:border-box;}
html,body{margin:0;padding:0;background:transparent;}
body{font-family:-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:var(--ink);padding:2px;}
.card{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px 16px;box-shadow:0 1px 3px rgba(15,23,42,.06);min-width:0;}
.toolbar{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:14px;padding:10px 16px;}
.toolbar .lbl{font-size:14px;font-weight:700;}
.toolbar .hint{font-size:12px;color:var(--muted);}
.seg{display:inline-flex;background:#f3f4f6;border-radius:10px;padding:3px;}
.seg button{border:0;background:transparent;padding:6px 16px;border-radius:8px;font-size:13px;font-weight:600;color:#4b5563;cursor:pointer;font-family:inherit;}
.seg button.on{background:var(--accent);color:#fff;box-shadow:0 1px 4px rgba(37,99,235,.35);}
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
.tip{position:fixed;z-index:9;pointer-events:none;background:#0f172a;color:#fff;font-size:12px;line-height:1.45;padding:8px 10px;border-radius:8px;box-shadow:0 6px 18px rgba(0,0,0,.3);display:none;max-width:260px;}
.tip b{font-weight:700;}
</style></head>
<body>
<div class="card toolbar">
  <div><div class="lbl">Interactive charts</div><div class="hint">Hover over bars and points for details. Switch the measure below.</div></div>
  <div class="seg" id="seg"><button data-m="sales" class="on">Sales</button><button data-m="profit">Profit</button></div>
</div>
<div class="grid">
  <div class="card s2"><div class="ct" id="t-region"></div><div class="cs">All regions</div><div class="chart" id="c-region"></div></div>
  <div class="card s2"><div class="ct" id="t-category"></div><div class="cs">All product categories</div><div class="chart" id="c-category"></div></div>
  <div class="card s2"><div class="ct" id="t-segment"></div><div class="cs">All customer segments</div><div class="chart" id="c-segment"></div></div>
  <div class="card s3"><div class="ct" id="t-products"></div><div class="cs" id="s-products"></div><div class="chart" id="c-products"></div></div>
  <div class="card s3"><div class="ct" id="t-monthly"></div><div class="cs">Month by month</div><div class="chart" id="c-monthly"></div></div>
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
function barColour(metric, v){ return metric === "sales" ? "#2563eb" : (v >= 0 ? "#15803d" : "#b91c1c"); }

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
    g.appendChild(el("text", {x: w - 2, y: y + rowH / 2 + 4, "text-anchor": "end", "font-size": 12, "font-weight": 600, fill: v < 0 ? "#b91c1c" : "#0f172a"}, cf.format(v)));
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
  const colour = metric === "sales" ? "#2563eb" : "#15803d";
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
  renderBars(document.getElementById("c-category"), byMetric(DATA.category, m), m);
  renderBars(document.getElementById("c-segment"), byMetric(DATA.segment, m), m);
  renderBars(document.getElementById("c-products"), DATA.products[m], m);
  renderLine(document.getElementById("c-monthly"), DATA.monthly, m);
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
