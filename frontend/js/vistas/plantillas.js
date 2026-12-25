// Gestión de plantillas, áreas, preguntas y asignación a usuarios (RF-03 a RF-06) - solo administrador
import { api } from '../api.js';
import { badgeEstado, confirmar, esc, icono, modal, toast } from '../ui.js';

export async function render(cont, ctx) {
  if (ctx.param) return detalle(cont, Number(ctx.param), ctx);
  return lista(cont);
}

// ---------- Lista de plantillas ----------
async function lista(cont) {
  const plantillas = await api('/api/plantillas');
  cont.innerHTML = `
    <div class="cabecera-pagina">
      <div><h1>Plantillas de evaluación</h1><p>Cada plantilla tiene áreas, y cada área sus preguntas.</p></div>
      <button class="btn" id="nueva">${icono('mas')} Nueva plantilla</button>
    </div>
    <div class="panel"><div class="tabla-wrap"><table>
      <thead><tr><th>Plantilla</th><th>Áreas</th><th>Preguntas</th><th>Usuarios</th><th>Versión</th><th>Estado</th><th></th></tr></thead>
      <tbody>${plantillas.length ? plantillas.map((p) => `
        <tr>
          <td><b>${esc(p.nombre)}</b></td><td>${p.num_areas}</td><td>${p.num_preguntas}</td>
          <td>${p.num_usuarios}</td><td>v${p.version}</td><td>${badgeEstado(p.estado)}</td>
          <td class="acc"><a class="btn sec peq" href="#/plantillas/${p.id}">${icono('editar')} Configurar</a></td>
        </tr>`).join('') : '<tr><td colspan="7" class="vacio">Aún no hay plantillas.</td></tr>'}</tbody>
    </table></div></div>`;

  cont.querySelector('#nueva').onclick = () => modal({
    titulo: 'Nueva plantilla',
    cuerpo: camposPlantilla({}),
    textoGuardar: 'Crear plantilla',
    alGuardar: async (d) => {
      const p = await api('/api/plantillas', { metodo: 'POST', cuerpo: { nombre: d.nombre, descripcion: d.descripcion } });
      toast('Plantilla creada. Agrega sus áreas y preguntas.');
      location.hash = `#/plantillas/${p.id}`;
    },
  });
}

const camposPlantilla = (p) => `
  <div class="campo"><label>Nombre</label><input name="nombre" required minlength="3" value="${esc(p.nombre || '')}"></div>
  <div class="campo"><label>Descripción</label><input name="descripcion" value="${esc(p.descripcion || '')}"></div>
  ${p.id ? `<div class="campo"><label>Estado</label><select name="estado">
    <option value="activa" ${p.estado === 'activa' ? 'selected' : ''}>Activa (disponible para evaluar)</option>
    <option value="inactiva" ${p.estado === 'inactiva' ? 'selected' : ''}>Inactiva</option></select></div>` : ''}`;

