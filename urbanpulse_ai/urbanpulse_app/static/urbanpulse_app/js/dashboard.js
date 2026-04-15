const resultOutput = document.getElementById('result-output');
const resultChartElement = document.getElementById('result-chart');
const chartElement = document.getElementById('chart');
const datasetFiltersContainer = document.getElementById('dataset-filters');
const datasetPreviewContainer = document.getElementById('dataset-preview');
const datasetSelect = document.getElementById('dataset-select');
const xFieldSelect = document.getElementById('dataset-x-field');
const yFieldSelect = document.getElementById('dataset-y-field');
const maxRowsInput = document.getElementById('dataset-max-rows');

// ── UI helpers ───────────────────────────────────────────
function setButtonLoading(btn, loading) {
  if (!btn) return;
  if (loading) {
    btn.dataset.originalText = btn.innerHTML;
    btn.innerHTML = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" style="animation:spin .8s linear infinite"><path d="M21 12a9 9 0 1 1-6.219-8.56"/></svg> Loading…';
    btn.disabled = true;
    btn.style.opacity = '0.75';
  } else {
    btn.innerHTML = btn.dataset.originalText || btn.innerHTML;
    btn.disabled = false;
    btn.style.opacity = '';
  }
}

// inject spin keyframe once
const spinStyle = document.createElement('style');
spinStyle.textContent = '@keyframes spin { to { transform: rotate(360deg); } }';
document.head.appendChild(spinStyle);

const FILTER_OPERATORS = [
  { value: 'equals', label: 'Equals' },
  { value: 'contains', label: 'Contains' },
  { value: 'gt', label: 'Greater than' },
  { value: 'gte', label: 'Greater than or equal' },
  { value: 'lt', label: 'Less than' },
  { value: 'lte', label: 'Less than or equal' }
];

async function loadDefaultChart() {
  try {
    renderResult({ status: 'Loading default visualization...' });
    const data = await apiGet('/api/dataset-summary/?dataset=district_census');
    renderResult({ message: 'Default dataset overview loaded. Showing population distribution.' }, data.chart_data || null);
    renderChart(data.chart_data || null);
  } catch (error) {
    renderResult({ error: 'Failed to load default chart: ' + error.message });
  }
}

