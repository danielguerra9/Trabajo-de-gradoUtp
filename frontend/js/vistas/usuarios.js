// Gestión de usuarios (RF-02) - solo administrador
import { api } from '../api.js';
import { badgeEstado, confirmar, esc, icono, modal, toast } from '../ui.js';

export async function render(cont, { usuario: yo }) {
  const [lista, sucursales] = await Promise.all([api('/api/usuarios'), api('/api/sucursales')]);

  cont.innerHTML = `
    <div class="cabecera-pagina">
      <div><h1>Usuarios</h1><p>Administra quién puede acceder a la plataforma.</p></div>
      <button class="btn" id="nuevo">${icono('mas')} Nuevo usuario</button>
    </div>
    <div class="panel"><div class="tabla-wrap"><table>
      <thead><tr><th>Usuario</th><th>Correo</th><th>Rol</th><th>Sucursal</th><th>Estado</th><th></th></tr></thead>
      <tbody>${lista.map((u) => `
        <tr>
          <td><b>${esc(u.nombre)}</b><br><small style="color:var(--texto-suave)">${esc(u.username)}</small></td>
          <td>${esc(u.email)}</td>
          <td>${u.rol === 'administrador' ? 'Administrador' : 'Encargado'}</td>
          <td>${esc(u.sucursal || '—')}</td><td>${badgeEstado(u.estado)}</td>
          <td class="acc">
            <button class="btn sec peq" data-editar="${u.id}">${icono('editar')} Editar</button>
            ${u.bloqueado ? `<button class="btn sec peq" data-desbloquear="${u.id}">${icono('encender')} Desbloquear</button>` : ''}
            ${u.id !== yo.id ? `<button class="btn sec peq" data-estado="${u.id}">${icono('encender')} ${u.activo ? 'Desactivar' : 'Activar'}</button>` : ''}
          </td>
        </tr>`).join('')}</tbody></table></div></div>`;

  const formulario = (u = {}) => `
    <div class="fila-campos">
      <div class="campo"><label>Usuario</label><input name="username" required minlength="3" maxlength="50" value="${esc(u.username || '')}" ${u.id ? 'readonly' : ''}></div>
      <div class="campo"><label>Nombre completo</label><input name="nombre" required minlength="2" value="${esc(u.nombre || '')}"></div>
    </div>
    <div class="campo"><label>Correo electrónico</label><input name="email" type="email" required value="${esc(u.email || '')}"></div>
    <div class="campo"><label>Contraseña ${u.id ? '(dejar vacío para no cambiarla)' : '(mínimo 8 caracteres)'}</label>
      <input name="password" type="password" minlength="8" ${u.id ? '' : 'required'} autocomplete="new-password"></div>
    <div class="fila-campos">
      <div class="campo"><label>Rol</label><select name="rol">
        <option value="encargado" ${u.rol === 'encargado' ? 'selected' : ''}>Encargado</option>
        <option value="administrador" ${u.rol === 'administrador' ? 'selected' : ''}>Administrador</option></select></div>
      <div class="campo"><label>Sucursal</label><select name="sucursal_id">
        <option value="">— Ninguna —</option>
        ${sucursales.map((s) => `<option value="${s.id}" ${u.sucursal_id === s.id ? 'selected' : ''}>${esc(s.nombre)}</option>`).join('')}
      </select></div>
    </div>`;

  const guardar = (id) => async (d) => {
    const cuerpo = {
      nombre: d.nombre, email: d.email, rol: d.rol,
      sucursal_id: d.sucursal_id ? Number(d.sucursal_id) : null,
    };
    if (id) {
      if (d.password) cuerpo.password = d.password;
      await api(`/api/usuarios/${id}`, { metodo: 'PUT', cuerpo });
    } else {
      await api('/api/usuarios', { metodo: 'POST', cuerpo: { ...cuerpo, username: d.username, password: d.password } });
    }
    toast(id ? 'Usuario actualizado' : 'Usuario creado');
    render(cont, { usuario: yo });
  };

  cont.querySelector('#nuevo').onclick = () =>
    modal({ titulo: 'Nuevo usuario', cuerpo: formulario(), alGuardar: guardar(null) });
  cont.querySelectorAll('[data-editar]').forEach((b) => b.onclick = () => {
    const u = lista.find((x) => x.id === b.dataset.editar);
    modal({ titulo: 'Editar usuario', cuerpo: formulario(u), alGuardar: guardar(u.id) });
  });
  const accion = (atributo, ruta, mensaje, pregunta) => cont.querySelectorAll(`[${atributo}]`).forEach((b) => b.onclick = async () => {
    const u = lista.find((x) => x.id === b.dataset[atributo.replace('data-', '')]);
    if (!(await confirmar(pregunta(u), 'Confirmar'))) return;
    try {
      await api(`/api/usuarios/${u.id}/${ruta}`, { metodo: 'PATCH' });
      toast(mensaje);
      render(cont, { usuario: yo });
    } catch (e) { toast(e.message, 'error'); }
  });
  accion('data-estado', 'estado', 'Estado actualizado', (u) => `¿Deseas ${u.activo ? 'desactivar' : 'activar'} a ${u.nombre}?`);
  accion('data-desbloquear', 'desbloquear', 'Usuario desbloqueado', (u) => `¿Desbloquear a ${u.nombre}?`);
}
