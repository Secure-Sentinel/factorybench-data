const machines = [{"id":"M01","area":"Press","oee":82.14},{"id":"M02","area":"Cutting","oee":82.96},{"id":"M03","area":"Assembly","oee":83.47},{"id":"M04","area":"Press","oee":83.33},{"id":"M05","area":"Cutting","oee":82.92},{"id":"M06","area":"Assembly","oee":81.19},{"id":"M07","area":"Press","oee":81.5},{"id":"M08","area":"Cutting","oee":82.57},{"id":"M09","area":"Assembly","oee":81.24},{"id":"M10","area":"Press","oee":82.71},{"id":"M11","area":"Cutting","oee":81.73},{"id":"M12","area":"Assembly","oee":82.72}];

const chart = document.getElementById('chart');
const controls = [...document.querySelectorAll('[data-area]')];
function render(area) {
  const rows = machines.filter(m => area === 'All' || m.area === area);
  const selection = rows.sort((a,b) => a.oee-b.oee || a.id.localeCompare(b.id));
  chart.replaceChildren();
  for (const machine of (area === 'All' ? selection.slice(0, 5) : selection)) {
    const row = document.createElement('div');
    row.className = 'row';
    const name = document.createElement('span');
    name.textContent = machine.id;
    name.title = machine.area;
    const track = document.createElement('span');
    track.className = 'track';
    track.setAttribute('aria-hidden', 'true');
    const fill = document.createElement('span');
    fill.className = 'fill';
    fill.style.width = machine.oee + '%';
    const score = document.createElement('strong');
    score.textContent = machine.oee.toFixed(1) + '%';
    track.append(fill);
    row.append(name, track, score);
    chart.append(row);
  }
  chart.setAttribute('aria-label', area === 'All'
    ? 'Five lowest machine OEE values' : area + ' machine OEE values');
}
for (const control of controls) {
  control.addEventListener('click', () => {
    for (const button of controls) button.setAttribute('aria-pressed', String(button === control));
    render(control.dataset.area);
  });
}
render('All');
