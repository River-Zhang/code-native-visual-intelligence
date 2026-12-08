(() => {
  const byId = id => document.getElementById(id);
  const cases = window.cviExplorer.examples;
  const files = window.cviExplorer.programs;
  const root = 'media/cvi-explorer/';
  const selector = byId('x-case');
  const variantList = byId('x-variants');
  const button = byId('gallery-program');
  const byGallery = new Map(cases.filter(c => Number.isInteger(c.galleryIndex)).map(c => [c.galleryIndex, c]));
  for (const c of cases) selector.add(new Option(c.title, c.id));

  function viewImage(path, label) {
    const fig = document.createElement('figure');
    const link = document.createElement('a');
    link.href = root + path; link.target = '_blank'; link.rel = 'noopener';
    const img = new Image();
    img.alt = label; img.src = link.href;
    link.append(img); fig.append(link);
    const caption = document.createElement('figcaption'); caption.textContent = label;
    fig.append(caption); return fig;
  }
  function select(c, index=0) {
    if (!c) return;
    selector.value = c.id;
    const v = c.variants[index];
    byId('x-prompt').textContent = c.prompt;
    variantList.replaceChildren();
    for (const [i, variant] of c.variants.entries()) {
      const tab = document.createElement('button');
      tab.type = 'button'; tab.textContent = variant.label;
      tab.setAttribute('aria-pressed', String(i === index));
      tab.addEventListener('click', () => select(c, i)); variantList.append(tab);
    }
    const imgs = byId('x-images'); imgs.replaceChildren();
    if (c.input) imgs.append(viewImage(c.input, c.nextInput ? 'Frame t' : 'Source'));
    if (c.nextInput) imgs.append(viewImage(c.nextInput,'Frame t + 1'));
    imgs.append(viewImage(v.image, v.label));
    const model = v.model || v.label;
    byId('x-model').textContent = model;
    const code = byId('x-code');
    code.textContent = files[v.code];
    code.parentElement.scrollTop = 0;
    if (c.kind === 'depth-intervention') {
      const lines = files[v.code].split('\n');
      const other = files[c.variants[index === 0 ? 1 : 0].code].split('\n');
      const changed = lines.findIndex((line, i) => line !== other[i]);
      if (changed >= 0) {
        const mark = document.createElement('mark');
        mark.textContent = lines[changed];
        code.replaceChildren(lines.slice(0, changed).join('\n') + '\n', mark,
                             '\n' + lines.slice(changed + 1).join('\n'));
        const pre = code.parentElement;
        pre.scrollTop = pre.scrollTop + mark.getBoundingClientRect().top - pre.getBoundingClientRect().top - pre.clientHeight / 2;
      }
    }
    byId('x-open').href = root + v.code;
    const measures = Object.entries(v.metrics || {}).map(([name, value]) => name + ' ' + value);
    if (Number.isInteger(v.strokes)) measures.push(v.strokes.toLocaleString('en-US') + ' strokes');
    byId('x-caption').textContent = [c.caseId, ...measures].filter(Boolean).join(' · ');
    byId('x-note').textContent = [c.note, v.note].filter(x => typeof x === 'string' && x).join(' ');
  }
  selector.addEventListener('change', () => select(cases.find(c => c.id === selector.value)));
  function linkGallery() {
    const chosen = document.querySelector('#choices [aria-pressed="true"]');
    const match = chosen && byGallery.get(Number(chosen.dataset.key));
    button.hidden = !match;
    if (match) button.onclick = () => {select(match); location.hash = 'explorer';};
  }
  new MutationObserver(linkGallery).observe(byId('choices'),{attributes:true,childList:true,subtree:true,attributeFilter:['aria-pressed']});
  linkGallery();
  byId('office-referring').addEventListener('click', () => select(cases.find(c => c.caseId === 'referring_10160')));
  byId('x-depth-shortcut').addEventListener('click', () => select(cases.find(c => c.kind === 'depth-intervention')));
  select(cases.find(c => c.kind === 'editing-comparison') || cases[0]);
})();