function renderResultChart(chartData, data) {
  if (!chartData || !chartData.data || !chartData.data.length) {
    document.getElementById('result-chart').innerHTML = '<p style="color: #94a3b8;">No result chart available.</p>';
    return;
  }

  // Clear all chart containers
  for (let i = 1; i <= 4; i++) {
    const chartEl = document.getElementById(`result-chart-${i}`);
    if (chartEl) chartEl.innerHTML = '';
  }

  // Render the original chart in the first container
  Plotly.react(document.getElementById('result-chart-1'), chartData.data, chartData.layout || {});

  // Generate additional charts based on data type
  if (data && data.response_type === 'stress' && data.data) {
    const stressData = data.data;
    const score = stressData.stress_score;

    // Bar chart
    const barData = [{
      type: 'bar',
      x: ['Stress Score'],
      y: [score],
      marker: { color: score > 70 ? 'red' : score > 30 ? 'yellow' : 'green' }
    }];
    const barLayout = {
      title: 'Stress Score Bar Chart',
      paper_bgcolor: 'rgba(0,0,0,0)',
      plot_bgcolor: 'rgba(0,0,0,0)',
      margin: { t: 40, r: 20, b: 40, l: 40 }
    };
    Plotly.react(document.getElementById('result-chart-2'), barData, barLayout);

    // Pie chart showing stress level distribution
    const pieData = [{
      type: 'pie',
      labels: ['Low Stress (0-30)', 'Medium Stress (30-70)', 'High Stress (70-100)'],
      values: [Math.max(0, 30 - score), Math.max(0, Math.min(40, score - 30)), Math.max(0, score - 70)],
      marker: { colors: ['green', 'yellow', 'red'] }
    }];
    const pieLayout = {
      title: 'Stress Level Distribution',
      paper_bgcolor: 'rgba(0,0,0,0)',
      plot_bgcolor: 'rgba(0,0,0,0)'
    };
    Plotly.react(document.getElementById('result-chart-3'), pieData, pieLayout);

    // Scatter plot (single point)
    const scatterData = [{
      type: 'scatter',
      mode: 'markers+text',
      x: [score],
      y: [score],
      text: [`${score.toFixed(1)}`],
      textposition: 'top center',
      marker: { size: 20, color: score > 70 ? 'red' : score > 30 ? 'yellow' : 'green' }
    }];
    const scatterLayout = {
      title: 'Stress Score Scatter',
      xaxis: { title: 'Stress Score' },
      yaxis: { title: 'Stress Score' },
      paper_bgcolor: 'rgba(0,0,0,0)',
      plot_bgcolor: 'rgba(0,0,0,0)',
      margin: { t: 40, r: 20, b: 40, l: 40 }
    };
    Plotly.react(document.getElementById('result-chart-4'), scatterData, scatterLayout);
  } else if (data && data.response_type === 'simulation' && data.data) {
    const simData = data.data;
    // For simulation, show different metrics
    const metrics = ['population_change', 'housing_units_added', 'stress_score'];
    const values = [simData.population_change || 0, simData.housing_units_added || 0, simData.stress_score || 0];

    // Bar chart for metrics
    const barData = [{
      type: 'bar',
      x: metrics,
      y: values,
      marker: { color: ['blue', 'green', 'red'] }
    }];
    const barLayout = {
      title: 'Simulation Metrics',
      paper_bgcolor: 'rgba(0,0,0,0)',
      plot_bgcolor: 'rgba(0,0,0,0)',
      margin: { t: 40, r: 20, b: 40, l: 40 }
    };
    Plotly.react(document.getElementById('result-chart-2'), barData, barLayout);

    // Pie chart
    const pieData = [{
      type: 'pie',
      labels: metrics,
      values: values.map(v => Math.abs(v)),
      marker: { colors: ['blue', 'green', 'red'] }
    }];
    const pieLayout = {
      title: 'Simulation Distribution',
      paper_bgcolor: 'rgba(0,0,0,0)',
      plot_bgcolor: 'rgba(0,0,0,0)'
    };
    Plotly.react(document.getElementById('result-chart-3'), pieData, pieLayout);

    // Line chart (trend)
    const lineData = [{
      type: 'scatter',
      mode: 'lines+markers',
      x: ['Before', 'After'],
      y: [simData.original_stress_score || 50, simData.stress_score || 50],
      line: { color: 'red' }
    }];
    const lineLayout = {
      title: 'Stress Trend',
      paper_bgcolor: 'rgba(0,0,0,0)',
      plot_bgcolor: 'rgba(0,0,0,0)',
      margin: { t: 40, r: 20, b: 40, l: 40 }
    };
    Plotly.react(document.getElementById('result-chart-4'), lineData, lineLayout);
  } else if (data && data.cities) {
    // For ranking data
    const cities = data.cities.slice(0, 5); // Top 5
    const scores = cities.map(c => c.stress_score);

    // Bar chart (already in chart 1)
    // Pie chart for top cities
    const pieData = [{
      type: 'pie',
      labels: cities.map(c => c.city),
      values: scores,
      marker: { colors: ['red', 'orange', 'yellow', 'green', 'blue'] }
    }];
    const pieLayout = {
      title: 'Top Cities Distribution',
      paper_bgcolor: 'rgba(0,0,0,0)',
      plot_bgcolor: 'rgba(0,0,0,0)'
    };
    Plotly.react(document.getElementById('result-chart-2'), pieData, pieLayout);

    // Scatter plot
    const scatterData = [{
      type: 'scatter',
      mode: 'markers+text',
      x: cities.map((_, i) => i + 1),
      y: scores,
      text: cities.map(c => c.city),
      textposition: 'top center',
      marker: { size: 15, color: scores.map(s => s > 70 ? 'red' : s > 30 ? 'yellow' : 'green') }
    }];
    const scatterLayout = {
      title: 'City Rankings Scatter',
      xaxis: { title: 'Rank' },
      yaxis: { title: 'Stress Score' },
      paper_bgcolor: 'rgba(0,0,0,0)',
      plot_bgcolor: 'rgba(0,0,0,0)',
      margin: { t: 40, r: 20, b: 40, l: 40 }
    };
    Plotly.react(document.getElementById('result-chart-3'), scatterData, scatterLayout);

    // Histogram
    const histData = [{
      type: 'histogram',
      x: scores,
      nbinsx: 10,
      marker: { color: 'lightblue' }
    }];
    const histLayout = {
      title: 'Stress Score Distribution',
      paper_bgcolor: 'rgba(0,0,0,0)',
      plot_bgcolor: 'rgba(0,0,0,0)',
      margin: { t: 40, r: 20, b: 40, l: 40 }
    };
    Plotly.react(document.getElementById('result-chart-4'), histData, histLayout);
  }
}

