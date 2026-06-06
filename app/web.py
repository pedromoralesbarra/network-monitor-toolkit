from fastapi.responses import HTMLResponse


def render_web_app() -> HTMLResponse:
    html = """<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Network Monitor Toolkit</title>
  <style>
    :root {
      color-scheme: light;
      --bg: #f6f7f9;
      --panel: #ffffff;
      --text: #1e242c;
      --muted: #667085;
      --line: #d8dee8;
      --accent: #0f766e;
      --accent-dark: #115e59;
      --danger: #b42318;
      --warn: #b54708;
      --ok: #067647;
    }

    * {
      box-sizing: border-box;
    }

    body {
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: Arial, Helvetica, sans-serif;
    }

    header {
      background: #ffffff;
      border-bottom: 1px solid var(--line);
      padding: 18px 24px;
    }

    header h1 {
      margin: 0;
      font-size: 22px;
      line-height: 1.2;
    }

    header p {
      margin: 6px 0 0;
      color: var(--muted);
      font-size: 14px;
    }

    main {
      display: grid;
      grid-template-columns: minmax(300px, 420px) minmax(0, 1fr);
      gap: 18px;
      width: min(1180px, calc(100% - 32px));
      margin: 18px auto;
    }

    section {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 18px;
    }

    h2 {
      margin: 0 0 14px;
      font-size: 16px;
    }

    label {
      display: block;
      margin: 12px 0 6px;
      color: #344054;
      font-size: 13px;
      font-weight: 700;
    }

    input,
    select {
      width: 100%;
      min-height: 40px;
      border: 1px solid #c7d0dd;
      border-radius: 6px;
      padding: 8px 10px;
      font-size: 14px;
      background: #ffffff;
      color: var(--text);
    }

    input:focus,
    select:focus {
      border-color: var(--accent);
      outline: 3px solid rgba(15, 118, 110, 0.16);
    }

    button {
      min-height: 40px;
      border: 0;
      border-radius: 6px;
      padding: 8px 12px;
      background: var(--accent);
      color: #ffffff;
      cursor: pointer;
      font-size: 14px;
      font-weight: 700;
    }

    button:hover {
      background: var(--accent-dark);
    }

    button.secondary {
      background: #475467;
    }

    button.secondary:hover {
      background: #344054;
    }

    .row {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
    }

    .actions {
      display: flex;
      gap: 10px;
      margin-top: 16px;
    }

    .status {
      min-height: 38px;
      margin-top: 14px;
      padding: 10px 12px;
      border: 1px solid var(--line);
      border-radius: 6px;
      background: #f9fafb;
      color: var(--muted);
      font-size: 14px;
    }

    .status.ok {
      border-color: rgba(6, 118, 71, 0.35);
      color: var(--ok);
      background: #ecfdf3;
    }

    .status.error {
      border-color: rgba(180, 35, 24, 0.35);
      color: var(--danger);
      background: #fef3f2;
    }

    .grid {
      display: grid;
      grid-template-columns: 1fr;
      gap: 18px;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }

    th,
    td {
      border-bottom: 1px solid var(--line);
      padding: 10px 8px;
      text-align: left;
      vertical-align: top;
    }

    th {
      color: #344054;
      font-size: 12px;
      text-transform: uppercase;
    }

    .pill {
      display: inline-block;
      min-width: 56px;
      border-radius: 999px;
      padding: 3px 8px;
      text-align: center;
      font-size: 12px;
      font-weight: 700;
    }

    .pill.ok {
      background: #dcfae6;
      color: var(--ok);
    }

    .pill.warning {
      background: #fef0c7;
      color: var(--warn);
    }

    .pill.down,
    .pill.error {
      background: #fee4e2;
      color: var(--danger);
    }

    pre {
      min-height: 190px;
      max-height: 360px;
      overflow: auto;
      margin: 0;
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 12px;
      background: #101828;
      color: #f2f4f7;
      font-size: 13px;
      white-space: pre-wrap;
    }

    .hidden {
      display: none;
    }

    .muted {
      color: var(--muted);
      font-size: 13px;
    }

    @media (max-width: 860px) {
      main {
        grid-template-columns: 1fr;
      }
    }
  </style>
</head>
<body>
  <header>
    <h1>Network Monitor Toolkit</h1>
    <p>Panel web local para revisar DNS, puertos TCP y servicios HTTP/HTTPS.</p>
  </header>

  <main>
    <section>
      <h2>Nueva revision</h2>
      <form id="check-form">
        <label for="check-type">Tipo</label>
        <select id="check-type" name="check_type">
          <option value="dns">DNS / IP</option>
          <option value="tcp">Puerto TCP</option>
          <option value="http">HTTP / HTTPS</option>
        </select>

        <label for="target">Dominio o IP</label>
        <input id="target" name="target" placeholder="example.com" required maxlength="253">

        <div id="tcp-fields" class="hidden">
          <label for="port">Puerto</label>
          <input id="port" name="port" type="number" min="1" max="65535" placeholder="443">
        </div>

        <div id="http-fields" class="hidden">
          <div class="row">
            <div>
              <label for="scheme">Protocolo</label>
              <select id="scheme" name="scheme">
                <option value="https">HTTPS</option>
                <option value="http">HTTP</option>
              </select>
            </div>
            <div>
              <label for="path">Ruta</label>
              <input id="path" name="path" value="/" maxlength="120">
            </div>
          </div>
        </div>

        <div class="row">
          <div>
            <label for="name">Nombre</label>
            <input id="name" name="name" placeholder="revision local" maxlength="80">
          </div>
          <div>
            <label for="timeout">Timeout</label>
            <input id="timeout" name="timeout" type="number" min="0.2" max="15" step="0.1" value="3">
          </div>
        </div>

        <label for="api-key">API key</label>
        <input id="api-key" name="api_key" type="password" autocomplete="off">

        <div class="actions">
          <button type="submit">Ejecutar</button>
          <button type="button" class="secondary" id="refresh">Actualizar</button>
        </div>
        <div id="status" class="status">Listo.</div>
      </form>
    </section>

    <div class="grid">
      <section>
        <h2>Resultado</h2>
        <table>
          <thead>
            <tr>
              <th>Destino</th>
              <th>Tipo</th>
              <th>Estado</th>
              <th>Latencia</th>
              <th>HTTP</th>
            </tr>
          </thead>
          <tbody id="results">
            <tr><td colspan="5" class="muted">Sin revisiones cargadas.</td></tr>
          </tbody>
        </table>
      </section>

      <section>
        <h2>Historico</h2>
        <table>
          <thead>
            <tr>
              <th>Fecha</th>
              <th>Nombre</th>
              <th>OK</th>
              <th>Problemas</th>
              <th>Reporte</th>
            </tr>
          </thead>
          <tbody id="runs">
            <tr><td colspan="5" class="muted">Cargando...</td></tr>
          </tbody>
        </table>
      </section>

      <section>
        <h2>Reporte Markdown</h2>
        <pre id="report">Selecciona un reporte.</pre>
      </section>
    </div>
  </main>

  <script>
    const form = document.querySelector("#check-form");
    const typeInput = document.querySelector("#check-type");
    const tcpFields = document.querySelector("#tcp-fields");
    const httpFields = document.querySelector("#http-fields");
    const statusBox = document.querySelector("#status");
    const resultsBody = document.querySelector("#results");
    const runsBody = document.querySelector("#runs");
    const reportBox = document.querySelector("#report");

    function authHeaders() {
      const key = document.querySelector("#api-key").value.trim();
      return key ? {"X-API-Key": key} : {};
    }

    function setStatus(text, kind = "") {
      statusBox.textContent = text;
      statusBox.className = `status ${kind}`;
    }

    function escapeHtml(value) {
      return String(value).replace(/[&<>"']/g, (char) => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;",
      }[char]));
    }

    function updateFields() {
      const type = typeInput.value;
      tcpFields.classList.toggle("hidden", type !== "tcp");
      httpFields.classList.toggle("hidden", type !== "http");
    }

    function statusPill(status) {
      return `<span class="pill ${status}">${status}</span>`;
    }

    function renderResults(run) {
      resultsBody.innerHTML = run.results.map((item) => {
        const target = item.target.port
          ? `${item.target.host}:${item.target.port}`
          : item.target.host;
        return `<tr>
          <td>${escapeHtml(target)}</td>
          <td>${escapeHtml(item.target.check_type)}</td>
          <td>${statusPill(item.status)}</td>
          <td>${item.latency_ms.toFixed(1)} ms</td>
          <td>${escapeHtml(item.http_status ?? "-")}</td>
        </tr>`;
      }).join("");
    }

    async function fetchJson(url, options = {}) {
      const response = await fetch(url, options);
      if (!response.ok) {
        let detail = "Error de la API.";
        try {
          const payload = await response.json();
          detail = Array.isArray(payload.detail)
            ? payload.detail.map((item) => item.msg).join(" ")
            : payload.detail || detail;
        } catch (_) {
          detail = response.statusText || detail;
        }
        throw new Error(detail);
      }
      return response.json();
    }

    async function loadRuns() {
      try {
        const runs = await fetchJson("/runs", {headers: authHeaders()});
        if (!runs.length) {
          runsBody.innerHTML = `<tr><td colspan="5" class="muted">Sin historico.</td></tr>`;
          return;
        }
        runsBody.innerHTML = runs.map((run) => {
          const problems = run.warning + run.down + run.error;
          return `<tr>
            <td>${escapeHtml(new Date(run.created_at).toLocaleString())}</td>
            <td>${escapeHtml(run.name || "-")}</td>
            <td>${escapeHtml(`${run.ok}/${run.total}`)}</td>
            <td>${escapeHtml(problems)}</td>
            <td><button type="button" data-report="${escapeHtml(run.id)}">Ver</button></td>
          </tr>`;
        }).join("");
      } catch (error) {
        runsBody.innerHTML = `<tr><td colspan="5" class="muted">${escapeHtml(error.message)}</td></tr>`;
      }
    }

    async function loadReport(runId) {
      try {
        const response = await fetch(`/runs/${runId}/report.md`, {headers: authHeaders()});
        if (!response.ok) {
          throw new Error(response.status === 401 ? "API key requerida." : "Reporte no disponible.");
        }
        reportBox.textContent = await response.text();
      } catch (error) {
        reportBox.textContent = error.message;
      }
    }

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const type = typeInput.value;
      const target = {
        host: document.querySelector("#target").value.trim(),
        check_type: type,
      };

      if (type === "tcp") {
        target.port = Number(document.querySelector("#port").value);
      }

      if (type === "http") {
        target.scheme = document.querySelector("#scheme").value;
        target.path = document.querySelector("#path").value.trim() || "/";
      }

      const body = {
        name: document.querySelector("#name").value.trim() || null,
        timeout_seconds: Number(document.querySelector("#timeout").value || "3"),
        targets: [target],
      };

      setStatus("Ejecutando revision...");

      try {
        const run = await fetchJson("/checks", {
          method: "POST",
          headers: {"Content-Type": "application/json", ...authHeaders()},
          body: JSON.stringify(body),
        });
        renderResults(run);
        setStatus(`Revision guardada: ${run.id}`, "ok");
        await loadRuns();
        await loadReport(run.id);
      } catch (error) {
        setStatus(error.message, "error");
      }
    });

    runsBody.addEventListener("click", (event) => {
      const button = event.target.closest("button[data-report]");
      if (button) {
        loadReport(button.dataset.report);
      }
    });

    document.querySelector("#refresh").addEventListener("click", loadRuns);
    typeInput.addEventListener("change", updateFields);

    updateFields();
    loadRuns();
  </script>
</body>
</html>"""
    return HTMLResponse(content=html)
