/**
 * app.js — Dashboard INEGI · Seminario México Actual UNAM
 * JavaScript Vanilla puro (ES2020+), sin dependencias externas.
 *
 * Responsabilidades:
 *  1. Cargar ../data/analisis_inegi.json vía fetch()
 *  2. Renderizar tarjetas de resumen y tabla comparativa
 *  3. Renderizar tablas de indicadores por categoría
 *  4. Gestionar navegación por pestañas (teclado + ratón + select móvil)
 *  5. Modal de Aviso de Privacidad (dialog nativo + trap focus)
 *  6. Toggle de alto contraste (persiste en localStorage)
 *  7. Sincronizar hash de URL con pestaña activa
 */

'use strict';

/* ── Configuración ───────────────────────────────────────── */
const CONFIG = {
  rutaDatos: '../data/analisis_inegi.json',
  filasPorDefecto: 10,
  coloresCat: {
    ENDIREH_violencia: '#B22222',
    ENSU_inseguridad:  '#C8600A',
    ENUT_uso_tiempo:   '#8A6D00',
    EDR_defunciones:   '#1A5A8A',
  },
  mapaCatTab: {
    ENDIREH_violencia: 'tab-violencia',
    ENSU_inseguridad:  'tab-inseguridad',
    ENUT_uso_tiempo:   'tab-tiempo',
    EDR_defunciones:   'tab-defunciones',
  },
  mapaTabCat: {
    'tab-violencia':   'ENDIREH_violencia',
    'tab-inseguridad': 'ENSU_inseguridad',
    'tab-tiempo':      'ENUT_uso_tiempo',
    'tab-defunciones': 'EDR_defunciones',
  },
};

/* ── Helpers ─────────────────────────────────────────────── */