function renderResult(message, chartData = null) {
  let html = '';
  if (chartData && !message?.error) {
    if (typeof message === 'string') {
      html = `<p>${message}</p>`;
    } else if (message && Object.keys(message).length) {
      html = '<p style="color: #94a3b8;">Data returned successfully. See charts below.</p>';
    } else {
      html = '<p style="color: #94a3b8;">Visualization rendered below.</p>';
    }
  } else if (typeof message === 'string') {
    html = `<p>${message}</p>`;
  } else {
    html = `<pre>${JSON.stringify(message, null, 2)}</pre>`;
  }
  resultOutput.innerHTML = html;
  if (chartData) {
    renderResultChart(chartData, message);
  } else {
    clearResultChart();
  }
}

function renderChart(chartData) {
  if (!chartData || !chartData.data) {
    chartElement.innerHTML = '<p style="color:var(--muted);padding:20px;text-align:center;">No chart available for this response.</p>';
    return;
  }

  const layout = Object.assign({
    paper_bgcolor: 'rgba(0,0,0,0)',
    plot_bgcolor:  'rgba(0,0,0,0)',
    font: { family: 'Inter, system-ui, sans-serif', color: '#1a2340' },
    margin: { t: 40, r: 20, b: 60, l: 60 },
  }, chartData.layout || {});

  Plotly.react(chartElement, chartData.data, layout);
}

function getCsrfToken() {
  const meta = document.querySelector('meta[name="csrf-token"]');
  return meta ? meta.getAttribute('content') : null;
}

async function apiGet(path) {
  const res = await fetch(path, {
    credentials: 'same-origin'
  });
  if (!res.ok) throw new Error(`Request failed ${res.status}`);
  return res.json();
}

async function apiPost(path, payload) {
  const csrfToken = getCsrfToken();
  const headers = { 'Content-Type': 'application/json' };
  if (csrfToken) {
    headers['X-CSRFToken'] = csrfToken;
  }

  const res = await fetch(path, {
    method: 'POST',
    credentials: 'same-origin',
    headers,
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.error || `Request failed ${res.status}`);
  }
  return res.json();
}

function createFilterRow(columns, values = {}) {
  const row = document.createElement('div');
  row.className = 'dataset-filter-row';

  const fieldSelect = document.createElement('select');
  fieldSelect.className = 'dataset-filter-field';
  fieldSelect.innerHTML = '<option value="">Filter field</option>' +
    columns.map((col) => `<option value="${col}">${col}</option>`).join('');
  fieldSelect.value = values.field || '';

  const operatorSelect = document.createElement('select');
  operatorSelect.className = 'dataset-filter-operator';
  operatorSelect.innerHTML = FILTER_OPERATORS.map((op) => `
    <option value="${op.value}">${op.label}</option>
  `).join('');
  operatorSelect.value = values.operator || 'equals';

  const valueInput = document.createElement('input');
  valueInput.type = 'text';
  valueInput.className = 'dataset-filter-value';
  valueInput.placeholder = 'Value';
  valueInput.value = values.value || '';

  const removeButton = document.createElement('button');
  removeButton.type = 'button';
  removeButton.className = 'action-button small';
  removeButton.textContent = 'Remove';
  removeButton.addEventListener('click', () => row.remove());

  row.appendChild(fieldSelect);
  row.appendChild(operatorSelect);
  row.appendChild(valueInput);
  row.appendChild(removeButton);
  return row;
}

function clearDatasetFilters() {
  datasetFiltersContainer.innerHTML = '';
}

function collectFilters() {
  const filters = [];
  const rows = datasetFiltersContainer.querySelectorAll('.dataset-filter-row');
  rows.forEach((row) => {
    const field = row.querySelector('.dataset-filter-field').value;
    const operator = row.querySelector('.dataset-filter-operator').value;
    const value = row.querySelector('.dataset-filter-value').value.trim();
    if (field && operator && value) {
      filters.push({ field, operator, value });
    }
  });
  return filters;
}

