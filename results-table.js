(() => {
  const { metrics, groups } = window.visualResults;
  const table = document.querySelector('#score-table');
  const picker = document.querySelector('#metric-family');
  const allModels = groups.flatMap(group => group.models);
  const best = new Map();

  for (const metric of Object.values(metrics).flat()) {
    const values = allModels.map(model => model[metric.key]).filter(Number.isFinite);
    best.set(metric.key, (metric.direction === '↑' ? Math.max : Math.min)(...values));
  }
  for (const family of Object.keys(metrics)) {
    picker.add(new Option(family, family));
  }
  if (window.matchMedia('(max-width: 700px)').matches) picker.value = 'Overall';

  function heading(row, text, scope) {
    const cell = document.createElement('th');
    cell.scope = scope;
    cell.textContent = text;
    row.append(cell);
    return cell;
  }

  function render() {
    const families = Object.entries(metrics).filter(([family]) =>
      picker.value === 'all' || picker.value === family);
    const columns = families.flatMap(([, items]) => items);
    table.replaceChildren();
    // Define the column groups used by the two levels of headers.
    for (const span of [1, ...families.map(([, items]) => items.length)]) {
      const colgroup = document.createElement('colgroup');
      colgroup.span = span;
      table.append(colgroup);
    }
    const head = table.createTHead();
    const labels = head.insertRow();
    const model = heading(labels, 'Model', 'col');
    model.rowSpan = 2;
    model.className = 'model-col';
    const units = head.insertRow();
    for (const [family, items] of families) {
      heading(labels, family, 'colgroup').colSpan = items.length;
      for (const metric of items) {
        const th = heading(units, metric.label + ' ' + metric.direction, 'col');
        th.title = metric.name;
        th.setAttribute('aria-label', metric.name + (metric.direction === '↑' ? ', higher is better' : ', lower is better'));
      }
    }

    for (const group of groups) {
      const visibleModels = group.models.filter(model => columns.some(metric => Number.isFinite(model[metric.key])));
      if (!visibleModels.length) continue;
      const body = table.createTBody();
      const label = heading(body.insertRow(), group.label, 'rowgroup');
      label.colSpan = columns.length + 1;
      label.className = 'model-family';
      for (const model of visibleModels) {
        const row = body.insertRow();
        heading(row, model.model, 'row').className = 'model-col';
        for (const metric of columns) {
          const value = model[metric.key];
          const cell = row.insertCell();
          if (!Number.isFinite(value)) {
            cell.textContent = '—';
            cell.className = 'unmeasured';
          } else {
            cell.textContent = value.toFixed(metric.precision);
            if (value === best.get(metric.key)) cell.className = 'best-score';
          }
        }
      }
    }
    table.parentElement.scrollLeft = 0;
  }

  const frontier = groups[0].models.filter(model => Number.isFinite(model.vps));
  if (frontier.length) {
    const leader = frontier.reduce((a, b) => a.vps >= b.vps ? a : b);
    document.querySelector('#top-score').textContent = leader.vps.toFixed(2);
    document.querySelector('#top-model').textContent = leader.model;
    document.querySelector('#llm-count').textContent = frontier.length;
  }
  for (const span of document.querySelectorAll('[data-model][data-metric]')) {
    const value = allModels.find(row => row.model === span.dataset.model)?.[span.dataset.metric];
    span.textContent = Number.isFinite(value) ? value.toFixed(Number(span.dataset.places)) : '—';
  }
  picker.addEventListener('change', render);
  render();
})();
