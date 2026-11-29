/* ═══════════════════════════════════════════════════════════════
   NEXUS AI CORE — script.js
   Modular JavaScript: Three.js background, UI logic, processing
   MODULE ORDER (must stay in this order — each depends on above):
   1. ThreeBackground  2. State  3. UI  4. Logger  5. Steps
   6. UploadModule     7. ColumnModule  8. AlgoModule
   9. DownloadModule   10. FooterClock  11. boot()
   ═══════════════════════════════════════════════════════════════ */

'use strict';

/* ─────────────────────────────────────────────
   1. THREE.JS — Neural Network Background
   ─────────────────────────────────────────────
   Draws an animated particle mesh representing
   a neural network. Mouse movement causes subtle
   parallax displacement.
   ───────────────────────────────────────────── */
const ThreeBackground = (() => {
  let scene, camera, renderer;
  let particles, lines;
  let mouseX = 0, mouseY = 0;
  let targetX = 0, targetY = 0;
  let animFrame;

  const NODE_COUNT    = 120;
  const LINK_DIST     = 140;
  const PARALLAX      = 0.045;
  const nodePositions = [];

  function init() {
    const canvas = document.getElementById('bg-canvas');

    scene  = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(70, innerWidth / innerHeight, 0.1, 1000);
    camera.position.z = 400;

    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    renderer.setSize(innerWidth, innerHeight);
    renderer.setClearColor(0x000000, 0);

    buildParticles();
    buildLines();
    animate();
    window.addEventListener('resize', onResize);
  }

  function buildParticles() {
    const geo = new THREE.BufferGeometry();
    const pos = new Float32Array(NODE_COUNT * 3);

    for (let i = 0; i < NODE_COUNT; i++) {
      const x = (Math.random() - 0.5) * 900;
      const y = (Math.random() - 0.5) * 600;
      const z = (Math.random() - 0.5) * 200;
      pos[i * 3]     = x;
      pos[i * 3 + 1] = y;
      pos[i * 3 + 2] = z;
      nodePositions.push(new THREE.Vector3(x, y, z));
    }
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));

    const mat = new THREE.PointsMaterial({
      color: 0x3a9fff,
      size: 3.5,
      sizeAttenuation: true,
      transparent: true,
      opacity: 0.75,
    });

    particles = new THREE.Points(geo, mat);
    scene.add(particles);
  }

  function buildLines() {
    const points = [];
    const colors = [];

    for (let i = 0; i < NODE_COUNT; i++) {
      for (let j = i + 1; j < NODE_COUNT; j++) {
        const dist = nodePositions[i].distanceTo(nodePositions[j]);
        if (dist < LINK_DIST) {
          const alpha = 1 - dist / LINK_DIST;
          points.push(
            nodePositions[i].x, nodePositions[i].y, nodePositions[i].z,
            nodePositions[j].x, nodePositions[j].y, nodePositions[j].z
          );
          const r1 = 0.14 + alpha * 0.1, g1 = 0.45 * alpha, b1 = 1.0;
          const r2 = 0.5  * alpha,        g2 = 0.2  * alpha, b2 = 1.0;
          colors.push(r1, g1, b1, r2, g2, b2);
        }
      }
    }

    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(points), 3));
    geo.setAttribute('color',    new THREE.BufferAttribute(new Float32Array(colors), 3));

    const mat = new THREE.LineBasicMaterial({
      vertexColors: true,
      transparent: true,
      opacity: 0.22,
    });

    lines = new THREE.LineSegments(geo, mat);
    scene.add(lines);
  }

  function animate() {
    animFrame = requestAnimationFrame(animate);
    const t = Date.now() * 0.0003;

    if (particles) {
      particles.rotation.y = t * 0.12;
      particles.rotation.x = t * 0.06;
    }
    if (lines) {
      lines.rotation.y = t * 0.12;
      lines.rotation.x = t * 0.06;
    }

    targetX += (mouseX - targetX) * PARALLAX;
    targetY += (mouseY - targetY) * PARALLAX;

    camera.position.x = targetX * 80;
    camera.position.y = targetY * -50;
    camera.lookAt(scene.position);

    renderer.render(scene, camera);
  }

  function onResize() {
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(innerWidth, innerHeight);
  }

  function onMouseMove(e) {
    mouseX = (e.clientX / innerWidth)  - 0.5;
    mouseY = (e.clientY / innerHeight) - 0.5;
  }

  return { init, onMouseMove };
})();


