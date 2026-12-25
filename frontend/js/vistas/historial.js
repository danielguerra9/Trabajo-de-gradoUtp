// Historial de evaluaciones (RF-11, RF-12) y trazabilidad de una evaluación (RF-15)
import { api } from '../api.js';
import { badgeEstado, badgeNivel, esc, fechaHora, icono, pct } from '../ui.js';

export async function render(cont, ctx) {
  if (ctx.param) return detalle(cont, Number(ctx.param));
  return lista(cont, ctx);
}

async function lista(cont, { esAdmin }) {
  const sucursales = esAdmin ? await api('/api/sucursales') : [];
  cont.innerHTML = `
    <div class="cabecera-pagina"><div>
      <h1>${esAdmin ? 'Historial de evaluaciones' : 'Mis evaluaciones'}</h1>
      <p>Filtra por fecha${esAdmin ? ', sucursal' : ''} o estado.</p></div></div>
    <form class="panel filtros" id="filtros">
      <div><label for="h-desde">Desde</label><input type="date" id="h-desde" name="fecha_desde"></div>
      <div><label for="h-hasta">Hasta</label><input type="date" id="h-hasta" name="fecha_hasta"></div>
      ${esAdmin ? `<div><label for="h-suc">Sucursal</label><select id="h-suc" name="sucursal_id"><option value="">Todas</option>
        ${sucursales.map((s) => `<option value="${s.id}">${esc(s.nombre)}</option>`).join('')}</select></div>` : ''}
      <div><label for="h-estado">Estado</label><select id="h-estado" name="estado">
        <option value="finalizada" selected>Finalizadas</option><option value="en_progreso">En progreso</option><option value="">Todas</option></select></div>
    </form>
    <div class="panel"><div class="tabla-wrap" id="tabla"></div></div>`;

  const form = cont.querySelector('#filtros');
  const tabla = cont.querySelector('#tabla');
  const cargar = async () => {
    const datos = await api('/api/evaluaciones', { params: Object.fromEntries(new FormData(form).entries()) });
    tabla.innerHTML = datos.length ? `<table>
      <thead><tr><th>Fecha</th><th>Plantilla</th><th>Sucursal</th><th>Evaluador</th><th>Resultado</th><th>Estado</th><th></th></tr></thead>
      <tbody>${datos.map((e) => `
        <tr>
          <td>${esc(fechaHora(e.fecha_inicio))}</td><td>${esc(e.plantilla)}</td>
          <td>${esc(e.sucursal)}</td><td>${esc(e.usuario)}</td>
          <td>${e.resultado != null ? `<b>${pct(e.resultado)}</b> ${badgeNivel(e.nivel)}` : '—'}</td>
          <td>${badgeEstado(e.estado)}</td>
          <td class="acc"><a class="btn sec peq" href="#/historial/${e.id}">${icono('ojo')} Ver</a></td>
        </tr>`).join('')}</tbody></table>`
      : '<div class="vacio">No se encontraron evaluaciones con esos filtros.</div>';
  };
  form.addEventListener('change', cargar);
  await cargar();
}

// ---------- Detalle / trazabilidad ----------
async function detalle(cont, id) {
  const e = await api(`/api/evaluaciones/${id}`);
  const marca = (r) => r === 'si' ? '<span class="badge b-ok">Sí</span>'
    : r === 'no' ? '<span class="badge b-error">No</span>' : '<span class="badge b-aviso">Sin responder</span>';

  cont.innerHTML = `
    <div class="cabecera-pagina">
      <div><a href="#/historial" class="btn sec peq">${icono('volver')} Volver</a></div>
      <div>${badgeEstado(e.estado)}</div>
    </div>
    <div class="panel">
      <h3>Evaluación #${e.id} · ${esc(e.plantilla)}</h3>
      <div class="meta">
        <div><small>Sucursal</small><b>${esc(e.sucursal)}</b></div>
        <div><small>Evaluador</small><b>${esc(e.usuario)}</b></div>
        <div><small>Versión de plantilla</small><b>v${e.plantilla_version}</b></div>
        <div><small>Inicio</small><b>${esc(fechaHora(e.fecha_inicio))}</b></div>
        <div><small>Fin</small><b>${esc(fechaHora(e.fecha_fin))}</b></div>
        <div><small>Resultado</small><b>${e.resultado != null ? pct(e.resultado) + ' ' : '—'}</b> ${e.nivel ? badgeNivel(e.nivel) : ''}</div>
      </div>
    </div>
    <div class="panel"><h3>Respuestas registradas</h3><div class="tabla-wrap"><table>
      <thead><tr><th>Área</th><th>Pregunta</th><th>Respuesta</th><th>Observación</th></tr></thead>
      <tbody>${e.respuestas.map((r) => `
        <tr><td>${esc(r.area_nombre)}</td><td>${esc(r.descripcion)}</td>
          <td>${marca(r.respuesta)}</td><td>${esc(r.observacion || '—')}</td></tr>`).join('')}</tbody></table></div></div>`;
}