// ---------- Detalle: datos, usuarios asignados, áreas y preguntas ----------
async function detalle(cont, id, ctx) {
  const [p, usuarios] = await Promise.all([api(`/api/plantillas/${id}`), api('/api/usuarios')]);
  const encargados = usuarios.filter((u) => u.rol === 'encargado' && u.activo);
  const recargar = () => render(cont, ctx);

  cont.innerHTML = `
    <div class="cabecera-pagina">
      <div><a href="#/plantillas" class="btn sec peq">${icono('volver')} Volver</a></div>
      <div>${badgeEstado(p.estado)} <span class="badge b-gris">Versión ${p.version}</span></div>
    </div>
    <div class="panel">
      <h3>Datos de la plantilla</h3>
      <form id="form-datos">${camposPlantilla(p)}<button class="btn" type="submit">Guardar cambios</button></form>
    </div>
    <div class="panel">
      <h3>Usuarios asignados</h3>
      <form id="form-usuarios">
        <div class="lista-check">${encargados.length ? encargados.map((u) => `
          <label><input type="checkbox" name="u" value="${u.id}" ${p.asignados.includes(u.id) ? 'checked' : ''}>
            ${esc(u.nombre)} <small style="color:var(--texto-suave)">${esc(u.sucursal || '')}</small></label>`).join('')
          : '<span class="vacio">No hay encargados activos.</span>'}</div>
        <button class="btn" type="submit">Guardar asignación</button>
      </form>
    </div>
    <div class="cabecera-pagina">
      <h3 style="margin:0">Áreas y preguntas</h3>
      <button class="btn" id="nueva-area">${icono('mas')} Agregar área</button>
    </div>
    ${p.areas.length ? p.areas.map((a) => `
      <div class="panel">
        <div class="cabecera-pagina" style="margin-top:0">
          <h3 style="margin:0">${esc(a.nombre)}</h3>
          <div class="acc">
            <button class="btn sec peq" data-pregunta-nueva="${a.id}">${icono('mas')} Pregunta</button>
            <button class="btn sec peq" data-area-editar="${a.id}">${icono('editar')}</button>
            <button class="btn peligro peq" data-area-borrar="${a.id}" aria-label="Eliminar área">${icono('borrar')}</button>
          </div>
        </div>
        <div class="tabla-wrap"><table>
          <tbody>${a.preguntas.length ? a.preguntas.map((q) => `
            <tr><td>${esc(q.descripcion)}</td>
              <td class="acc">
                <button class="btn sec peq" data-editar="${q.id}">${icono('editar')}</button>
                <button class="btn peligro peq" data-borrar="${q.id}" aria-label="Eliminar">${icono('borrar')}</button>
              </td></tr>`).join('') : '<tr><td class="vacio">Esta área aún no tiene preguntas.</td></tr>'}</tbody>
        </table></div>
      </div>`).join('') : '<div class="panel vacio">Esta plantilla aún no tiene áreas.</div>'}`;

  const enviar = (fn) => async (e) => {
    e.preventDefault();
    try { await fn(Object.fromEntries(new FormData(e.target).entries())); recargar(); }
    catch (err) { toast(err.message, 'error'); }
  };
  cont.querySelector('#form-datos').addEventListener('submit', enviar(async (d) => {
    await api(`/api/plantillas/${id}`, { metodo: 'PUT', cuerpo: { nombre: d.nombre, descripcion: d.descripcion, estado: d.estado } });
    toast('Plantilla actualizada');
  }));
  cont.querySelector('#form-usuarios').addEventListener('submit', async (e) => {
    e.preventDefault();
    const usuariosIds = [...e.target.querySelectorAll('input:checked')].map((i) => i.value);
    try {
      await api(`/api/plantillas/${id}/usuarios`, { metodo: 'PUT', cuerpo: { usuarios: usuariosIds } });
      toast('Asignación guardada');
    } catch (err) { toast(err.message, 'error'); }
  });

  // áreas
  const campoNombre = (titulo, valor = '') =>
    `<div class="campo"><label>${titulo}</label><input name="nombre" required minlength="2" value="${esc(valor)}"></div>`;
  const campoPregunta = (valor = '') =>
    `<div class="campo"><label>Pregunta</label><input name="descripcion" required minlength="3" placeholder="¿Las áreas están limpias?" value="${esc(valor)}"></div>`;
  const guardar = (metodo, ruta, mensaje) => async (d) => {
    await api(ruta, { metodo, cuerpo: d });
    toast(mensaje);
    recargar();
  };

  cont.querySelector('#nueva-area').onclick = () => modal({
    titulo: 'Agregar área', cuerpo: campoNombre('Nombre del área'),
    alGuardar: guardar('POST', `/api/plantillas/${id}/areas`, 'Área agregada') });
  cont.querySelectorAll('[data-area-editar]').forEach((b) => b.onclick = () => {
    const a = p.areas.find((x) => x.id === Number(b.dataset.areaEditar));
    modal({ titulo: 'Editar área', cuerpo: campoNombre('Nombre del área', a.nombre),
      alGuardar: guardar('PUT', `/api/areas/${a.id}`, 'Área actualizada') });
  });
  cont.querySelectorAll('[data-area-borrar]').forEach((b) => b.onclick = async () => {
    if (!(await confirmar('¿Eliminar el área y sus preguntas? Las evaluaciones ya finalizadas no se modifican.', 'Eliminar', true))) return;
    try { await api(`/api/areas/${b.dataset.areaBorrar}`, { metodo: 'DELETE' }); toast('Área eliminada'); recargar(); }
    catch (err) { toast(err.message, 'error'); }
  });

  // preguntas
  cont.querySelectorAll('[data-pregunta-nueva]').forEach((b) => b.onclick = () => modal({
    titulo: 'Agregar pregunta', cuerpo: campoPregunta(),
    alGuardar: guardar('POST', `/api/areas/${b.dataset.preguntaNueva}/preguntas`, 'Pregunta guardada') }));
  cont.querySelectorAll('[data-editar]').forEach((b) => b.onclick = () => {
    const q = p.areas.flatMap((a) => a.preguntas).find((x) => x.id === Number(b.dataset.editar));
    modal({ titulo: 'Editar pregunta', cuerpo: campoPregunta(q.descripcion),
      alGuardar: guardar('PUT', `/api/preguntas/${q.id}`, 'Pregunta guardada') });
  });
  cont.querySelectorAll('[data-borrar]').forEach((b) => b.onclick = async () => {
    if (!(await confirmar('¿Eliminar esta pregunta? Las evaluaciones ya finalizadas no se modifican.', 'Eliminar', true))) return;
    try { await api(`/api/preguntas/${b.dataset.borrar}`, { metodo: 'DELETE' }); toast('Pregunta eliminada'); recargar(); }
    catch (err) { toast(err.message, 'error'); }
  });
}