/* ─────────────────────────────────────────────
   2. STATE — Central application state
   ─────────────────────────────────────────────
   Single source of truth for all pipeline data.
   ───────────────────────────────────────────── */
const State = {
  fileName:         null,
  jsonData:         null,       // parsed array from API response
  availableColumns: [],         // all column keys detected
  selectedColumns:  [],         // user-selected subset
  selectedAlgo:     null,
  processingResult: null,
};


/* ─────────────────────────────────────────────
   3. UI HELPERS — Error & Loading utilities
   ─────────────────────────────────────────────
   showError, hideError, showProcessing, hideProcessing
   ───────────────────────────────────────────── */
const UI = (() => {
  const banner   = document.getElementById('error-banner');
  const errMsg   = document.getElementById('err-msg');
  const errClose = document.getElementById('err-close');
  const overlay  = document.getElementById('proc-overlay');
  const procLbl  = document.getElementById('proc-label');
  const procBar  = document.getElementById('proc-bar');

  errClose.addEventListener('click', hideError);

  function showError(msg) {
    errMsg.textContent = msg;
    banner.hidden = false;
  }

  function hideError() {
    banner.hidden = true;
  }

  function showProcessing(labelText, durationMs = 2200) {
    procLbl.textContent = labelText;
    procBar.style.width = '0%';
    overlay.hidden = false;

    return new Promise(resolve => {
      let start = null;
      function step(ts) {
        if (!start) start = ts;
        const pct = Math.min(((ts - start) / durationMs) * 100, 95);
        procBar.style.width = pct + '%';

        if (pct > 40) procLbl.textContent = 'RUNNING ALGORITHM…';
        if (pct > 75) procLbl.textContent = 'GENERATING OUTPUT…';

        if (pct < 95) {
          requestAnimationFrame(step);
        } else {
          setTimeout(() => {
            procBar.style.width = '100%';
            setTimeout(() => {
              overlay.hidden = true;
              resolve();
            }, 300);
          }, 200);
        }
      }
      requestAnimationFrame(step);
    });
  }

  function hideProcessing() {
    overlay.hidden = true;
  }

  return { showError, hideError, showProcessing, hideProcessing };
})();


/* ─────────────────────────────────────────────
   4. LOGGER — Real-time status log panel
   ─────────────────────────────────────────────
   MUST be defined BEFORE UploadModule and all
   other modules that call Logger.log().

   Types: 'info' | 'loading' | 'success' | 'error' | 'processing'
   Usage:
     Logger.log('message', 'info')          → appends new entry, returns ref
     Logger.update(ref, 'message', 'success') → updates entry in-place
     Logger.clearLog()                      → wipes all entries
   ───────────────────────────────────────────── */
