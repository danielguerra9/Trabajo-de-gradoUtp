// Dashboard de indicadores (RF-13, RF-14)
import { api } from '../api.js';
import { badgeNivel, esc, pct } from '../ui.js';

let graficos = [];
const AZUL = '#1d5fd6';
const AZUL_CLARO = '#8fb4f5';
const COLOR_NIVEL = { Excelente: '#148a4c', Bueno: '#1d5fd6', Regular: '#e0a028', Deficiente: '#c62f3b' };

function dibujar(id, config) {
  const g = new Chart(document.getElementById(id), config);
  graficos.push(g);
}

export async function render(cont) {
  graficos.forEach((g) => g.destroy());
  graficos = [];
  const sucursales = await api('/api/sucursales');

  cont.innerHTML = `
    <div class="cabecera-pagina"><div><h1>Indicadores de excelencia operativa</h1>
      <p>Cumplimiento calculado a partir de las evaluaciones finalizadas.</p></div></div>
    <form class="panel filtros" id="filtros">
      <div><label for="f-desde">Desde</label><input type="date" id="f-desde" name="fecha_desde"></div>
      <div><label for="f-hasta">Hasta</label><input type="date" id="f-hasta" name="fecha_hasta"></div>
      <div><label for="f-suc">Sucursal</label><select id="f-suc" name="sucursal_id"><option value="">Todas</option>
        ${sucursales.map((s) => `<option value="${s.id}">${esc(s.nombre)}</option>`).join('')}</select></div>
    </form>
    <div id="resultado"></div>`;

  const form = cont.querySelector('#filtros');
  form.addEventListener('change', () => cargar(cont, form));
  await cargar(cont, form);
}

async function cargar(cont, form) {
  const params = Object.fromEntries(new FormData(form).entries());
  const [res, area, suc, tend] = await Promise.all([
    api('/api/indicadores/resumen', { params }),
    api('/api/indicadores/por-area', { params }),
    api('/api/indicadores/por-sucursal', { params }),
    api('/api/indicadores/tendencia', { params }),
  ]);
  graficos.forEach((g) => g.destroy());
  graficos = [];
  const caja = cont.querySelector('#resultado');

  if (!res.total_evaluaciones) {
    caja.innerHTML = '<div class="panel vacio">No hay evaluaciones finalizadas para los filtros seleccionados.</div>';
    return;
  }
  caja.innerHTML = `
    <div class="kpis">
      <div class="kpi"><small>Evaluaciones finalizadas</small><div class="valor">${res.total_evaluaciones}</div></div>
      <div class="kpi"><small>Cumplimiento promedio</small><div class="valor">${pct(res.cumplimiento_promedio)}</div>
        <div class="detalle">${badgeNivel(nivelDe(res.cumplimiento_promedio))}</div></div>
      <div class="kpi"><small>Mejor área</small><div class="valor" style="font-size:22px">${esc(res.mejor_area.nombre)}</div>
        <div class="detalle">${pct(res.mejor_area.cumplimiento)} de cumplimiento</div></div>
      <div class="kpi"><small>Área a mejorar</small><div class="valor" style="font-size:22px">${esc(res.area_a_mejorar.nombre)}</div>
        <div class="detalle">${pct(res.area_a_mejorar.cumplimiento)} de cumplimiento</div></div>
    </div>
    <div class="graficos">
      <div class="panel"><h3>Cumplimiento por área</h3><div class="grafico-caja"><canvas id="g-area"></canvas></div></div>
      <div class="panel"><h3>Cumplimiento por sucursal</h3><div class="grafico-caja"><canvas id="g-suc"></canvas></div></div>
      <div class="panel"><h3>Evolución del cumplimiento</h3><div class="grafico-caja"><canvas id="g-tend"></canvas></div></div>
      <div class="panel"><h3>Niveles de excelencia</h3><div class="grafico-caja"><canvas id="g-niv"></canvas></div></div>
    </div>`;

  const escalaPct = { y: { min: 0, max: 100, ticks: { callback: (v) => v + '%' }, grid: { color: '#e8eef8' } }, x: { grid: { display: false } } };
  const sinLeyenda = { legend: { display: false } };
  const opciones = { responsive: true, maintainAspectRatio: false };

  dibujar('g-area', { type: 'bar', data: { labels: area.map((a) => a.nombre),
    datasets: [{ data: area.map((a) => a.cumplimiento), backgroundColor: AZUL, borderRadius: 8 }] },
    options: { ...opciones, plugins: sinLeyenda, scales: escalaPct } });
  dibujar('g-suc', { type: 'bar', data: { labels: suc.map((a) => a.nombre),
    datasets: [{ data: suc.map((a) => a.cumplimiento), backgroundColor: AZUL_CLARO, borderRadius: 8 }] },
    options: { ...opciones, plugins: sinLeyenda, scales: escalaPct } });
  dibujar('g-tend', { type: 'line', data: { labels: tend.map((t) => t.fecha),
    datasets: [{ data: tend.map((t) => t.cumplimiento), borderColor: AZUL, backgroundColor: 'rgba(29,95,214,.12)', fill: true, tension: .3, pointRadius: 5 }] },
    options: { ...opciones, plugins: sinLeyenda, scales: escalaPct } });
  const niveles = Object.keys(res.niveles);
  dibujar('g-niv', { type: 'doughnut', data: { labels: niveles,
    datasets: [{ data: niveles.map((n) => res.niveles[n]), backgroundColor: niveles.map((n) => COLOR_NIVEL[n]), borderWidth: 2 }] },
    options: { ...opciones, plugins: { legend: { position: 'bottom' } }, cutout: '62%' } });
}

function nivelDe(r) { return r >= 90 ? 'Excelente' : r >= 75 ? 'Bueno' : r >= 60 ? 'Regular' : 'Deficiente'; }
