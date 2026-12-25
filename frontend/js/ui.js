// Utilidades de interfaz: iconos, formato, modales y avisos
export const esc = (s) => String(s ?? '').replace(/[&<>"']/g,
  (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const ICONOS = {
  inicio: '<path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
  evaluar: '<rect x="6" y="4" width="12" height="17" rx="2"/><path d="M9 4h6v2H9z"/><path d="m9 13 2 2 4-4"/>',
  historial: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  indicadores: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
  plantillas: '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>',
  usuarios: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c0-3.6 2.9-6 6.5-6s6.5 2.4 6.5 6"/><circle cx="17.5" cy="9" r="2.5"/><path d="M17 14c2.7 0 4.5 1.8 4.5 5"/>',
  menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
  salir: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="m16 17 5-5-5-5M21 12H9"/>',
  mas: '<path d="M12 5v14M5 12h14"/>',
  editar: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
  borrar: '<path d="M3 6h18M8 6V4h8v2M6 6l1 14h10l1-14"/>',
  check: '<path d="m5 12 5 5 9-10"/>',
  x: '<path d="M6 6l12 12M18 6 6 18"/>',
  menos: '<path d="M5 12h14"/>',
  ojo: '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  encender: '<path d="M12 3v9"/><path d="M6.4 6.4a8 8 0 1 0 11.2 0"/>',
  volver: '<path d="M19 12H5M11 6l-6 6 6 6"/>',
};

export const icono = (nombre, clase = '') =>
  `<svg class="ico ${clase}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONOS[nombre] || ''}</svg>`;

export const LOGO = '<span class="logo-icono"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-4-1-7 1-10z"/></svg></span>';

// ---------- Formato ----------
export const fechaHora = (iso) => iso
  ? new Date(iso).toLocaleString('es-PA', { day: '2-digit', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' })
  : '—';

export const fechaLarga = (d = new Date()) => {
  const t = d.toLocaleDateString('es-PA', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
  return t.charAt(0).toUpperCase() + t.slice(1);
};

export const pct = (n) => (n == null ? '—' : `${Number(n).toFixed(1).replace(/\.0$/, '')}%`);

export function badgeNivel(nivel) {
  const clase = { Excelente: 'b-ok', Bueno: 'b-bueno', Regular: 'b-aviso', Deficiente: 'b-error' }[nivel] || 'b-gris';
  return `<span class="badge ${clase}">${esc(nivel || '—')}</span>`;
}

export const badgeEstado = (estado) => estado === 'finalizada'
  ? '<span class="badge b-ok">Finalizada</span>'
  : estado === 'en_progreso' ? '<span class="badge b-aviso">En progreso</span>'
    : estado === 'bloqueado' ? '<span class="badge b-error">Bloqueado</span>'
      : estado === 'activa' || estado === 'activo' ? `<span class="badge b-ok">${esc(estado === 'activa' ? 'Activa' : 'Activo')}</span>`
      : `<span class="badge b-gris">${esc(estado === 'inactiva' ? 'Inactiva' : 'Inactivo')}</span>`;

// ---------- Avisos ----------
export function toast(mensaje, tipo = 'ok') {
  const t = document.createElement('div');
  t.className = 'toast' + (tipo === 'error' ? ' error' : '');
  t.setAttribute('role', 'status');
  t.textContent = mensaje;
  document.body.appendChild(t);
  setTimeout(() => t.remove(), 3200);
}

// ---------- Modal con formulario ----------
// cuerpo: HTML de los campos. alGuardar(datos) puede lanzar un Error para mostrarlo dentro del modal.
export function modal({ titulo, cuerpo, textoGuardar = 'Guardar', alGuardar }) {
  const fondo = document.createElement('div');
  fondo.className = 'modal-fondo';
  fondo.innerHTML = `
    <form class="modal" role="dialog" aria-modal="true" aria-label="${esc(titulo)}">
      <h3>${esc(titulo)}</h3>
      <div class="error-form oculto"></div>
      ${cuerpo}
      <div class="pie">
        <button type="button" class="btn sec" data-cerrar>Cancelar</button>
        <button type="submit" class="btn">${esc(textoGuardar)}</button>
      </div>
    </form>`;
  document.body.appendChild(fondo);
  const form = fondo.querySelector('form');
  const caja = fondo.querySelector('.error-form');
  const cerrar = () => fondo.remove();
  fondo.querySelector('[data-cerrar]').onclick = cerrar;
  fondo.addEventListener('mousedown', (e) => { if (e.target === fondo) cerrar(); });
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const boton = form.querySelector('[type=submit]');
    boton.disabled = true;
    caja.classList.add('oculto');
    try {
      await alGuardar(Object.fromEntries(new FormData(form).entries()));
      cerrar();
    } catch (err) {
      caja.textContent = err.message;
      caja.classList.remove('oculto');
      boton.disabled = false;
    }
  });
  const primero = form.querySelector('input,select');
  if (primero) primero.focus();
  return { cerrar };
}

export function confirmar(mensaje, textoOk = 'Confirmar', peligro = false) {
  return new Promise((resolver) => {
    const fondo = document.createElement('div');
    fondo.className = 'modal-fondo';
    fondo.innerHTML = `
      <div class="modal" role="alertdialog" aria-modal="true">
        <h3>${esc(mensaje)}</h3>
        <div class="pie">
          <button class="btn sec" data-no>Cancelar</button>
          <button class="btn ${peligro ? 'peligro' : ''}" data-si>${esc(textoOk)}</button>
        </div>
      </div>`;
    document.body.appendChild(fondo);
    const fin = (v) => { fondo.remove(); resolver(v); };
    fondo.querySelector('[data-no]').onclick = () => fin(false);
    fondo.querySelector('[data-si]').onclick = () => fin(true);
    fondo.querySelector('[data-si]').focus();
  });
}

export const cargando = (cont) => { cont.innerHTML = '<div class="cargando">Cargando…</div>'; };
