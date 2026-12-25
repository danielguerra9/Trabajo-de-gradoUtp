// Inicio: bienvenida y accesos rápidos según el rol
import { esc, fechaLarga, icono } from '../ui.js';

const ACCIONES = {
  administrador: [
    ['#/indicadores', 'indicadores', 'Indicadores'],
    ['#/historial', 'historial', 'Historial de evaluaciones'],
    ['#/plantillas', 'plantillas', 'Plantillas'],
    ['#/usuarios', 'usuarios', 'Usuarios'],
  ],
  encargado: [
    ['#/evaluar', 'evaluar', 'Nueva evaluación'],
    ['#/historial', 'historial', 'Mis evaluaciones'],
  ],
};

export async function render(cont, { usuario, esAdmin }) {
  const acciones = ACCIONES[usuario.rol];
  cont.innerHTML = `
    <section class="banner">
      <small>¡Bienvenido!</small>
      <h1>${esc(usuario.nombre)}</h1>
      <div class="fecha">${esc(fechaLarga())}</div>
    </section>
    <h2 class="seccion-titulo">Acciones rápidas ${esAdmin ? '(Corporativas)' : `(${esc(usuario.sucursal || 'Sucursal')})`}</h2>
    <div class="acciones">
      ${acciones.map(([href, ic, texto]) => `
        <a class="accion" href="${href}">
          <span class="tile">${icono(ic)}</span>${esc(texto)}
        </a>`).join('')}
    </div>`;
}