const Logger = (() => {
  const body     = document.getElementById('log-body');
  const countEl  = document.getElementById('log-count');
  const clearBtn = document.getElementById('log-clear');

  let entryCount  = 0;
  let activeEntry = null;   // currently pulsing loading entry

  const ICONS = {
    info:       '◈',
    loading:    '◌',
    success:    '✓',
    error:      '✕',
    processing: '⬡',
  };

  clearBtn.addEventListener('click', clearLog);

  function getTimestamp() {
    return new Date().toTimeString().slice(0, 8);
  }

  /* Remove the placeholder text on first real entry */
  function clearEmpty() {
    const empty = body.querySelector('.log-empty');
    if (empty) empty.remove();
  }

  /* Append a new log row — returns DOM ref so caller can update it later */
  function log(message, type = 'info') {
    clearEmpty();

    // Stop pulsing previous loading entry
    if (activeEntry) {
      activeEntry.classList.remove('log-active');
      activeEntry = null;
    }

    const entry = document.createElement('div');
    entry.className = `log-entry log-entry--${type}`;

    if (type === 'loading' || type === 'processing') {
      entry.classList.add('log-active');
      activeEntry = entry;
    }

    entry.innerHTML = `
      <span class="log-icon">${ICONS[type] || '◈'}</span>
      <span class="log-msg">${message}</span>
      <span class="log-ts">${getTimestamp()}</span>
    `;

    body.appendChild(entry);
    entryCount++;
    countEl.textContent = `${entryCount} event${entryCount !== 1 ? 's' : ''}`;

    // Always scroll to the newest entry
    body.scrollTop = body.scrollHeight;

    return entry;
  }

  /* Update an existing entry in-place (e.g. loading → success) */
  function update(entryRef, message, newType) {
    if (!entryRef) return;
    const msgEl  = entryRef.querySelector('.log-msg');
    const tsEl   = entryRef.querySelector('.log-ts');
    const iconEl = entryRef.querySelector('.log-icon');

    if (msgEl)  msgEl.textContent  = message;
    if (tsEl)   tsEl.textContent   = getTimestamp();
    if (newType) {
      entryRef.className = `log-entry log-entry--${newType}`;
      if (iconEl) iconEl.textContent = ICONS[newType] || '◈';
    }

    entryRef.classList.remove('log-active');
    if (entryRef === activeEntry) activeEntry = null;
  }

  function clearLog() {
    body.innerHTML = '<div class="log-empty">Log cleared — awaiting next action…</div>';
    entryCount = 0;
    countEl.textContent = '0 events';
    activeEntry = null;
  }

  return { log, update, clearLog };
})();


/* ─────────────────────────────────────────────
   5. STEP TRACKER — Visual pipeline progress
   ─────────────────────────────────────────────
   Activates / marks done each numbered step.
   ───────────────────────────────────────────── */
const Steps = (() => {
  const els = [
    document.getElementById('step-1'),
    document.getElementById('step-2'),
    document.getElementById('step-3'),
    document.getElementById('step-4'),
  ];

  function setActive(n) {
    els.forEach((el, i) => {
      el.classList.remove('active', 'done');
      if (i < n - 1) el.classList.add('done');
      if (i === n - 1) el.classList.add('active');
    });
  }

  return { setActive };
})();


/* ─────────────────────────────────────────────
   6. UPLOAD MODULE — Button 1
   ─────────────────────────────────────────────
   Flow:
     1. Button click → opens OS file picker
     2. User selects a .json file
     3. File is validated (extension check)
     4. File is sent to Flask API via FormData POST
     5. API response rows + columns stored in State
     6. Column dropdown unlocked

   TO CONNECT YOUR FLASK API:
     Replace the URL in fetch() below with your endpoint.
     Your Flask route must accept:  request.files['file']
     Your Flask route must return:  JSON array of row objects
                                    OR { data: [ {...}, ... ] }
   ───────────────────────────────────────────── */
