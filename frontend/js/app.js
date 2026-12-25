// Punto de entrada: sidebar, navegación por hash y control de acceso por rol
import { api, sesion } from './api.js';
import { LOGO, cargando, esc, icono } from './ui.js';
import * as inicio from './vistas/inicio.js';
import * as indicadores from './vistas/indicadores.js';
import * as plantillas from './vistas/plantillas.js';
import * as evaluar from './vistas/evaluar.js';
import * as historial from './vistas/historial.js';
import * as usuarios from './vistas/usuarios.js';

const s = sesion.get();
if (!s) { location.replace('index.html'); }
const usuario = s.usuario;
const esAdmin = usuario.rol === 'administrador';

// ruta -> { vista, titulo, icono, roles }
const RUTAS = {
  inicio: { vista: inicio, titulo: 'Inicio', icono: 'inicio', roles: ['administrador', 'encargado'] },
  evaluar: { vista: evaluar, titulo: 'Nueva evaluación', icono: 'evaluar', roles: ['encargado'] },
  historial: { vista: historial, titulo: esAdmin ? 'Historial de evaluaciones' : 'Mis evaluaciones', icono: 'historial', roles: ['administrador', 'encargado'] },
  indicadores: { vista: indicadores, titulo: 'Indicadores', icono: 'indicadores', roles: ['administrador'] },
  plantillas: { vista: plantillas, titulo: 'Plantillas', icono: 'plantillas', roles: ['administrador'] },
  usuarios: { vista: usuarios, titulo: 'Usuarios', icono: 'usuarios', roles: ['administrador'] },
};

const permitidas = Object.entries(RUTAS).filter(([, r]) => r.roles.includes(usuario.rol));
const enlace = ([clave, r]) => `<a href="#/${clave}" data-ruta="${clave}">${icono(r.icono)}<span>${esc(r.titulo)}</span></a>`;

function dibujarSidebar() {
  const operativas = permitidas.filter(([c]) => ['inicio', 'evaluar', 'historial', 'indicadores'].includes(c));
  const mantenimiento = permitidas.filter(([c]) => ['plantillas', 'usuarios'].includes(c));
  document.getElementById('sidebar').innerHTML = `
    <div class="logo">${LOGO} App Ignite</div>
    <nav class="nav">
      <div class="nav-titulo">Opciones</div>
      ${operativas.map(enlace).join('')}
      ${mantenimiento.length ? `<div class="nav-titulo">Mantenimiento</div>${mantenimiento.map(enlace).join('')}` : ''}
    </nav>
    <div class="sidebar-pie">
      <div class="usuario-mini">
        <div class="avatar">${esc(usuario.nombre.charAt(0))}</div>
        <div><b>${esc(usuario.nombre)}</b><small>${esAdmin ? 'Administrador' : 'Encargado'}${usuario.sucursal ? ' · ' + esc(usuario.sucursal) : ''}</small></div>
      </div>
      <button class="btn sec" id="btn-salir" style="width:100%">${icono('salir')} Cerrar sesión</button>
    </div>`;
  document.getElementById('btn-salir').onclick = () => { sesion.clear(); location.href = 'index.html'; };
}

function alternarMenu(abrir) { document.body.classList.toggle('menu-abierto', abrir); }

async function navegar() {
  const [, clave = 'inicio', param] = (location.hash || '#/inicio').split('/');
  const ruta = RUTAS[clave];
  const vista = document.getElementById('vista');
  alternarMenu(false);
  if (!ruta || !ruta.roles.includes(usuario.rol)) { location.hash = '#/inicio'; return; }  // RN-02
  document.getElementById('titulo-pagina').textContent = ruta.titulo;
  document.title = `${ruta.titulo} · App Ignite`;
  document.querySelectorAll('.nav a').forEach((a) => a.classList.toggle('activo', a.dataset.ruta === clave));
  cargando(vista);
  try {
    await ruta.vista.render(vista, { usuario, param, esAdmin });
  } catch (err) {
    vista.innerHTML = `<div class="panel"><div class="error-form">${esc(err.message)}</div></div>`;
  }
  window.scrollTo(0, 0);
}

document.getElementById('btn-menu').innerHTML = icono('menu');
document.getElementById('btn-menu').onclick = () => alternarMenu(true);
document.getElementById('velo').onclick = () => alternarMenu(false);
window.addEventListener('hashchange', navegar);

dibujarSidebar();
// Verifica que la sesión siga siendo válida (usuario activo) antes de mostrar la vista
api('/api/auth/me').then(navegar).catch(() => { /* api() ya redirige al login si hay 401 */ });
