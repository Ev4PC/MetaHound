from pathlib import Path
from typing import List, Dict, Any, Optional
from jinja2 import Environment, BaseLoader, select_autoescape

HTML_TMPL = """
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>MetaHound Report</title>
  <style>
    :root {
      --bg:#0b0c10; --panel:#111317; --muted:#9aa3af; --text:#e5e7eb;
      --green:#16a34a; --yellow:#ca8a04; --red:#dc2626; --border:#1f2937;
      --chip:#0f172a; --chip-border:#1e293b;
    }
    body { background: var(--bg); color: var(--text); font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Arial; margin: 24px; }
    h1 { margin: 0 0 4px 0; }
    .muted { color: var(--muted); font-size: 14px; }
    .card { background: var(--panel); border:1px solid var(--border); border-radius: 14px; padding: 16px 18px; margin: 14px 0; }
    .row { display:flex; gap:12px; align-items:center; flex-wrap:wrap }
    .badge { padding: 2px 8px; border-radius: 999px; font-weight: 700; font-size: 12px; }
    .b-low { background: rgba(22,163,74,.15); color: #86efac; border:1px solid rgba(22,163,74,.35); }
    .b-medium { background: rgba(202,138,4,.15); color: #fde68a; border:1px solid rgba(202,138,4,.35); }
    .b-high { background: rgba(220,38,38,.15); color: #fca5a5; border:1px solid rgba(220,38,38,.35); }
    code { background:#0b1220; border:1px solid var(--chip-border); padding:2px 6px; border-radius:8px; }
    ul { margin: 8px 0 0 18px; }
    .kv { display:grid; grid-template-columns: 160px 1fr; gap:8px; }
    .kv div { padding:2px 0; }
    .hr { height:1px; background: var(--border); margin:10px 0; }
    .small { font-size: 12px; color: var(--muted); }
    table { width:100%; border-collapse: collapse; }
    th, td { border:1px solid var(--border); padding:8px; text-align:left; }
    th { background:#0f1116; }
  </style>
</head>
<body>
  <h1>MetaHound — Informe</h1>
  <div class="muted">Total analizados: {{ results|length }} · v{{ version }} · perfil: <code>{{ profile }}</code></div>

  <!-- Resumen -->
  <div class="card">
    <h3 style="margin:0">Resumen de riesgo</h3>
    <div class="hr"></div>
    <table>
      <thead>
        <tr>
          <th>Archivo</th><th>Tipo</th><th>SHA256</th><th>Score</th><th>Nivel</th>
        </tr>
      </thead>
      <tbody>
        {% for r in summary %}
          {% set level = (r.risk.level if r.risk else 'low') %}
          {% set badge_class = 'b-low' if level=='low' else ('b-medium' if level=='medium' else 'b-high') %}
          <tr>
            <td>{{ r.path }}</td>
            <td>{{ r.type }}</td>
            <td><code>{{ r.hash }}</code></td>
            <td>{{ r.risk.score if r.risk else 0 }}</td>
            <td><span class="badge {{ badge_class }}">{{ level|upper }}</span></td>
          </tr>
        {% endfor %}
      </tbody>
    </table>
  </div>

  {% for r in results %}
  {% set risk = r.risk or {} %}
  {% set level = risk.level or 'low' %}
  {% set badge_class = 'b-low' if level=='low' else ('b-medium' if level=='medium' else 'b-high') %}
  <div class="card">
    <div class="row">
      <h3 style="margin:0">{{ r.path }}</h3>
      <span class="badge {{ badge_class }}">{{ level|upper }} · score {{ risk.score or 0 }}</span>
    </div>
    <div class="small">Tipo: <code>{{ r.type }}</code> · SHA256: <code>{{ r.hash }}</code></div>

    {% if r.error %}
      <div class="hr"></div>
      <div style="color:#f87171"><strong>Error:</strong> {{ r.error }}</div>
    {% endif %}

    <div class="hr"></div>
    <div class="row">
      <strong>Hallazgos</strong>
      <span class="small">(claves sensibles, emails, rutas, IPs, fechas)</span>
    </div>
    <ul>
      {% if risk.findings.emails %}
        <li><strong>Emails:</strong>
          {% for e in risk.findings.emails %}<code>{{ e }}</code> {% endfor %}
        </li>
      {% endif %}
      {% if risk.findings.usernames %}
        <li><strong>Usuarios/Autores:</strong>
          {% for u in risk.findings.usernames %}<code>{{ u }}</code> {% endfor %}
        </li>
      {% endif %}
      {% if risk.findings.paths %}
        <li><strong>Rutas:</strong>
          {% for p in risk.findings.paths %}<code>{{ p }}</code> {% endfor %}
        </li>
      {% endif %}
      {% if risk.findings.ipv4 %}
        <li><strong>IPv4:</strong>
          {% for ip in risk.findings.ipv4 %}<code>{{ ip }}</code> {% endfor %}
        </li>
      {% endif %}
      {% if risk.findings.dates %}
        <li><strong>Fechas:</strong>
          {% for d in risk.findings.dates %}<code>{{ d }}</code> {% endfor %}
        </li>
      {% endif %}
      {% if not (risk.findings.emails or risk.findings.usernames or risk.findings.paths or risk.findings.ipv4 or risk.findings.dates) %}
        <li class="small">Sin hallazgos sensibles.</li>
      {% endif %}
    </ul>

    <div class="hr"></div>
    <div class="row"><strong>Metadatos</strong> <span class="small">(vista rápida)</span></div>
    <div class="kv">
      {% for k, v in r.metadata.items() %}
        <div class="small"><code>{{ k }}</code></div>
        <div>{{ v }}</div>
      {% endfor %}
    </div>
  </div>
  {% endfor %}
</body>
</html>
"""

class HTMLReport:
    def render(
        self,
        results: List[Dict[str, Any]],
        out_path: Path,
        version: Optional[str] = "0.0.0",
        profile: str = "normal",
    ) -> None:
        # Ordenar para el resumen (de mayor a menor score)
        summary = sorted(
            results,
            key=lambda r: (r.get("risk", {}) or {}).get("score", 0),
            reverse=True,
        )
        env = Environment(loader=BaseLoader(), autoescape=select_autoescape())
        tmpl = env.from_string(HTML_TMPL)
        html = tmpl.render(results=results, version=version, profile=profile, summary=summary)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(html, encoding="utf-8")