const UploadModule = (() => {
  const btnUpload    = document.getElementById('btn-upload');
  const fileInput    = document.getElementById('file-input');
  const uploadStatus = document.getElementById('upload-status');
  const btnColumns   = document.getElementById('btn-columns');

  /* Step 1: button click → trigger hidden file input */
  btnUpload.addEventListener('click', () => {
    Logger.log('File picker opened…', 'info');
    fileInput.click();   // opens OS file selector dialog
  });

  /* Step 2: file chosen → validate + send to API */
  fileInput.addEventListener('change', handleFile);

  async function handleFile(e) {
    const file = e.target.files[0];
    if (!file) return;
    UI.hideError();

    Logger.log(`File selected: "${file.name}"`, 'info');

    /* Validate: must be .json extension */
    if (!file.name.toLowerCase().endsWith('.json')) {
      Logger.log(`Invalid file type — "${file.name}" is not a JSON file`, 'error');
      UI.showError(`"${file.name}" is not a JSON file. Please upload a valid .json file.`);
      fileInput.value = '';
      return;
    }

    const loadEntry = Logger.log(`Sending "${file.name}" to Flask API…`, 'loading');

    try {
      /* Build multipart FormData — browser sets Content-Type automatically */
      const formData = new FormData();
      formData.append('file', file);   // key must match request.files['file'] in Flask

      /* ───────────────────────────────────────────
         👇 REPLACE THIS URL WITH YOUR FLASK ENDPOINT
         Example: 'http://127.0.0.1:5000/upload'
         ─────────────────────────────────────────── */
      const response = await fetch('http://127.0.0.1:5000/json_uploader', {
        method: 'POST',
        body: formData,
        /* ⚠️ Do NOT manually set Content-Type here —
           the browser must set it with the multipart boundary */
      });

      if (!response.ok) {
        throw new Error(`Server returned ${response.status} — ${response.statusText}`);
      }

      const parsed = await response.json();

      /* Normalise: accept array or { data: [...] } */
      let rows = Array.isArray(parsed) ? parsed
               : parsed.data && Array.isArray(parsed.data) ? parsed.data
               : null;

      if (!rows || rows.length === 0) {
        throw new Error('API returned empty or invalid data. Expected a non-empty array.');
      }

      /* Extract column names from first row */
      const cols = Object.keys(rows[0]);
      if (cols.length === 0) {
        throw new Error('No columns found in API response.');
      }

      /* Store everything in global State */
      State.fileName         = file.name;
      State.jsonData         = rows;
      State.availableColumns = cols;
      State.selectedColumns  = [];

      /* Update UI feedback */
      uploadStatus.textContent = `✓ ${file.name} (${rows.length} rows)`;
      btnColumns.disabled = false;
      Steps.setActive(2);

      Logger.update(loadEntry, `"${file.name}" processed — ${rows.length} rows, ${cols.length} columns`, 'success');
      Logger.log(`Columns received: ${cols.join(', ')}`, 'info');

      /* Reset all downstream modules */
      ColumnModule.reset();
      AlgoModule.reset();
      DownloadModule.reset();

    } catch (err) {
      Logger.update(loadEntry, `API call failed: ${err.message}`, 'error');
      UI.showError(`API Error: ${err.message}`);
      fileInput.value = '';   // allow re-selection of same file
    }
  }

  return {};
})();


/* ─────────────────────────────────────────────
   7. COLUMN MODULE — Button 2
   ─────────────────────────────────────────────
   Populates a checkbox dropdown from columns
   detected in the API response.
   Renders selected columns as removable tags.
   ───────────────────────────────────────────── */
