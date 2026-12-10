"""
visualisasi.py — Generator Dashboard HTML Benchmark 0/1 Knapsack
Desain ringkas, kontras bersih, dan bebas dekorasi berlebih (terinspirasi dari unslop).
"""

from __future__ import annotations
import functools
import http.server
import json
import threading
import webbrowser
from pathlib import Path
from typing import Any


_SERVER_PORT: int | None = None
_SERVER_DIR: Path | None = None


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        pass


def _ensure_http_server(directory: Path) -> int:
    """Menjalankan server HTTP lokal sementara agar Windows membuka URL di browser (bukan VS Code)."""
    global _SERVER_PORT, _SERVER_DIR
    resolved = directory.resolve()
    if _SERVER_PORT is not None and _SERVER_DIR == resolved:
        return _SERVER_PORT

    handler = functools.partial(_QuietHandler, directory=str(resolved))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    _SERVER_PORT = port
    _SERVER_DIR = resolved
    return port


def generate_dashboard(
    rows: list[dict[str, Any]],
    output_path: str | Path = "output/dashboard.html",
    open_browser: bool = True,
    stress_rows: list[dict[str, Any]] | None = None,
) -> Path:
    """Membangun dashboard HTML statis dari hasil benchmark."""
    if not rows:
        raise ValueError("Data benchmark kosong. Jalankan benchmark terlebih dahulu.")

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "rows": rows,
        "stress_rows": stress_rows or [],
    }
    json_data = json.dumps(payload, ensure_ascii=False)

    html_content = _HTML_TEMPLATE.replace("__BENCHMARK_JSON__", json_data)
    out_file.write_text(html_content, encoding="utf-8")

    if open_browser:
        port = _ensure_http_server(out_file.parent)
        webbrowser.open(f"http://127.0.0.1:{port}/{out_file.name}")

    return out_file


_HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Benchmark 0/1 Knapsack — Rekursif vs Iteratif</title>
  <style>
    :root {
      --bg: #0d0f12;
      --surface: #14171d;
      --surface-alt: #1a1e26;
      --border: #252a34;
      --border-hover: #353c4a;
      --text: #f3f4f6;
      --text-secondary: #9ca3af;
      --text-muted: #6b7280;
      --rekursif: #10b981;
      --iteratif: #f59e0b;
      --rekursif-soft: #6ee7b7;
      --iteratif-soft: #fcd34d;
      --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      --sans: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: var(--sans);
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      padding: 24px;
      -webkit-font-smoothing: antialiased;
    }

    .container {
      max-width: 1200px;
      margin: 0 auto;
      display: flex;
      flex-direction: column;
      gap: 20px;
    }

    /* Header */
    .topbar {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      padding-bottom: 16px;
      border-bottom: 1px solid var(--border);
    }

    .title-block h1 {
      font-size: 1.25rem;
      font-weight: 600;
      letter-spacing: -0.015em;
      color: var(--text);
    }

    .title-block p {
      font-size: 0.875rem;
      color: var(--text-secondary);
      margin-top: 2px;
      font-variant-numeric: tabular-nums;
    }

    .controls {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
    }

    .seg-group {
      display: inline-flex;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 2px;
    }

    .seg-btn {
      cursor: pointer;
      border: none;
      background: transparent;
      color: var(--text-secondary);
      font-family: inherit;
      font-size: 0.8125rem;
      font-weight: 500;
      padding: 6px 12px;
      border-radius: 6px;
      transition: background 0.15s ease, color 0.15s ease;
    }

    .seg-btn:hover {
      color: var(--text);
    }

    .seg-btn.active {
      background: var(--surface-alt);
      color: var(--text);
    }

    .check-label {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      font-size: 0.8125rem;
      color: var(--text-secondary);
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 7px 12px;
      cursor: pointer;
      user-select: none;
    }

    .check-label input {
      accent-color: var(--iteratif);
      cursor: pointer;
    }

    .btn-primary {
      cursor: pointer;
      border: 1px solid var(--border-hover);
      background: var(--surface-alt);
      color: var(--text);
      font-family: inherit;
      font-size: 0.8125rem;
      font-weight: 500;
      padding: 8px 14px;
      border-radius: 8px;
      transition: background 0.15s ease, border-color 0.15s ease;
    }

    .btn-primary:hover {
      background: #232833;
      border-color: #464f61;
    }

    /* Summary Row */
    .summary-grid {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 16px;
    }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px 20px;
    }

    .summary-card {
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 12px;
    }

    .card-head {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
    }

    .card-title {
      font-size: 0.875rem;
      font-weight: 600;
      color: var(--text);
    }

    .card-sub {
      font-size: 0.75rem;
      color: var(--text-muted);
      margin-top: 2px;
    }

    .tag {
      font-family: var(--mono);
      font-size: 0.75rem;
      font-weight: 500;
      padding: 2px 8px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--surface-alt);
      color: var(--text-secondary);
      white-space: nowrap;
    }

    .tag.rek { color: var(--rekursif); }
    .tag.itr { color: var(--iteratif); }

    .metric-val {
      font-family: var(--mono);
      font-size: 1.5rem;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
      letter-spacing: -0.02em;
    }

    .metric-detail {
      font-size: 0.8125rem;
      color: var(--text-secondary);
      font-variant-numeric: tabular-nums;
      margin-top: 2px;
    }

    .spark-wrap {
      height: 44px;
      width: 100%;
    }

    .spark-wrap canvas {
      width: 100%;
      height: 100%;
      display: block;
    }

    .ratio-bar {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .ratio-track {
      height: 6px;
      width: 100%;
      background: var(--surface-alt);
      border-radius: 999px;
      overflow: hidden;
      display: flex;
    }

    .ratio-fill-itr {
      background: var(--iteratif);
      height: 100%;
    }

    .ratio-fill-rek {
      background: var(--rekursif);
      height: 100%;
    }

    .ratio-caption {
      display: flex;
      justify-content: space-between;
      font-size: 0.75rem;
      color: var(--text-muted);
      font-variant-numeric: tabular-nums;
    }

    /* Main Content Grid */
    .main-grid {
      display: grid;
      grid-template-columns: minmax(0, 1.55fr) minmax(0, 1fr);
      gap: 16px;
      align-items: start;
    }

    .section-head {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      margin-bottom: 16px;
    }

    .section-title {
      font-size: 0.9375rem;
      font-weight: 600;
      color: var(--text);
    }

    .section-sub {
      font-size: 0.8125rem;
      color: var(--text-muted);
      margin-top: 2px;
    }

    .charts-stack {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 12px;
    }

    .charts-stack.single {
      grid-template-columns: 1fr;
    }

    .chart-box {
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 12px;
    }

    .chart-box.hidden {
      display: none;
    }

    .chart-box-label {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      font-size: 0.8125rem;
      font-weight: 500;
      color: var(--text-secondary);
      margin-bottom: 8px;
    }

    .chart-box-label span {
      font-size: 0.75rem;
      color: var(--text-muted);
    }

    .canvas-area {
      position: relative;
      height: 280px;
      width: 100%;
    }

    .canvas-area canvas {
      width: 100%;
      height: 100%;
      display: block;
    }

    .legend {
      display: flex;
      flex-wrap: wrap;
      gap: 16px;
      margin-top: 12px;
      padding-top: 12px;
      border-top: 1px solid var(--border);
      font-size: 0.75rem;
      color: var(--text-secondary);
    }

    .legend-item {
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }

    .swatch {
      width: 10px;
      height: 10px;
      border-radius: 2px;
      display: inline-block;
    }

    .swatch-dash {
      width: 14px;
      height: 0;
      border-top: 2px dashed;
      display: inline-block;
    }

    /* Data Table */
    .table-wrap {
      overflow-x: auto;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: var(--bg);
    }

    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.8125rem;
      font-variant-numeric: tabular-nums;
    }

    thead th {
      text-align: right;
      font-weight: 500;
      color: var(--text-muted);
      background: var(--surface-alt);
      padding: 8px 10px;
      border-bottom: 1px solid var(--border);
      white-space: nowrap;
    }

    thead th:first-child {
      text-align: left;
    }

    tbody td {
      text-align: right;
      padding: 8px 10px;
      border-bottom: 1px solid var(--border);
      font-family: var(--mono);
      font-size: 0.78125rem;
      color: var(--text-secondary);
      white-space: nowrap;
    }

    tbody td:first-child {
      text-align: left;
      color: var(--text);
      font-weight: 600;
    }

    tbody tr:last-child td {
      border-bottom: none;
    }

    tbody tr:hover td {
      background: rgba(255, 255, 255, 0.025);
    }

    .col-rek { color: var(--rekursif); }
    .col-itr { color: var(--iteratif); }

    /* Stress Test */
    .stress-section {
      display: none;
    }

    /* Tooltip */
    .tooltip {
      position: fixed;
      pointer-events: none;
      background: var(--surface-alt);
      border: 1px solid var(--border-hover);
      border-radius: 8px;
      padding: 8px 12px;
      font-size: 0.75rem;
      font-variant-numeric: tabular-nums;
      color: var(--text);
      opacity: 0;
      transition: opacity 0.1s ease;
      z-index: 50;
    }

    @media (max-width: 960px) {
      .summary-grid { grid-template-columns: 1fr; }
      .main-grid { grid-template-columns: 1fr; }
      .charts-stack { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <main class="container">
    <header class="topbar">
      <div class="title-block">
        <h1>Benchmark 0/1 Knapsack</h1>
        <p id="subInfo">Rekursif (DFS Backtracking) vs Iteratif (Dynamic Programming)</p>
      </div>

      <div class="controls">
        <div class="seg-group" role="group" aria-label="Skala Grafik">
          <button id="btnLinear" class="seg-btn active" type="button">Linear</button>
          <button id="btnLog" class="seg-btn" type="button">Log<sub>10</sub></button>
        </div>

        <label class="check-label">
          <input id="chkTheory" type="checkbox" checked />
          Kurva Teoritis c&middot;g(n)
        </label>

        <button id="btnExport" class="btn-primary" type="button">Export PNG</button>
      </div>
    </header>

    <section class="summary-grid">
      <div class="card summary-card" id="cardStrange"></div>
      <div class="card summary-card" id="cardSpeedup"></div>
      <div class="card summary-card" id="cardFriday"></div>
    </section>

    <section class="main-grid">
      <div class="card">
        <div class="section-head">
          <div>
            <div class="section-title">Kurva Pertumbuhan T(n) &amp; C(n)</div>
            <div class="section-sub">Waktu eksekusi empiris dan jumlah operasi dasar</div>
          </div>
          <div class="seg-group" role="group" aria-label="Filter Grafik">
            <button class="seg-btn active" data-view="both" type="button">Keduanya</button>
            <button class="seg-btn" data-view="time" type="button">T(n) Waktu</button>
            <button class="seg-btn" data-view="ops" type="button">C(n) Operasi</button>
          </div>
        </div>

        <div class="charts-stack" id="dualCanvas">
          <div class="chart-box" id="boxTime">
            <div class="chart-box-label">Running Time T(n) <span>ms</span></div>
            <div class="canvas-area"><canvas id="chartTime"></canvas></div>
          </div>
          <div class="chart-box" id="boxOps">
            <div class="chart-box-label">Operasi Dasar C(n) <span>ops</span></div>
            <div class="canvas-area"><canvas id="chartOps"></canvas></div>
          </div>
        </div>

        <div class="legend">
          <span class="legend-item"><span class="swatch" style="background: var(--rekursif)"></span>Rekursif DFS</span>
          <span class="legend-item"><span class="swatch" style="background: var(--iteratif)"></span>Iteratif DP</span>
          <span class="legend-item"><span class="swatch-dash" style="border-color: var(--rekursif-soft)"></span>Teori c&middot;2<sup>n</sup></span>
          <span class="legend-item"><span class="swatch-dash" style="border-color: var(--iteratif-soft)"></span>Teori c&middot;(nW)</span>
        </div>
      </div>

      <div class="card">
        <div class="section-head" style="margin-bottom: 12px;">
          <div>
            <div class="section-title">Tabel Hasil per Ukuran n</div>
            <div class="section-sub">Perbandingan langsung pada dataset identik</div>
          </div>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>n</th>
                <th>W</th>
                <th>Rekursif (ms)</th>
                <th>Iteratif (ms)</th>
                <th>Speedup</th>
                <th>Nilai</th>
              </tr>
            </thead>
            <tbody id="tableBody"></tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="card stress-section" id="stressSection">
      <div class="section-head" style="margin-bottom: 12px;">
        <div>
          <div class="section-title">Stress Test Iteratif DP</div>
          <div class="section-sub">Pengujian skala besar hingga n = 1000</div>
        </div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>n</th>
              <th>W</th>
              <th>T(n) (ms)</th>
              <th>C(n) (iterasi)</th>
              <th>Nilai Optimal</th>
            </tr>
          </thead>
          <tbody id="stressBody"></tbody>
        </table>
      </div>
    </section>
  </main>

  <div class="tooltip" id="tooltip"></div>

  <script>
    const PAYLOAD = __BENCHMARK_JSON__;
    const ROWS = PAYLOAD.rows || [];
    const STRESS_ROWS = PAYLOAD.stress_rows || [];

    let useLogScale = false;
    let showTheory = true;
    let viewMode = "both";
    const hitRegions = { time: [], ops: [] };

    const chartTimeEl = document.getElementById("chartTime");
    const chartOpsEl = document.getElementById("chartOps");
    const tooltipEl = document.getElementById("tooltip");

    function fmtNum(v, dec = 3) {
      if (Math.abs(v) >= 1000) return Math.round(v).toLocaleString("id-ID");
      return Number(v).toFixed(dec);
    }

    function drawSparkline(canvas, values, color) {
      const dpr = window.devicePixelRatio || 1;
      const w = canvas.parentElement.clientWidth;
      const h = canvas.parentElement.clientHeight;
      if (w <= 0 || h <= 0) return;
      canvas.width = w * dpr;
      canvas.height = h * dpr;
      const ctx = canvas.getContext("2d");
      ctx.scale(dpr, dpr);

      const min = Math.min(...values);
      const max = Math.max(...values);
      const span = Math.max(1e-9, max - min);
      const pad = 4;

      const pts = values.map((v, i) => ({
        x: values.length === 1 ? w / 2 : pad + (i / (values.length - 1)) * (w - pad * 2),
        y: h - pad - ((v - min) / span) * (h - pad * 2)
      }));

      ctx.beginPath();
      pts.forEach((p, i) => (i === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y)));
      ctx.strokeStyle = color;
      ctx.lineWidth = 1.8;
      ctx.stroke();

      const last = pts[pts.length - 1];
      ctx.beginPath();
      ctx.arc(last.x, last.y, 3, 0, Math.PI * 2);
      ctx.fillStyle = color;
      ctx.fill();
    }

    function renderSummary() {
      const last = ROWS[ROWS.length - 1];
      const allMatch = ROWS.every((r) => r.match);
      const maxSpeedup = Math.max(...ROWS.map((r) => r.speedup || 0));
      const modeName = (last.scenario_mode || "balanced");

      document.getElementById("subInfo").textContent =
        `Rekursif (DFS Backtracking) vs Iteratif (DP Tabulation) · Skenario ${modeName} · n = ${ROWS[0].n}..${last.n}`;

      document.getElementById("cardStrange").innerHTML = `
        <div class="card-head">
          <div>
            <div class="card-title">Rekursif DFS</div>
            <div class="card-sub">Backtracking + Pruning</div>
          </div>
          <span class="tag rek">O(2^n)</span>
        </div>
        <div>
          <div class="metric-val" style="color: var(--rekursif)">${fmtNum(last.strange_time_ms, 3)} ms</div>
          <div class="metric-detail">${Number(last.strange_ops).toLocaleString("id-ID")} simpul pada n=${last.n}</div>
        </div>
        <div class="spark-wrap"><canvas id="sparkStrange"></canvas></div>
      `;

      const totalT = Math.max(1e-9, last.strange_time_ms + last.friday_time_ms);
      const itrPct = Math.max(2, Math.min(98, (last.friday_time_ms / totalT) * 100));
      const rekPct = 100 - itrPct;

      document.getElementById("cardSpeedup").innerHTML = `
        <div class="card-head">
          <div>
            <div class="card-title">Rasio Kecepatan</div>
            <div class="card-sub">Validasi ${ROWS.length} titik uji</div>
          </div>
          <span class="tag">${allMatch ? "Konsisten" : "Tidak Sama"}</span>
        </div>
        <div>
          <div class="metric-val">${maxSpeedup.toLocaleString("id-ID")}x</div>
          <div class="metric-detail">Iteratif lebih cepat pada n=${last.n}</div>
        </div>
        <div class="ratio-bar">
          <div class="ratio-track">
            <div class="ratio-fill-itr" style="width:${itrPct.toFixed(1)}%"></div>
            <div class="ratio-fill-rek" style="width:${rekPct.toFixed(1)}%"></div>
          </div>
          <div class="ratio-caption">
            <span>Iteratif: ${fmtNum(last.friday_time_ms, 3)} ms</span>
            <span>Rekursif: ${fmtNum(last.strange_time_ms, 3)} ms</span>
          </div>
        </div>
      `;

      document.getElementById("cardFriday").innerHTML = `
        <div class="card-head">
          <div>
            <div class="card-title">Iteratif DP</div>
            <div class="card-sub">Bottom-Up Tabulation</div>
          </div>
          <span class="tag itr">Theta(n*W)</span>
        </div>
        <div>
          <div class="metric-val" style="color: var(--iteratif)">${fmtNum(last.friday_time_ms, 3)} ms</div>
          <div class="metric-detail">${Number(last.friday_ops).toLocaleString("id-ID")} iterasi pada n=${last.n}</div>
        </div>
        <div class="spark-wrap"><canvas id="sparkFriday"></canvas></div>
      `;

      drawSparkline(document.getElementById("sparkStrange"), ROWS.map((r) => r.strange_time_ms), "#10b981");
      drawSparkline(document.getElementById("sparkFriday"), ROWS.map((r) => r.friday_time_ms), "#f59e0b");
    }

    function renderTables() {
      document.getElementById("tableBody").innerHTML = ROWS.map((r) => `
        <tr>
          <td>${r.n}</td>
          <td>${r.W}</td>
          <td class="col-rek">${fmtNum(r.strange_time_ms, 3)}</td>
          <td class="col-itr">${fmtNum(r.friday_time_ms, 3)}</td>
          <td>${r.speedup}x</td>
          <td>${r.strange_val}${r.match ? "" : " (!)"}</td>
        </tr>
      `).join("");

      if (STRESS_ROWS.length > 0) {
        document.getElementById("stressSection").style.display = "block";
        document.getElementById("stressBody").innerHTML = STRESS_ROWS.map((s) => `
          <tr>
            <td>${s.n}</td>
            <td>${s.W}</td>
            <td class="col-itr">${fmtNum(s.friday_time_ms, 3)}</td>
            <td>${Number(s.friday_ops).toLocaleString("id-ID")}</td>
            <td>${s.friday_val}</td>
          </tr>
        `).join("");
      }
    }

    function buildSeries(kind) {
      const xs = ROWS.map((r) => r.n);
      if (kind === "time") {
        return {
          xs,
          series: [
            { name: "Rekursif T(n)", color: "#10b981", dashed: false, vals: ROWS.map((r) => r.strange_time_ms) },
            { name: "Iteratif T(n)", color: "#f59e0b", dashed: false, vals: ROWS.map((r) => r.friday_time_ms) }
          ]
        };
      }

      const last = ROWS[ROWS.length - 1];
      const cExp = last.strange_ops / Math.pow(2, last.n);
      const cQuad = last.friday_ops / Math.max(1, last.n * last.W);

      const series = [
        { name: "Rekursif C(n)", color: "#10b981", dashed: false, vals: ROWS.map((r) => r.strange_ops) },
        { name: "Iteratif C(n)", color: "#f59e0b", dashed: false, vals: ROWS.map((r) => r.friday_ops) }
      ];

      if (showTheory) {
        series.push(
          { name: "Teori c*2^n", color: "#6ee7b7", dashed: true, vals: ROWS.map((r) => cExp * Math.pow(2, r.n)) },
          { name: "Teori c*(nW)", color: "#fcd34d", dashed: true, vals: ROWS.map((r) => cQuad * r.n * r.W) }
        );
      }
      return { xs, series };
    }

    function drawChart(canvas, kind, theme = "dark", customW = null, customH = null, exportTitle = null) {
      const dpr = customW ? 1 : (window.devicePixelRatio || 1);
      const cssW = customW || canvas.parentElement.clientWidth;
      const cssH = customH || canvas.parentElement.clientHeight;
      if (cssW <= 0 || cssH <= 0) return;
      canvas.width = cssW * dpr;
      canvas.height = cssH * dpr;

      const ctx = canvas.getContext("2d");
      ctx.scale(dpr, dpr);

      const isLight = theme === "light";
      const gridCol = isLight ? "#e5e7eb" : "#1f242d";
      const axisCol = isLight ? "#4b5563" : "#9ca3af";
      const textCol = isLight ? "#111827" : "#f3f4f6";

      if (isLight) {
        ctx.fillStyle = "#ffffff";
        ctx.fillRect(0, 0, cssW, cssH);
      }

      const data = buildSeries(kind);
      const pad = { top: exportTitle ? 44 : 12, right: 14, bottom: 28, left: 74 };
      const plotW = cssW - pad.left - pad.right;
      const plotH = cssH - pad.top - pad.bottom;

      if (exportTitle) {
        ctx.fillStyle = textCol;
        ctx.font = "600 15px Inter, Segoe UI, sans-serif";
        ctx.textAlign = "left";
        ctx.fillText(exportTitle, pad.left, 22);
      }

      const transform = (v) => (!useLogScale ? v : Math.log10(Math.max(v, 1e-4)));
      const allT = data.series.flatMap((s) => s.vals.map(transform));
      let minY = useLogScale ? Math.min(...allT) : 0;
      let maxY = Math.max(...allT);
      if (Math.abs(maxY - minY) < 1e-9) {
        maxY = minY + 1;
      } else {
        const m = (maxY - minY) * 0.1;
        maxY += m;
        if (useLogScale) minY -= m * 0.4;
      }

      const minX = Math.min(...data.xs);
      const maxX = Math.max(...data.xs);
      const xSpan = Math.max(1, maxX - minX);
      const toX = (x) => data.xs.length === 1 ? pad.left + plotW / 2 : pad.left + ((x - minX) / xSpan) * plotW;
      const toY = (v) => pad.top + plotH - ((transform(v) - minY) / (maxY - minY)) * plotH;

      ctx.font = "11px ui-monospace, SFMono-Regular, Menlo, monospace";
      ctx.textAlign = "right";
      ctx.textBaseline = "middle";
      for (let i = 0; i <= 4; i++) {
        const ratio = i / 4;
        const valT = minY + ratio * (maxY - minY);
        const y = pad.top + plotH - ratio * plotH;
        ctx.strokeStyle = gridCol;
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(pad.left, y);
        ctx.lineTo(pad.left + plotW, y);
        ctx.stroke();

        ctx.fillStyle = axisCol;
        const lbl = useLogScale
          ? "10^" + valT.toFixed(1)
          : (valT >= 1000 ? Math.round(valT).toLocaleString("id-ID") : valT.toFixed(valT < 10 ? 1 : 0));
        ctx.fillText(lbl, pad.left - 8, y);
      }

      ctx.textAlign = "center";
      ctx.textBaseline = "top";
      data.xs.forEach((x) => {
        ctx.fillStyle = axisCol;
        ctx.fillText(`${x}`, toX(x), pad.top + plotH + 8);
      });

      const regions = [];
      data.series.forEach((s) => {
        const color = isLight
          ? (s.dashed ? (s.color === "#6ee7b7" ? "#059669" : "#d97706") : (s.color === "#10b981" ? "#047857" : "#d97706"))
          : s.color;

        ctx.save();
        ctx.strokeStyle = color;
        ctx.lineWidth = s.dashed ? 1.5 : 2.2;
        if (s.dashed) ctx.setLineDash([4, 4]);
        ctx.beginPath();
        s.vals.forEach((v, idx) => {
          const px = toX(data.xs[idx]);
          const py = toY(v);
          idx === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py);
        });
        ctx.stroke();
        ctx.restore();

        if (!s.dashed) {
          s.vals.forEach((v, idx) => {
            const px = toX(data.xs[idx]);
            const py = toY(v);
            ctx.beginPath();
            ctx.arc(px, py, 3.2, 0, Math.PI * 2);
            ctx.fillStyle = color;
            ctx.fill();
            if (!customW) regions.push({ px, py, rowIndex: idx });
          });
        }
      });

      if (!customW) hitRegions[kind] = regions;
    }

    function attachTooltip(canvas, kind) {
      canvas.addEventListener("mousemove", (e) => {
        const rect = canvas.getBoundingClientRect();
        const mx = e.clientX - rect.left;
        const my = e.clientY - rect.top;
        let closest = null;
        let bestDist = 24;
        for (const pt of hitRegions[kind]) {
          const d = Math.hypot(pt.px - mx, pt.py - my);
          if (d < bestDist) { bestDist = d; closest = pt; }
        }
        if (!closest) { tooltipEl.style.opacity = 0; return; }
        const r = ROWS[closest.rowIndex];
        tooltipEl.innerHTML = `
          <div><strong>n = ${r.n}</strong> (W = ${r.W})</div>
          <div style="color:var(--rekursif); margin-top:4px;">Rekursif T(n): ${fmtNum(r.strange_time_ms, 4)} ms</div>
          <div style="color:var(--iteratif);">Iteratif T(n): ${fmtNum(r.friday_time_ms, 4)} ms</div>
          <div style="color:var(--text-secondary); margin-top:4px;">
            C<sub>rekursif</sub>: ${Number(r.strange_ops).toLocaleString("id-ID")}<br/>
            C<sub>iteratif</sub>: ${Number(r.friday_ops).toLocaleString("id-ID")}
          </div>
        `;
        tooltipEl.style.left = (e.clientX + 12) + "px";
        tooltipEl.style.top = (e.clientY - 12) + "px";
        tooltipEl.style.opacity = 1;
      });
      canvas.addEventListener("mouseleave", () => { tooltipEl.style.opacity = 0; });
    }

    function exportPNG() {
      const exp = document.createElement("canvas");
      exp.width = 1600;
      exp.height = 720;
      const ctx = exp.getContext("2d");
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(0, 0, 1600, 720);

      ctx.fillStyle = "#111827";
      ctx.font = "600 20px Inter, Segoe UI, sans-serif";
      ctx.fillText("Benchmark 0/1 Knapsack: Rekursif DFS Backtracking vs Iteratif DP", 40, 38);
      ctx.fillStyle = "#6b7280";
      ctx.font = "14px Inter, Segoe UI, sans-serif";
      const modeName = (ROWS[0]?.scenario_mode || "balanced");
      ctx.fillText(`Skenario: ${modeName} | Skala: ${useLogScale ? "Log10" : "Linear"} | Hijau: Rekursif DFS | Oranye: Iteratif DP`, 40, 62);

      const c1 = document.createElement("canvas");
      drawChart(c1, "time", "light", 740, 580, "1. Running Time Empiris T(n) [ms]");
      ctx.drawImage(c1, 30, 95);

      const c2 = document.createElement("canvas");
      drawChart(c2, "ops", "light", 740, 580, "2. Operasi Dasar C(n) & Kurva Teoritis c*g(n)");
      ctx.drawImage(c2, 820, 95);

      const link = document.createElement("a");
      link.download = `grafik_knapsack_${modeName}.png`;
      link.href = exp.toDataURL("image/png");
      link.click();
    }

    function redrawAll() {
      const boxT = document.getElementById("boxTime");
      const boxO = document.getElementById("boxOps");
      const dual = document.getElementById("dualCanvas");

      boxT.classList.toggle("hidden", viewMode === "ops");
      boxO.classList.toggle("hidden", viewMode === "time");
      dual.classList.toggle("single", viewMode !== "both");

      if (viewMode !== "ops") drawChart(chartTimeEl, "time", "dark");
      if (viewMode !== "time") drawChart(chartOpsEl, "ops", "dark");
    }

    document.getElementById("btnLinear").addEventListener("click", () => {
      useLogScale = false;
      document.getElementById("btnLinear").classList.add("active");
      document.getElementById("btnLog").classList.remove("active");
      redrawAll();
    });

    document.getElementById("btnLog").addEventListener("click", () => {
      useLogScale = true;
      document.getElementById("btnLog").classList.add("active");
      document.getElementById("btnLinear").classList.remove("active");
      redrawAll();
    });

    document.getElementById("chkTheory").addEventListener("change", (e) => {
      showTheory = e.target.checked;
      redrawAll();
    });

    document.querySelectorAll("[data-view]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-view]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        viewMode = btn.dataset.view;
        redrawAll();
      });
    });

    document.getElementById("btnExport").addEventListener("click", exportPNG);
    window.addEventListener("resize", () => { renderSummary(); redrawAll(); });

    if (ROWS.length > 0) {
      renderSummary();
      renderTables();
      redrawAll();
      attachTooltip(chartTimeEl, "time");
      attachTooltip(chartOpsEl, "ops");
    }
  </script>
</body>
</html>
"""
