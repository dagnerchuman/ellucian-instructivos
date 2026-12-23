(function () {
  const root = document.documentElement;
  const theme = document.getElementById('theme-toggle');
  const search = document.getElementById('search-input');
  const chips = [...document.querySelectorAll('.filter-chip')];
  const centerSelect = document.getElementById('center-select');
  const cards = [...document.querySelectorAll('.center-section .card')];
  const sections = document.querySelectorAll('.center-section');
  const views = document.querySelectorAll('[data-view]');
  const results = document.getElementById('result-count');
  const dialog = document.getElementById('posters');
  let current = 'all';

  function guardar(nombre, valor) {
    try { localStorage.setItem(nombre, valor); } catch (_) {}
  }

  function rotularTema() {
    theme.title = root.dataset.theme === 'dark' ? 'Usar tema claro' : 'Usar tema oscuro';
    theme.setAttribute('aria-label', theme.title);
  }
  rotularTema();
  theme.addEventListener('click', () => {
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    guardar('archify-theme', root.dataset.theme);
    rotularTema();
  });

  function cambiarVista(vista) {
    document.body.classList.toggle('compact', vista === 'list');
    views.forEach(b => b.setAttribute('aria-pressed', b.dataset.view === vista));
  }
  views.forEach(b => b.addEventListener('click', () => {
    cambiarVista(b.dataset.view);
    guardar('ccee-vista', b.dataset.view);
  }));
  try { cambiarVista(localStorage.getItem('ccee-vista') === 'list' ? 'list' : 'grid'); } catch (_) {}

  const normalizar = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  const indice = cards.map(c => normalizar(c.dataset.title + ' ' + c.dataset.cap));
  chips.forEach(chip => {
    centerSelect.add(new Option(chip.textContent, chip.dataset.filter));
    const n = document.createElement('span');
    chip.append(n);
    chip.addEventListener('click', () => {
      seleccionar(chip.dataset.filter);
      // Mantener intacta la ruta index.html, incluso bajo un prefijo de Live Server (C240).
      const hash = current === 'all' ? '' : '#sec-' + current;
      if (location.hash !== hash) history.replaceState(null, '', location.pathname + location.search + hash);
      window.scrollTo(0, 0);
    });
  });

  centerSelect.addEventListener('change', () => chips[centerSelect.selectedIndex].click());

  function filtrar() {
    // Evitar que un correo autocompletado oculte todos los diagramas.
    if (search.value.includes('@')) search.value = '';
    const q = normalizar(search.value.trim());
    const palabras = q.split(/\s+/);
    const counts = { all: 0 };
    let total = 0;
    cards.forEach((card, i) => {
      const {center, num} = card.dataset;
      const match = palabras.every(t => indice[i].includes(t)) || num === q || num.padStart(2, '0') === q;
      if (match) {
        counts.all++;
        counts[center] = (counts[center] || 0) + 1;
      }
      card.hidden = !match || (current !== 'all' && center !== current);
      if (!card.hidden) total++;
    });
    chips.forEach((chip, i) => {
      const n = counts[chip.dataset.filter] || 0;
      chip.querySelector('span').textContent = n;
      centerSelect.options[i].textContent = chip.firstChild.textContent + ' (' + n + ')';
    });
    sections.forEach(sec => {
      sec.hidden = !sec.querySelector('.card:not([hidden])');
      sec.querySelectorAll('.phase-group').forEach(group => {
        const n = group.querySelectorAll('.card:not([hidden])').length;
        group.hidden = !n;
        group.querySelector('.phase-count').textContent = n + (n === 1 ? ' diagrama' : ' diagramas');
      });
    });
    document.getElementById('no-results').hidden = total !== 0;
    results.textContent = total === 1 ? '1 diagrama' : total + ' diagramas';
  }

  function seleccionar(filtro) {
    current = chips.some(c => c.dataset.filter === filtro) ? filtro : 'all';
    centerSelect.value = current;
    chips.forEach(c => {
      c.classList.toggle('active', c.dataset.filter === current);
      c.setAttribute('aria-pressed', c.dataset.filter === current);
    });
    filtrar();
  }
  function desdeHash() {
    if (location.hash !== '#contenido') seleccionar(location.hash.replace(/^#(sec-)?/, ''));
  }
  window.addEventListener('hashchange', desdeHash);
  search.addEventListener('input', filtrar);
  search.addEventListener('change', filtrar);
  window.addEventListener('pageshow', filtrar);
  document.getElementById('clear-filters').addEventListener('click', () => {
    search.value = '';
    chips[0].click();
    search.focus();
  });
  desdeHash();

  document.getElementById('posters-open').addEventListener('click', () => {
    dialog.showModal();
  });
  dialog.addEventListener('click', e => {
    const r = dialog.getBoundingClientRect();
    if (e.target === dialog && (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)) dialog.close();
  });
  document.getElementById('assistant-open').addEventListener('click', () => {
    document.getElementById('ai-fab-btn').click();
  });
})();
