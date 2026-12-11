"""Interfície web visual i intuïtiva per al prototip SeniorLife (coherent amb P10)."""

WEB_HTML = """<!DOCTYPE html>
<html lang="ca">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SeniorLife · Panell de Seguiment i Cura</title>
  <style>
    :root {
      --bg: #eef3f8;
      --card: #ffffff;
      --text: #102a43;
      --muted: #486581;
      --primary: #155eef;
      --primary-hover: #004eeb;
      --ok-bg: #def7ec;
      --ok-text: #03543f;
      --warn-bg: #fef3c7;
      --warn-text: #92400e;
      --crit-bg: #fde8e8;
      --crit-text: #9b1c1c;
      --border: #d9e2ec;
      --radius: 16px;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
      font-size: 17px;
      line-height: 1.5;
      background: var(--bg);
      color: var(--text);
    }
    header {
      background: var(--card);
      border-bottom: 1px solid var(--border);
      padding: 18px 28px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }
    .brand h1 { margin: 0; font-size: 1.4em; letter-spacing: -0.02em; }
    .brand p { margin: 4px 0 0; color: var(--muted); font-size: 0.9em; }
    .header-right {
      display: flex;
      align-items: center;
      gap: 16px;
      margin-left: auto;
    }
    .toolbar { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; }
    select, input, button {
      font: inherit;
      padding: 10px 14px;
      border-radius: 12px;
      border: 1px solid var(--border);
    }
    select, input { background: var(--card); color: var(--text); }
    button {
      background: var(--primary);
      color: #ffffff;
      border: none;
      font-weight: 600;
      cursor: pointer;
      min-height: 44px;
    }
    button:hover { background: var(--primary-hover); }
    button.secondary {
      background: transparent;
      color: var(--text);
      border: 1px solid var(--border);
    }
    button.secondary:hover { background: #f1f5f9; }
    button.docs-btn {
      padding: 7px 12px;
      min-height: 36px;
      font-size: 0.85em;
      background: transparent;
      color: var(--muted);
      border: 1px solid var(--border);
    }
    button.docs-btn:hover { color: var(--text); background: #f8fafc; }
    button.warn-btn { background: #d97706; color: #fff; }
    button.crit-btn { background: #dc2626; color: #fff; }
    button.ok-btn { background: #059669; color: #fff; }

    main {
      max-width: 1180px;
      margin: 24px auto;
      padding: 0 20px 48px;
      display: grid;
      gap: 22px;
    }
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 16px;
    }
    .kpi {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 18px 20px;
    }
    .kpi .label { color: var(--muted); font-size: 0.88em; }
    .kpi .value { font-size: 1.3em; font-weight: 700; margin-top: 4px; }

    .grid-2 {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
      gap: 20px;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 22px;
      box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05);
    }
    .card h2 { margin: 0 0 14px; font-size: 1.2em; }
    .badge {
      display: inline-block;
      padding: 4px 11px;
      border-radius: 999px;
      font-size: 0.8em;
      font-weight: 700;
    }
    .ok { background: var(--ok-bg); color: var(--ok-text); }
    .warn { background: var(--warn-bg); color: var(--warn-text); }
    .crit { background: var(--crit-bg); color: var(--crit-text); }

    .sim-buttons { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; }
    .form-grid { display: grid; gap: 12px; }
    .row-2 {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 12px;
    }
    label {
      display: block;
      font-size: 0.88em;
      font-weight: 600;
      margin-bottom: 4px;
      color: var(--muted);
    }
    .list { display: grid; gap: 12px; margin-top: 12px; }
    .item {
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 14px 16px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 14px;
      flex-wrap: wrap;
    }
    .item small {
      display: block;
      color: var(--muted);
      font-size: 0.88em;
      margin-top: 3px;
    }
    .info-box {
      background: #f8fafc;
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 12px 14px;
      font-size: 0.9em;
      color: var(--muted);
      margin-bottom: 14px;
    }
    #toast {
      padding: 12px 16px;
      border-radius: 12px;
      border: 1px solid var(--primary);
      background: var(--card);
      font-weight: 600;
      display: none;
    }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <h1>SeniorLife · Seguiment i Benestar</h1>
      <p>GLAD Systems · Monitoratge remot, privacitat i alertes</p>
    </div>
    <div class="header-right">
      <div class="toolbar">
        <label for="usuari" style="margin:0;">Pacient:</label>
        <select id="usuari" onchange="actualitzarTot()">
          <option value="MSOLER01">Maria Soler (MSOLER01 · SL-Watch 2)</option>
          <option value="JPUIG02">Josep Puig (JPUIG02 · pendent)</option>
        </select>
      </div>
      <a href="/docs" title="Documentació tècnica de l'API"><button class="docs-btn" type="button">/docs</button></a>
    </div>
  </header>

  <main>
    <div id="toast" role="status"></div>

    <section class="kpi-grid">
      <div class="kpi">
        <div class="label">Estat del perfil mèdic</div>
        <div class="value" id="kpi-perfil">Carregant...</div>
      </div>
      <div class="kpi">
        <div class="label">Paràmetres actius al rellotge</div>
        <div class="value" id="kpi-llindars">—</div>
      </div>
      <div class="kpi">
        <div class="label">Alertes pendents</div>
        <div class="value" id="kpi-alertes">—</div>
      </div>
    </section>

    <div class="grid-2">
      <section class="card">
        <h2>Simulació del wearable (SL-Watch 2)</h2>
        <div class="sim-buttons">
          <button class="ok-btn" type="button" onclick="enviarRapida('freq_cardiaca', 74, 'bpm')">Normal (74 bpm)</button>
          <button class="warn-btn" type="button" onclick="enviarRapida('freq_cardiaca', 128, 'bpm')">Risc mitjà (128 bpm)</button>
          <button class="crit-btn" type="button" onclick="enviarRapida('freq_cardiaca', 150, 'bpm')">Risc alt · 112 (150 bpm)</button>
        </div>
        <form class="form-grid" onsubmit="enviarMesuraForm(event)">
          <div class="row-2">
            <div>
              <label for="serie">Número de sèrie wearable</label>
              <input id="serie" value="SLW-20931" required />
            </div>
            <div>
              <label for="constant">Constant vital</label>
              <select id="constant" onchange="sincronitzarUnitats()">
                <option value="freq_cardiaca" data-u="bpm">Freqüència cardíaca</option>
                <option value="oxigen" data-u="% SpO2">Oxigen en sang</option>
                <option value="temperatura" data-u="°C">Temperatura</option>
                <option value="passos" data-u="passos/dia">Passos</option>
                <option value="son" data-u="hores">Son</option>
                <option value="electrocardiograma" data-u="mV">Electrocardiograma</option>
              </select>
            </div>
          </div>
          <div class="row-2">
            <div>
              <label for="valor">Valor</label>
              <input id="valor" type="number" step="any" value="75" required />
            </div>
            <div>
              <label for="unitats">Unitats</label>
              <input id="unitats" value="bpm" required />
            </div>
          </div>
          <button type="submit">Enviar mesura</button>
        </form>
      </section>

      <section class="card">
        <h2>Perfil mèdic i configuració de llindars (UC-04)</h2>
        <div class="info-box" id="contactes-info">
          <strong>Contactes d'avís:</strong> Dr. Pascual Peña (metge · clau 24 h) · Antonio Garcia (fill · cuidador) · 112 (només risc ALT).
        </div>
        <div style="display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; margin-bottom:14px;">
          <span id="estat-perfil-detall">Comprovant estat...</span>
          <button class="ok-btn" type="button" id="btn-validar" onclick="validarPerfil()">Validar perfil (ACTIU)</button>
        </div>

        <form class="form-grid" onsubmit="crearLlindar(event)">
          <div class="row-2">
            <div>
              <label for="ll-nom">Nom del llindar</label>
              <input id="ll-nom" placeholder="Ex. FC màxima" required />
            </div>
            <div>
              <label for="ll-const">Constant</label>
              <select id="ll-const">
                <option value="freq_cardiaca">freq_cardiaca</option>
                <option value="oxigen">oxigen</option>
                <option value="temperatura">temperatura</option>
                <option value="passos">passos</option>
                <option value="son">son</option>
              </select>
            </div>
          </div>
          <div class="row-2">
            <div>
              <label for="ll-min">Mínim</label>
              <input id="ll-min" type="number" step="any" value="50" required />
            </div>
            <div>
              <label for="ll-max">Màxim</label>
              <input id="ll-max" type="number" step="any" value="110" required />
            </div>
          </div>
          <div class="row-2">
            <div>
              <label for="ll-unit">Unitats</label>
              <input id="ll-unit" value="bpm" required />
            </div>
            <div>
              <label for="ll-risc">Nivell de risc</label>
              <select id="ll-risc">
                <option value="BAIX">BAIX</option>
                <option value="MITJA" selected>MITJA</option>
                <option value="ALT">ALT</option>
              </select>
            </div>
          </div>
          <button class="secondary" type="submit">+ Afegir llindar</button>
        </form>
      </section>
    </div>

    <section class="card">
      <div style="display:flex; justify-content:space-between; align-items:center; gap:12px; flex-wrap:wrap;">
        <h2 style="margin:0;">Alertes i avisos (UC-03)</h2>
        <button class="warn-btn" type="button" onclick="escalarAlertes()">Escalar alertes pendents</button>
      </div>
      <div id="alertes-llista" class="list">Carregant...</div>
    </section>

    <section class="card">
      <h2>Què mesura el rellotge · Llindars i privacitat (NF003)</h2>
      <div id="llindars-llista" class="list">Carregant...</div>
    </section>
  </main>

  <script>
    function avis(text) {
      const el = document.getElementById("toast");
      el.textContent = text;
      el.style.display = "block";
    }
    function usuariActual() {
      return document.getElementById("usuari").value;
    }
    function sincronitzarUnitats() {
      const sel = document.getElementById("constant");
      document.getElementById("unitats").value = sel.options[sel.selectedIndex].dataset.u || "";
    }
    function badgeRisc(risc) {
      if (risc === "ALT") return '<span class="badge crit">RISC ALT</span>';
      if (risc === "MITJA") return '<span class="badge warn">RISC MITJÀ</span>';
      if (risc === "BAIX") return '<span class="badge ok">RISC BAIX</span>';
      return '<span class="badge ok">NORMAL</span>';
    }
    async function enviarRapida(constant, valor, unitats) {
      const cos = {
        numero_serie: document.getElementById("serie").value.trim() || "SLW-20931",
        constant_nom: constant,
        data_hora: new Date().toISOString().replace("Z", "+00:00"),
        valors: [valor],
        unitats
      };
      await postMesura(cos);
    }
    async function enviarMesuraForm(ev) {
      ev.preventDefault();
      const cos = {
        numero_serie: document.getElementById("serie").value.trim(),
        constant_nom: document.getElementById("constant").value,
        data_hora: new Date().toISOString().replace("Z", "+00:00"),
        valors: [parseFloat(document.getElementById("valor").value)],
        unitats: document.getElementById("unitats").value.trim()
      };
      await postMesura(cos);
    }
    async function postMesura(cos) {
      const r = await fetch("/mesures", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(cos)
      });
      const data = await r.json();
      if (!r.ok) {
        avis("Error: " + (data.detail || "No s'ha pogut processar la mesura."));
      } else {
        const nAlertes = (data.alertes || []).length;
        avis(`Mesura desada · Risc: ${data.risc || "CAP"} · Alertes generades: ${nAlertes}`);
      }
      await actualitzarTot();
    }
    async function validarPerfil() {
      const id = usuariActual();
      const r = await fetch(`/usuaris/${id}/perfil/validacio`, { method: "POST" });
      const data = await r.json();
      avis(r.ok ? `Perfil de ${id} validat (ACTIU).` : (data.detail || "Error validant el perfil."));
      await actualitzarTot();
    }
    async function crearLlindar(ev) {
      ev.preventDefault();
      const id = usuariActual();
      const cos = {
        nom: document.getElementById("ll-nom").value.trim(),
        constant_nom: document.getElementById("ll-const").value,
        nivell_minim: parseFloat(document.getElementById("ll-min").value),
        nivell_maxim: parseFloat(document.getElementById("ll-max").value),
        unitats: document.getElementById("ll-unit").value.trim(),
        nivell_risc: document.getElementById("ll-risc").value
      };
      const r = await fetch(`/usuaris/${id}/llindars`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(cos)
      });
      const data = await r.json();
      avis(r.ok ? "Llindar afegit correctament." : (data.detail || "Error afegint el llindar."));
      await actualitzarTot();
    }
    async function canviarActiuLlindar(idLlindar, nom, actiu) {
      const r = await fetch(`/llindars/${idLlindar}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ actiu })
      });
      const data = await r.json();
      if (r.ok) {
        avis(actiu
          ? `Paràmetre '${nom}' activat (SÍ).`
          : `Has apagat '${nom}' (NO). Ja no saltaran alarmes d'aquest paràmetre.`);
      } else {
        avis(data.detail || "Error canviant estat.");
      }
      await actualitzarTot();
    }
    async function confirmarAlerta(idAlerta) {
      const r = await fetch(`/alertes/${idAlerta}/confirmacio`, { method: "POST" });
      const data = await r.json();
      avis(r.ok ? `Alerta #${idAlerta} confirmada.` : (data.detail || "Error confirmant alerta."));
      await actualitzarTot();
    }
    async function escalarAlertes() {
      const r = await fetch("/alertes/escalament", { method: "POST" });
      const data = await r.json();
      avis(r.ok ? `Escalaments executats: ${Array.isArray(data) ? data.length : 0}` : (data.detail || "Error escalant."));
      await actualitzarTot();
    }
    async function carregarPerfil(id) {
      const r = await fetch(`/usuaris/${id}/perfil`);
      const kpi = document.getElementById("kpi-perfil");
      const detall = document.getElementById("estat-perfil-detall");
      const btn = document.getElementById("btn-validar");
      if (!r.ok) {
        kpi.innerHTML = '<span class="badge warn">SENSE PERFIL</span>';
        detall.textContent = "Aquest usuari no té perfil mèdic.";
        btn.style.display = "none";
        return;
      }
      const d = await r.json();
      const esActiu = d.estat === "ACTIU";
      kpi.innerHTML = `<span class="badge ${esActiu ? "ok" : "warn"}">${d.estat}</span>`;
      detall.innerHTML = `Estat actual: <strong>${d.estat}</strong>`;
      btn.style.display = esActiu ? "none" : "inline-block";
    }
    async function carregarLlindars(id) {
      const cont = document.getElementById("llindars-llista");
      const r = await fetch(`/usuaris/${id}/llindars`);
      if (!r.ok) {
        document.getElementById("kpi-llindars").textContent = "0";
        cont.innerHTML = "<p>Cap llindar disponible.</p>";
        return;
      }
      const raw = await r.json();
      const llista = Array.isArray(raw) ? raw : (raw.llindars || []);
      const actius = llista.filter(x => Boolean(x.actiu)).length;
      document.getElementById("kpi-llindars").textContent = `${actius} / ${llista.length}`;

      if (!llista.length) {
        cont.innerHTML = "<p>No hi ha llindars definits per a aquest usuari.</p>";
        return;
      }
      cont.innerHTML = llista.map(l => {
        const idLl = l.id_llindar ?? l.id;
        const esActiu = Boolean(l.actiu);
        const nomSegur = String(l.nom).replace(/'/g, "\\'");
        return `
          <div class="item">
            <div>
              <strong>${l.nom}</strong> · <span>${l.constant_nom}</span> ${badgeRisc(l.nivell_risc)}
              <small>Rang: ${l.nivell_minim} – ${l.nivell_maxim} ${l.unitats} · Monitoratge: <strong>${esActiu ? "SÍ" : "NO (apagat)"}</strong></small>
            </div>
            <button class="secondary" type="button" onclick="canviarActiuLlindar(${idLl}, '${nomSegur}', ${!esActiu})">
              ${esActiu ? "Apagar (NO)" : "Activar (SÍ)"}
            </button>
          </div>
        `;
      }).join("");
    }
    async function carregarAlertes(id) {
      const cont = document.getElementById("alertes-llista");
      const r = await fetch(`/usuaris/${id}/alertes`);
      if (!r.ok) {
        document.getElementById("kpi-alertes").textContent = "0";
        cont.innerHTML = "<p>No s'han pogut carregar les alertes.</p>";
        return;
      }
      const raw = await r.json();
      const llista = Array.isArray(raw) ? raw : (raw.alertes || []);
      const pendents = llista.filter(a => a.estat !== "CONFIRMADA").length;
      document.getElementById("kpi-alertes").textContent = String(pendents);

      if (!llista.length) {
        cont.innerHTML = "<p>No hi ha alertes registrades per a aquest usuari.</p>";
        return;
      }
      cont.innerHTML = llista.map(a => {
        const idAl = a.id_alerta ?? a.id;
        const constant = a.mesura?.constant_nom || a.constant_nom || "—";
        const valors = a.mesura?.valors ? `${a.mesura.valors.join(", ")} ${a.mesura.unitats || ""}` : "";
        const badgeEstat = a.estat === "CONFIRMADA" ? "ok" : (a.estat === "ESCALADA" ? "crit" : "warn");
        let detalls = [];
        if (a.missatge_descriptiu) detalls.push(a.missatge_descriptiu);
        if (a.clau_acces_temporal) detalls.push(`Clau temporal 24 h: ${a.clau_acces_temporal}`);
        if (a.missatge_instruccions) detalls.push(`Instruccions: ${a.missatge_instruccions}`);
        if (a.codi_historia_clinica) detalls.push(`Història clínica: ${a.codi_historia_clinica}`);
        return `
          <div class="item">
            <div>
              <strong>#${idAl} · ${a.tipus}</strong> ${badgeRisc(a.nivell_risc)}
              <span class="badge ${badgeEstat}">${a.estat}</span>
              <small>Constant: ${constant}${valors ? ` (${valors})` : ""} · Telèfon: ${a.telefon_contacte || "—"} · Data: ${a.data_generacio || ""}</small>
              ${detalls.map(d => `<small>${d}</small>`).join("")}
            </div>
            ${a.estat !== "CONFIRMADA"
              ? `<button class="ok-btn" type="button" onclick="confirmarAlerta(${idAl})">Ja ho he vist · m'encarrego jo</button>`
              : ""}
          </div>
        `;
      }).join("");
    }
    async function actualitzarTot() {
      const id = usuariActual();
      await Promise.all([carregarPerfil(id), carregarLlindars(id), carregarAlertes(id)]);
    }
    actualitzarTot();
  </script>
</body>
</html>
"""