function createPreviewHtml(data) {
  if (!data || !data.length) {
    return '<p style="color: #94a3b8;">No preview rows available.</p>';
  }
  const headers = Object.keys(data[0]);
  const headerRow = headers.map((header) => `<th>${header}</th>`).join('');
  const bodyRows = data.map((row) => `
    <tr>${headers.map((header) => `<td>${row[header]}</td>`).join('')}</tr>
  `).join('');
  return `
    <div class="dataset-preview-card">
      <h3>Dataset Preview</h3>
      <table>
        <thead><tr>${headerRow}</tr></thead>
        <tbody>${bodyRows}</tbody>
      </table>
    </div>
  `;
}

function populateDatasetFields(fieldData) {
  xFieldSelect.innerHTML = '<option value="">Auto select</option>' +
    fieldData.columns.map((col) => `<option value="${col}">${col}</option>`).join('');
  yFieldSelect.innerHTML = '<option value="">Auto select</option>' +
    fieldData.columns.map((col) => `<option value="${col}">${col}</option>`).join('');

  clearDatasetFilters();
  datasetFiltersContainer.appendChild(createFilterRow(fieldData.columns));
  datasetPreviewContainer.innerHTML = createPreviewHtml(fieldData.preview_rows);
}

async function loadDatasetFields(dataset, showResult = true) {
  try {
    const data = await apiGet(`/api/dataset-fields/?dataset=${encodeURIComponent(dataset)}`);
    populateDatasetFields(data);
    if (showResult) {
      renderResult({ status: 'Loaded dataset fields', dataset: data.dataset, columns: data.columns.length, numeric_columns: data.numeric_columns.length });
    }
  } catch (error) {
    renderResult({ error: error.message });
  }
}

async function handleStress(event) {
  event.preventDefault();
  const city = document.getElementById('stress-city').value.trim();
  const btn = document.getElementById('stress-submit-btn');
  renderResult({ status: 'Loading stress score…' });
  setButtonLoading(btn, true);
  try {
    const data = await apiGet(`/api/stress/${encodeURIComponent(city)}/`);
    renderResult(data, data.chart_data);
    renderChart(data.chart_data);
  } catch (error) {
    renderResult({ error: error.message });
  } finally {
    setButtonLoading(btn, false);
  }
}

async function handleSimulation(event) {
  event.preventDefault();
  const city = document.getElementById('simulation-city').value.trim();
  const population_change = Number(document.getElementById('simulation-population-change').value);
  const housing_units_added = Number(document.getElementById('simulation-housing-added').value);
  const btn = document.getElementById('simulation-submit-btn');

  renderResult({ status: 'Running simulation…' });
  setButtonLoading(btn, true);
  try {
    const data = await apiPost('/api/simulate/', {
      city,
      population_change_percent: population_change,
      housing_units_added,
    });
    renderResult(data, data.chart_data);
    renderChart(data.chart_data);
  } catch (error) {
    renderResult({ error: error.message });
  } finally {
    setButtonLoading(btn, false);
  }
}

async function handleAnomalies() {
  const btn = document.getElementById('anomalies-button');
  renderResult({ status: 'Detecting anomalies…' });
  setButtonLoading(btn, true);
  try {
    const data = await apiGet('/api/anomalies/');
    renderResult(data);
    chartElement.innerHTML = '<p style="color:var(--muted);padding:20px;text-align:center;">Anomaly results do not include a chart.</p>';
  } catch (error) {
    renderResult({ error: error.message });
  } finally {
    setButtonLoading(btn, false);
  }
}

async function handleRanking(event) {
  if (event) event.preventDefault();
  const chartType = document.getElementById('ranking-chart-type').value;
  const btn = document.getElementById('ranking-submit-btn');

  renderResult({ status: 'Loading top stressed cities…' });
  setButtonLoading(btn, true);
  try {
    const data = await apiGet(`/api/top-stressed-cities/?chart_type=${encodeURIComponent(chartType)}`);
    renderResult(data, data.chart_data);
    renderChart(data.chart_data);
  } catch (error) {
    renderResult({ error: error.message });
  } finally {
    setButtonLoading(btn, false);
  }
}

async function handleCompare(event) {
  event.preventDefault();
  const city1 = document.getElementById('compare-city1').value.trim();
  const city2 = document.getElementById('compare-city2').value.trim();
  const chartType = document.getElementById('compare-chart-type').value;
  const btn = document.getElementById('compare-submit-btn');

  renderResult({ status: 'Comparing cities…' });
  setButtonLoading(btn, true);
  try {
    const data = await apiGet(`/api/compare/?city1=${encodeURIComponent(city1)}&city2=${encodeURIComponent(city2)}&chart_type=${encodeURIComponent(chartType)}`);
    renderResult(data, data.chart_data);
    renderChart(data.chart_data);
  } catch (error) {
    renderResult({ error: error.message });
  } finally {
    setButtonLoading(btn, false);
  }
}