const ColumnModule = (() => {
  const btnColumns = document.getElementById('btn-columns');
  const dropdown   = document.getElementById('col-dropdown');
  const colList    = document.getElementById('col-list');
  const colTags    = document.getElementById('col-tags');
  const ddClose    = document.getElementById('col-dd-close');
  const colConfirm = document.getElementById('col-confirm');
  const btnAlgo    = document.getElementById('btn-algo');

  btnColumns.addEventListener('click', openDropdown);
  ddClose.addEventListener('click', closeDropdown);
  colConfirm.addEventListener('click', confirmSelection);

  /* Close dropdown when clicking outside */
  document.addEventListener('click', e => {
    if (!dropdown.hidden &&
        !dropdown.contains(e.target) &&
        e.target !== btnColumns) {
      closeDropdown();
    }
  });

  function openDropdown() {
    Logger.log(`Column selector opened — ${State.availableColumns.length} columns available`, 'info');
    populateList();
    dropdown.hidden = false;
  }

  function closeDropdown() {
    dropdown.hidden = true;
  }

  function populateList() {
    colList.innerHTML = '';
    State.availableColumns.forEach(col => {
      const label = document.createElement('label');
      label.className = 'col-item';

      const cb = document.createElement('input');
      cb.type    = 'checkbox';
      cb.value   = col;
      cb.checked = State.selectedColumns.includes(col);

      label.appendChild(cb);
      label.appendChild(document.createTextNode(col));
      colList.appendChild(label);
    });
  }

  function confirmSelection() {
    const checked = [...colList.querySelectorAll('input[type="checkbox"]:checked')]
      .map(cb => cb.value);

    if (checked.length === 0) {
      Logger.log('Column selection failed — no columns checked', 'error');
      UI.showError('Please select at least one column before confirming.');
      return;
    }

    State.selectedColumns = checked;
    Logger.log(`${checked.length} column(s) selected: ${checked.join(', ')}`, 'success');

    renderTags();
    closeDropdown();
    btnAlgo.disabled = false;
    Steps.setActive(3);
    AlgoModule.reset();
    DownloadModule.reset();
  }

  function renderTags() {
    colTags.innerHTML = '';
    State.selectedColumns.forEach(col => {
      const tag = document.createElement('span');
      tag.className = 'tag';
      tag.innerHTML = `${col}<button class="tag-x" data-col="${col}">✕</button>`;
      colTags.appendChild(tag);
    });

    /* Tag remove buttons */
    colTags.querySelectorAll('.tag-x').forEach(btn => {
      btn.addEventListener('click', () => {
        const removed = btn.dataset.col;
        State.selectedColumns = State.selectedColumns.filter(c => c !== removed);
        Logger.log(`Column removed: "${removed}"`, 'info');
        renderTags();
        if (State.selectedColumns.length === 0) {
          document.getElementById('btn-algo').disabled = true;
          Logger.log('No columns selected — algorithm step locked', 'info');
          Steps.setActive(2);
          AlgoModule.reset();
          DownloadModule.reset();
        }
      });
    });
  }

  function reset() {
    State.selectedColumns = [];
    colTags.innerHTML = '';
    dropdown.hidden = true;
    btnColumns.disabled = !State.fileName;
  }

  return { reset };
})();


/* ─────────────────────────────────────────────
   8. ALGO MODULE — Button 3
   ─────────────────────────────────────────────
   Renders a list of ML algorithms; single select.
   ───────────────────────────────────────────── */
const AlgoModule = (() => {
  const ALGORITHMS = [
    { id: 'linear_regression',   label: 'Linear Regression' },
    { id: 'logistic_regression', label: 'Logistic Regression' },
    { id: 'random_forest',       label: 'Random Forest' },
    { id: 'decision_tree',       label: 'Decision Tree' },
    { id: 'k_means',             label: 'K-Means' },
    { id: 'isolation_forest',    label: 'Isolation Forest' },
    { id: 'xgboost',             label: 'XGBoost' },
  ];

  const btnAlgo     = document.getElementById('btn-algo');
  const dropdown    = document.getElementById('algo-dropdown');
  const algoList    = document.getElementById('algo-list');
  const ddClose     = document.getElementById('algo-dd-close');
  const algoStatus  = document.getElementById('algo-status');
  const btnDownload = document.getElementById('btn-download');

  btnAlgo.addEventListener('click', openDropdown);
  ddClose.addEventListener('click', closeDropdown);

  document.addEventListener('click', e => {
    if (!dropdown.hidden &&
        !dropdown.contains(e.target) &&
        e.target !== btnAlgo) {
      closeDropdown();
    }
  });

  function openDropdown() {
    Logger.log('Algorithm selector opened', 'info');
    renderList();
    dropdown.hidden = false;
  }

  function closeDropdown() {
    dropdown.hidden = true;
  }

  function renderList() {
    algoList.innerHTML = '';
    ALGORITHMS.forEach(algo => {
      const item = document.createElement('div');
      item.className = 'algo-item' + (State.selectedAlgo === algo.id ? ' selected' : '');
      item.dataset.id = algo.id;
      item.innerHTML = `<span class="algo-dot"></span>${algo.label}`;
      item.addEventListener('click', () => selectAlgo(algo));
      algoList.appendChild(item);
    });
  }

  function selectAlgo(algo) {
    State.selectedAlgo = algo.id;
    Logger.log(`Algorithm selected: ${algo.label}`, 'success');
    algoStatus.textContent = `✓ ${algo.label}`;
    closeDropdown();
    btnDownload.disabled = false;
    Steps.setActive(4);
    DownloadModule.reset();
  }

  function reset() {
    State.selectedAlgo = null;
    algoStatus.textContent = '';
    document.getElementById('btn-algo').disabled = State.selectedColumns.length === 0;
    document.getElementById('btn-download').disabled = true;
  }

  return { reset };
})();