/** Escapa HTML para prevenir XSS al insertar texto dinámico */
function esc(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

/** Genera HTML de celda de disponibilidad ✓/✗ */
function celdaDisp(disponible) {
  return disponible
    ? '<td class="disp-si" aria-label="Disponible">✓</td>'
    : '<td class="disp-no" aria-label="No disponible">✗</td>';
}

/** Genera filas de tabla de indicadores */
function generarFilas(indicadores) {
  return indicadores.map((ind, idx) => {
    const extra = idx >= CONFIG.filasPorDefecto ? ' fila-extra oculta' : '';
    return `<tr class="${extra}">
      <td><code>${esc(ind.id)}</code></td>
      <td>${esc(ind.descripcion)}</td>
      ${celdaDisp(ind.disponible_cdmx)}
      ${celdaDisp(ind.disponible_nal)}
    </tr>`;
  }).join('');
}

/** Genera bloque completo de tabla + botón "Ver todos" para una sección */
function generarTablasSeccion(catClave, catDatos) {
  const contenedor = document.getElementById(`tabla-seccion-${CONFIG.mapaCatTab[catClave].replace('tab-', '')}`);
  if (!contenedor) return;

  const total = catDatos.indicadores ? catDatos.indicadores.length : 0;
  const hayMas = total > CONFIG.filasPorDefecto;

  contenedor.innerHTML = `
    <div class="tabla-seccion-header">
      <h3>Indicadores encontrados: <strong>${total}</strong></h3>
      ${hayMas ? `<button type="button" class="btn-ver-todos" aria-expanded="false"
        data-cat="${esc(catClave)}">Ver todos (${total})</button>` : ''}
    </div>
    <div class="tabla-wrapper">
      <table class="tabla-datos">
        <caption>${esc(catDatos.nombre || catClave)} — Fuente: INEGI BISE API v2</caption>
        <thead>
          <tr>
            <th scope="col">ID</th>
            <th scope="col">Descripción</th>
            <th scope="col">CDMX (09)</th>
            <th scope="col">Nacional (00)</th>
          </tr>
        </thead>
        <tbody>
          ${total > 0 ? generarFilas(catDatos.indicadores) : '<tr><td colspan="4">Sin indicadores en esta categoría.</td></tr>'}
        </tbody>
      </table>
    </div>
  `;

  /* Evento "Ver todos" */
  const btnVerTodos = contenedor.querySelector('.btn-ver-todos');
  if (btnVerTodos) {
    btnVerTodos.addEventListener('click', () => {
      const expandido = btnVerTodos.getAttribute('aria-expanded') === 'true';
      const filasExtra = contenedor.querySelectorAll('.fila-extra');
      filasExtra.forEach(f => f.classList.toggle('oculta', expandido));
      btnVerTodos.setAttribute('aria-expanded', String(!expandido));
      btnVerTodos.textContent = expandido
        ? `Ver todos (${total})`
        : `Colapsar (mostrando ${CONFIG.filasPorDefecto})`;
    });
  }
}

/* ── Renderizar Resumen ───────────────────────────────────── */
function renderizarResumen(datos) {
  /* Descripción meta */
  const metaEl = document.getElementById('meta-descripcion');
  if (metaEl && datos.meta) {
    metaEl.textContent = datos.meta.descripcion || '';
  }

  /* Tarjetas */
  const grid = document.getElementById('tarjetas-resumen');
  if (!grid || !datos.categorias) return;

  grid.innerHTML = Object.entries(datos.categorias).map(([clave, cat]) => {
    const color = CONFIG.coloresCat[clave] || '#003B8E';
    return `
      <article class="tarjeta" style="--cat-color:${color}"
               aria-label="${esc(cat.nombre || clave)}">
        <p class="tarjeta-nombre">${esc(clave.replace('_', ' — '))}</p>
        <p class="tarjeta-titulo">${esc(cat.nombre || clave)}</p>
        <div class="tarjeta-stats">
          <div class="stat-item">
            <span class="stat-numero">${esc(String(cat.total ?? 0))}</span>
            <span class="stat-label">indicadores</span>
          </div>
          <div class="stat-item">
            <span class="stat-numero">${esc(String(cat.disponibles_cdmx ?? 0))}</span>
            <span class="stat-label">en CDMX</span>
          </div>
          <div class="stat-item">
            <span class="stat-numero">${esc(String(cat.disponibles_nal ?? 0))}</span>
            <span class="stat-label">nacional</span>
          </div>
        </div>
      </article>`;
  }).join('');

  /* Tabla comparativa */
  const tbody = document.getElementById('tbody-comparativa');
  if (!tbody) return;

  tbody.innerHTML = Object.entries(datos.categorias).map(([clave, cat]) => `
    <tr>
      <td>${esc(cat.nombre || clave)}</td>
      <td>${esc(String(cat.total ?? 0))}</td>
      <td class="${(cat.disponibles_cdmx ?? 0) > 0 ? 'disp-si' : 'disp-no'}">${esc(String(cat.disponibles_cdmx ?? 0))}</td>
      <td class="${(cat.disponibles_nal  ?? 0) > 0 ? 'disp-si' : 'disp-no'}">${esc(String(cat.disponibles_nal  ?? 0))}</td>
    </tr>`).join('');
}

/* ── Renderizar secciones temáticas ──────────────────────── */
function renderizarSecciones(datos) {
  if (!datos.categorias) return;
  Object.entries(datos.categorias).forEach(([clave, cat]) => {
    generarTablasSeccion(clave, cat);
  });
}

/* ── Carga de datos (fetch) ──────────────────────────────── */
async function cargarDatos() {
  const estadoCarga = document.getElementById('estado-carga');

  try {
    const resp = await fetch(CONFIG.rutaDatos);
    if (!resp.ok) throw new Error(`HTTP ${resp.status} — ${resp.statusText}`);
    const datos = await resp.json();

    estadoCarga.classList.add('oculto');
    renderizarResumen(datos);
    renderizarSecciones(datos);

  } catch (err) {
    console.error('[app.js] Error cargando datos:', err);
    estadoCarga.innerHTML = `
      <div class="error-datos" role="alert">
        <strong>No se pudo cargar <code>${CONFIG.rutaDatos}</code>.</strong><br>
        ${esc(err.message)}<br><br>
        <small>Para generar el archivo, ejecuta:<br>
        <code>python scripts/generar_analisis.py</code></small>
      </div>`;
  }
}

/* ── Sistema de pestañas ─────────────────────────────────── */
function inicializarTabs() {
  const tabBtns   = Array.from(document.querySelectorAll('[role="tab"]'));
  const tabPanels = Array.from(document.querySelectorAll('[role="tabpanel"]'));
  const selectMov = document.getElementById('select-tabs');

  /**
   * Activa una pestaña por su ID de panel (ej. "tab-resumen")
   * @param {string} panelId
   * @param {boolean} [enfocar=false]
   */
  function activarTab(panelId, enfocar = false) {
    tabBtns.forEach(btn => {
      const activa = btn.getAttribute('aria-controls') === panelId;
      btn.setAttribute('aria-selected', String(activa));
      btn.classList.toggle('tab-activa', activa);
      btn.setAttribute('tabindex', activa ? '0' : '-1');
    });

    tabPanels.forEach(panel => {
      const activo = panel.id === panelId;
      panel.classList.toggle('panel-activo', activo);
      if (activo) {
        panel.removeAttribute('hidden');
      } else {
        panel.setAttribute('hidden', '');
      }
    });

    /* Sincronizar select móvil */
    if (selectMov) selectMov.value = panelId;

    /* Actualizar hash sin saltar */
    history.replaceState(null, '', `#${panelId}`);

    /* Enfocar el panel si se pide (accesibilidad teclado) */
    if (enfocar) {
      const panelEl = document.getElementById(panelId);
      if (panelEl) {
        panelEl.setAttribute('tabindex', '-1');
        panelEl.focus({ preventScroll: false });
      }
    }
  }

  /* Eventos de clic en tabs */
  tabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      activarTab(btn.getAttribute('aria-controls'));
    });
  });

  /* Navegación por teclado (← → Home End) */
  document.getElementById('tabs-nav')?.addEventListener('keydown', (e) => {
    const actual = tabBtns.findIndex(b => b === document.activeElement);
    if (actual === -1) return;

    let siguiente = -1;
    if (e.key === 'ArrowRight') siguiente = (actual + 1) % tabBtns.length;
    if (e.key === 'ArrowLeft')  siguiente = (actual - 1 + tabBtns.length) % tabBtns.length;
    if (e.key === 'Home')       siguiente = 0;
    if (e.key === 'End')        siguiente = tabBtns.length - 1;

    if (siguiente !== -1) {
      e.preventDefault();
      tabBtns[siguiente].focus();
      activarTab(tabBtns[siguiente].getAttribute('aria-controls'), false);
    }
  });

  /* Selector móvil */
  selectMov?.addEventListener('change', (e) => {
    activarTab(e.target.value, false);
  });

  /* Hash inicial de URL */
  const hashInicial = window.location.hash.replace('#', '');
  const panelInicial = tabPanels.find(p => p.id === hashInicial)?.id || 'tab-resumen';
  activarTab(panelInicial, false);
}