async function handleChatbot(event) {
  event.preventDefault();
  const query = document.getElementById('chatbot-query').value.trim();
  const btn = document.getElementById('chatbot-submit-btn');
  renderResult({ status: 'Processing query…' });
  setButtonLoading(btn, true);
  try {
    const data = await apiPost('/api/chat/', { query });
    renderResult(data, data.data?.chart_data);
    if (data.data && data.data.chart_data) {
      renderChart(data.data.chart_data);
    } else {
      chartElement.innerHTML = '<p style="color:var(--muted);padding:20px;text-align:center;">Chatbot response does not include a chart preview.</p>';
    }
  } catch (error) {
    renderResult({ error: error.message });
  } finally {
    setButtonLoading(btn, false);
  }
}

async function handleDatasetSummary() {
  const dataset = datasetSelect.value;
  const btn = document.getElementById('dataset-summary-button');
  renderResult({ status: 'Loading dataset summary…' });
  setButtonLoading(btn, true);
  try {
    const data = await apiGet(`/api/dataset-summary/?dataset=${encodeURIComponent(dataset)}`);
    renderResult(data);
    chartElement.innerHTML = '<p style="color:var(--muted);padding:20px;text-align:center;">Dataset summary loaded. Use the visualizer to render charts.</p>';
    datasetPreviewContainer.innerHTML = createPreviewHtml(data.preview);
  } catch (error) {
    renderResult({ error: error.message });
  } finally {
    setButtonLoading(btn, false);
  }
}

async function handleDatasetVisualization(event) {
  if (event) event.preventDefault();
  const dataset = datasetSelect.value;
  const x_field = xFieldSelect.value || null;
  const y_field = yFieldSelect.value || null;
  const chart_type = document.getElementById('dataset-chart-type').value;
  const max_rows = Number(maxRowsInput.value) || 1000;
  const filters = collectFilters();
  const btn = document.getElementById('dataset-viz-btn');

  renderResult({ status: 'Generating dataset visualization…' });
  setButtonLoading(btn, true);
  try {
    const data = await apiPost('/api/visualize/', {
      dataset,
      x_field,
      y_field,
      chart_type,
      max_rows,
      filters,
    });
    renderResult(data, data.chart_data);
    renderChart(data.chart_data);
    if (data.preview_rows) {
      datasetPreviewContainer.innerHTML = createPreviewHtml(data.preview_rows);
    }
  } catch (error) {
    renderResult({ error: error.message });
  } finally {
    setButtonLoading(btn, false);
  }
}

function handleDatasetSelectChange() {
  loadDatasetFields(datasetSelect.value, false);
}

function addDatasetFilter() {
  const columns = Array.from(xFieldSelect.options).slice(1).map((option) => option.value);
  datasetFiltersContainer.appendChild(createFilterRow(columns));
}

function setupEventHandlers() {
  document.getElementById('stress-form').addEventListener('submit', handleStress);
  document.getElementById('simulation-form').addEventListener('submit', handleSimulation);
  document.getElementById('anomalies-button').addEventListener('click', handleAnomalies);
  document.getElementById('ranking-form').addEventListener('submit', handleRanking);
  document.getElementById('comparison-form').addEventListener('submit', handleCompare);
  document.getElementById('chatbot-form').addEventListener('submit', handleChatbot);
  document.getElementById('dataset-summary-button').addEventListener('click', handleDatasetSummary);
  // The "Visualize Dataset" button has form="dataset-chart-form" so this fires on click
  document.getElementById('dataset-viz-btn').addEventListener('click', handleDatasetVisualization);
  datasetSelect.addEventListener('change', handleDatasetSelectChange);
  document.getElementById('add-dataset-filter').addEventListener('click', addDatasetFilter);

  document.querySelectorAll('.example-button').forEach((button) => {
    button.addEventListener('click', () => {
      const sample = button.getAttribute('data-sample');
      document.getElementById('chatbot-query').value = sample;
    });
  });
}

window.addEventListener('DOMContentLoaded', () => {
  setupEventHandlers();
  loadDatasetFields(datasetSelect.value, false);
  chartElement.innerHTML = '<p style="color:var(--muted);padding:40px;text-align:center;font-size:.95rem;">✨ Run a query or dataset visualization to show a chart here.</p>';
});