/* ─────────────────────────────────────────────
   9. DOWNLOAD MODULE — Button 4
   ─────────────────────────────────────────────
   Runs mock processing on the data returned by
   the Flask API, builds a result JSON file, and
   triggers a browser download.
   ───────────────────────────────────────────── */
const DownloadModule = (() => {
  const btnDownload    = document.getElementById('btn-download');
  const downloadStatus = document.getElementById('download-status');

  btnDownload.addEventListener('click', runPipeline);

  /* Mock ML transformations per selected algorithm */
  function mockProcess(rows, cols, algoId) {
    return rows.map((row, idx) => {
      const processed = { _row_index: idx };

      cols.forEach(col => {
        const val = row[col];
        const num = parseFloat(val);

        if (!isNaN(num)) {
          switch (algoId) {
            case 'linear_regression':
              processed[col] = parseFloat((num * 0.87 + 1.24).toFixed(4));
              break;
            case 'logistic_regression':
              processed[col] = parseFloat((1 / (1 + Math.exp(-num * 0.5))).toFixed(4));
              break;
            case 'random_forest':
              processed[col] = parseFloat((num + (Math.random() - 0.5) * 0.4).toFixed(4));
              break;
            case 'decision_tree':
              processed[col] = num > 0 ? 1 : 0;
              break;
            case 'k_means':
              processed[col] = Math.floor(Math.abs(num) % 5);
              break;
            case 'isolation_forest':
              processed[col] = Math.abs(num) > 2 ? 'ANOMALY' : 'NORMAL';
              break;
            case 'xgboost':
              processed[col] = parseFloat((num * 0.91 + 0.05).toFixed(4));
              break;
            default:
              processed[col] = val;
          }
        } else {
          processed[col] = val;   // passthrough for non-numeric values
        }
      });

      if (['linear_regression','logistic_regression','random_forest','xgboost'].includes(algoId)) {
        processed._confidence = parseFloat((0.7 + Math.random() * 0.28).toFixed(4));
      }
      if (algoId === 'isolation_forest') {
        processed._anomaly_score = parseFloat((-0.1 - Math.random() * 0.8).toFixed(4));
      }

      return processed;
    });
  }

  async function runPipeline() {
    UI.hideError();
    downloadStatus.textContent = '';

    /* Guard: all steps must be complete */
    if (!State.jsonData || State.selectedColumns.length === 0 || !State.selectedAlgo) {
      Logger.log('Pipeline aborted — please complete all steps first', 'error');
      UI.showError('Please complete all steps before downloading.');
      return;
    }

    const algoLabel = State.selectedAlgo.replace(/_/g, ' ').toUpperCase();

    Logger.log('Pipeline initiated…', 'processing');
    const procEntry = Logger.log(
      `Running ${algoLabel} on ${State.selectedColumns.length} column(s) · ${State.jsonData.length} rows…`,
      'loading'
    );

    /* Show animated loading overlay */
    await UI.showProcessing('INITIALISING PIPELINE…', 2400);

    /* Run mock ML processing */
    const processed = mockProcess(State.jsonData, State.selectedColumns, State.selectedAlgo);
    State.processingResult = processed;

    Logger.update(procEntry, `${algoLabel} complete — ${processed.length} rows processed`, 'success');

    const buildEntry = Logger.log('Building output file…', 'loading');

    /* Assemble the result JSON object */
    const resultObj = {
      meta: {
        source_file:      State.fileName,
        selected_columns: State.selectedColumns,
        algorithm:        algoLabel,
        processed_at:     new Date().toISOString(),
        row_count:        processed.length,
      },
      results: processed,
    };

    /* Trigger browser file download */
    const blob = new Blob([JSON.stringify(resultObj, null, 2)], { type: 'application/json' });
    const url  = URL.createObjectURL(blob);
    const a    = document.createElement('a');
    a.href = url;
    a.download = 'processed_results.json';
    a.click();
    URL.revokeObjectURL(url);

    Logger.update(buildEntry, 'processed_results.json generated and downloaded', 'success');
    Logger.log(
      `Pipeline complete ✓ — ${processed.length} rows · ${State.selectedColumns.length} cols · ${algoLabel}`,
      'success'
    );

    downloadStatus.textContent = `✓ processed_results.json saved`;

    /* Render the result preview panel */
    renderResultPanel(resultObj);
  }

  function renderResultPanel(result) {
    const panel = document.getElementById('result-panel');

    document.getElementById('r-file').textContent   = result.meta.source_file;
    document.getElementById('r-cols').textContent   = result.meta.selected_columns.join(', ');
    document.getElementById('r-algo').textContent   = result.meta.algorithm;
    document.getElementById('r-status').textContent = `✓ COMPLETE (${result.meta.row_count} rows)`;
    document.getElementById('rh-time').textContent  = new Date().toLocaleTimeString();

    const table   = document.getElementById('preview-table');
    const preview = result.results.slice(0, 5);
    if (!preview.length) return;

    const headers = Object.keys(preview[0]);
    const thead   = document.createElement('thead');
    const hRow    = document.createElement('tr');
    headers.forEach(h => {
      const th = document.createElement('th');
      th.textContent = h;
      hRow.appendChild(th);
    });
    thead.appendChild(hRow);

    const tbody = document.createElement('tbody');
    preview.forEach(row => {
      const tr = document.createElement('tr');
      headers.forEach(h => {
        const td = document.createElement('td');
        td.textContent = row[h] ?? '—';
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    });

    table.innerHTML = '';
    table.appendChild(thead);
    table.appendChild(tbody);

    panel.hidden = false;
    panel.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  function reset() {
    downloadStatus.textContent = '';
    document.getElementById('result-panel').hidden = true;
    document.getElementById('btn-download').disabled = !State.selectedAlgo;
  }

  return { reset };
})();


/* ─────────────────────────────────────────────
   10. FOOTER CLOCK
   ─────────────────────────────────────────────
   Live UTC clock displayed in the footer bar.
   ───────────────────────────────────────────── */
const FooterClock = (() => {
  const el = document.getElementById('footer-clock');
  function tick() {
    el.textContent = new Date().toISOString().replace('T', ' ').slice(0, 19) + ' UTC';
  }
  tick();
  setInterval(tick, 1000);
  return {};
})();


/* ─────────────────────────────────────────────
   11. BOOT — Initialise everything
   ─────────────────────────────────────────────
   Starts Three.js, binds mouse listener,
   sets step 1 active, logs system ready.
   ───────────────────────────────────────────── */
(function boot() {
  ThreeBackground.init();
  window.addEventListener('mousemove', e => ThreeBackground.onMouseMove(e));
  Steps.setActive(1);
  Logger.log('NEXUS AI Core initialised — system ready', 'success');
})();
