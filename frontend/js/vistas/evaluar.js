// Realizar una evaluación (RF-07, RF-08, RF-09) - perfil encargado
import { api } from '../api.js';
import { badgeNivel, confirmar, esc, fechaHora, icono, pct, toast } from '../ui.js';

export async function render(cont, ctx) {
  if (ctx.param) return formulario(cont, Number(ctx.param), ctx);
  return elegirPlantilla(cont);
}

// ---------- Paso 1: elegir plantilla (o continuar una en progreso) ----------
async function elegirPlantilla(cont) {
  const [plantillas, mias] = await Promise.all([
    api('/api/plantillas'),
    api('/api/evaluaciones', { params: { estado: 'en_progreso' } }),
  ]);
  cont.innerHTML = `
    <div class="cabecera-pagina"><div><h1>Nueva evaluación</h1><p>Selecciona la plantilla que vas a realizar.</p></div></div>
    ${mias.length ? `<div class="panel"><h3>Evaluaciones en progreso</h3>
      ${mias.map((e) => `<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;padding:8px 0;flex-wrap:wrap">
        <span><b>${esc(e.plantilla)}</b> · iniciada ${esc(fechaHora(e.fecha_inicio))}</span>
        <a class="btn sec peq" href="#/evaluar/${e.id}">Continuar</a></div>`).join('')}</div>` : ''}
    <div class="plantillas-grid">
      ${plantillas.length ? plantillas.map((p) => `
        <div class="plantilla-card">
          <h3>${esc(p.nombre)}</h3>
          <p>${esc(p.descripcion || '')}</p>
          <small style="color:var(--texto-suave)">${p.num_areas} áreas · ${p.num_preguntas} preguntas</small>
          <button class="btn" data-iniciar="${p.id}">${icono('evaluar')} Iniciar evaluación</button>
        </div>`).join('') : '<div class="panel vacio" style="grid-column:1/-1">No tienes plantillas asignadas.</div>'}
    </div>`;

  cont.querySelectorAll('[data-iniciar]').forEach((b) => b.onclick = async () => {
    b.disabled = true;
    try {
      const e = await api('/api/evaluaciones', { metodo: 'POST', cuerpo: { plantilla_id: Number(b.dataset.iniciar) } });
      location.hash = `#/evaluar/${e.id}`;
    } catch (err) { toast(err.message, 'error'); b.disabled = false; }
  });
}

// ---------- Paso 2: responder las preguntas ----------
const OPCIONES = [
  ['si', 'Sí', 'check'],
  ['no', 'No', 'x'],
];

async function formulario(cont, id, ctx) {
  const ev = await api(`/api/evaluaciones/${id}`);
  if (ev.estado === 'finalizada') { location.hash = `#/historial/${id}`; return; }

  cont.innerHTML = `
    <div class="cabecera-pagina">
      <div><h1>${esc(ev.plantilla)}</h1><p>${esc(ev.sucursal)}</p></div>
      <div style="min-width:220px;flex:1;max-width:320px">
        <small id="texto-progreso" style="color:var(--texto-suave)"></small>
        <div class="progreso"><div id="barra"></div></div>
      </div>
    </div>
    <div id="preguntas">${ev.respuestas.map((r, i) => `
      ${i === 0 || ev.respuestas[i - 1].area_nombre !== r.area_nombre ? `<h2 class="area-titulo">${esc(r.area_nombre)}</h2>` : ''}
      <article class="pregunta" data-id="${r.pregunta_id}">
        <h3>${esc(r.descripcion)}</h3>
        <div class="opciones">${OPCIONES.map(([valor, texto, ic]) => `
          <button type="button" class="opcion ${r.respuesta === valor ? 'sel-' + valor : ''}" data-valor="${valor}">${icono(ic)} ${texto}</button>`).join('')}
        </div>
        <input type="text" maxlength="300" placeholder="Observación (opcional)" value="${esc(r.observacion || '')}" aria-label="Observación">
      </article>`).join('')}</div>
    <div class="barra-fija">
      <a class="btn sec" href="#/evaluar">Guardar y salir</a>
      <button class="btn" id="finalizar">Finalizar evaluación</button>
    </div>`;

  const estado = Object.fromEntries(ev.respuestas.map((r) => [r.pregunta_id, r.respuesta]));
  const actualizarProgreso = () => {
    const hechas = Object.values(estado).filter(Boolean).length;
    const total = ev.respuestas.length;
    cont.querySelector('#texto-progreso').textContent = `${hechas} de ${total} respondidas`;
    cont.querySelector('#barra').style.width = `${(hechas / total) * 100}%`;
    cont.querySelector('#finalizar').disabled = hechas < total;
  };
  actualizarProgreso();

  const guardar = async (tarjeta, valor) => {
    const idp = Number(tarjeta.dataset.id);
    const observacion = tarjeta.querySelector('input').value;
    try {
      await api(`/api/evaluaciones/${id}/respuestas/${idp}`, { metodo: 'PUT', cuerpo: { respuesta: valor, observacion } });
      estado[idp] = valor;
      tarjeta.querySelectorAll('.opcion').forEach((o) => {
        o.className = 'opcion' + (o.dataset.valor === valor ? ' sel-' + valor : '');
      });
      actualizarProgreso();
    } catch (err) { toast(err.message, 'error'); }
  };

  cont.querySelectorAll('.pregunta').forEach((t) => {
    t.querySelectorAll('.opcion').forEach((o) => o.onclick = () => guardar(t, o.dataset.valor));
    t.querySelector('input').addEventListener('change', () => {
      const actual = estado[Number(t.dataset.id)];
      if (actual) guardar(t, actual);   // reenvía la respuesta con la nueva observación
    });
  });

  cont.querySelector('#finalizar').onclick = async () => {
    if (!(await confirmar('¿Finalizar la evaluación? Después no podrá modificarse.', 'Finalizar'))) return;
    try {
      const fin = await api(`/api/evaluaciones/${id}/finalizar`, { metodo: 'POST' });
      resultado(cont, fin);
    } catch (err) { toast(err.message, 'error'); }
  };
}

// ---------- Paso 3: resultado ----------
function resultado(cont, ev) {
  const si = ev.respuestas.filter((r) => r.respuesta === 'si').length;
  const no = ev.respuestas.filter((r) => r.respuesta === 'no').length;
  cont.innerHTML = `
    <div class="panel resultado">
      <h1 style="font-size:22px;margin-bottom:20px">Evaluación finalizada</h1>
      <div class="aro" style="--p:${ev.resultado}"><span>${pct(ev.resultado)}</span></div>
      <div>${badgeNivel(ev.nivel)}</div>
      <p style="color:var(--texto-suave)">${esc(ev.plantilla)} · ${esc(ev.sucursal)}<br>${esc(fechaHora(ev.fecha_fin))}</p>
      <p>${si} Sí · ${no} No</p>
      <div class="botones">
        <a class="btn" href="#/evaluar">Nueva evaluación</a>
        <a class="btn sec" href="#/historial/${ev.id}">Ver detalle</a>
      </div>
    </div>`;
}