/* ── Modal de privacidad ─────────────────────────────────── */
function inicializarModal() {
  const modal    = document.getElementById('modal-privacidad');
  const btnAbrir = document.getElementById('btn-privacidad');
  const btnCerrar = document.getElementById('btn-cerrar-modal');

  if (!modal || !btnAbrir) return;

  /** Elementos enfocables dentro del modal */
  function focusables() {
    return Array.from(modal.querySelectorAll(
      'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
    )).filter(el => !el.disabled);
  }

  /** Trampa de foco (accesibilidad) */
  function trampaFoco(e) {
    if (e.key !== 'Tab') return;
    const lista = focusables();
    if (!lista.length) return;
    const primero = lista[0];
    const ultimo  = lista[lista.length - 1];

    if (e.shiftKey) {
      if (document.activeElement === primero) {
        e.preventDefault();
        ultimo.focus();
      }
    } else {
      if (document.activeElement === ultimo) {
        e.preventDefault();
        primero.focus();
      }
    }
  }

  function abrirModal() {
    modal.showModal();
    modal.addEventListener('keydown', trampaFoco);
  }

  function cerrarModal() {
    modal.close();
    modal.removeEventListener('keydown', trampaFoco);
    btnAbrir.focus();
  }

  btnAbrir.addEventListener('click', abrirModal);
  btnCerrar?.addEventListener('click', cerrarModal);

  /* Cerrar al hacer clic fuera del contenido */
  modal.addEventListener('click', (e) => {
    if (e.target === modal) cerrarModal();
  });

  /* El elemento <dialog> ya gestiona Escape nativo; re-enfocar igual */
  modal.addEventListener('close', () => {
    btnAbrir.focus();
  });
}

/* ── Alto contraste ──────────────────────────────────────── */
function inicializarAltoContraste() {
  const btn = document.getElementById('btn-alto-contraste');
  if (!btn) return;

  const KEY = 'altoContraste';
  const activo = localStorage.getItem(KEY) === '1';

  function aplicar(estado) {
    document.body.classList.toggle('alto-contraste', estado);
    btn.setAttribute('aria-pressed', String(estado));
    btn.textContent = estado ? '⬜ Contraste normal' : '⬛ Alto contraste';
    localStorage.setItem(KEY, estado ? '1' : '0');
  }

  aplicar(activo); /* restaurar preferencia guardada */

  btn.addEventListener('click', () => {
    aplicar(btn.getAttribute('aria-pressed') !== 'true');
  });
}

/* ── Inicialización ──────────────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  inicializarAltoContraste();
  inicializarTabs();
  inicializarModal();
  cargarDatos();
});
