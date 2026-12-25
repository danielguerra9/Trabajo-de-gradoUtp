import { api, sesion } from './api.js';
import { icono } from './ui.js';

if (sesion.get()) location.replace('app.html');

const form = document.getElementById('form-login');
const caja = document.getElementById('error');
const boton = document.getElementById('btn-entrar');
const clave = document.getElementById('contrasena');
const ver = document.getElementById('ver');

ver.innerHTML = icono('ojo');
ver.onclick = () => { clave.type = clave.type === 'password' ? 'text' : 'password'; };

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  caja.classList.add('oculto');
  boton.disabled = true;
  boton.textContent = 'Ingresando...';
  try {
    const datos = await api('/api/auth/login', {
      metodo: 'POST',
      cuerpo: { username: form.username.value, password: form.contrasena.value },
    });
    sesion.set({ token: datos.access_token });
    sesion.set({ token: datos.access_token, usuario: await api('/api/auth/me') });
    location.href = 'app.html';
  } catch (err) {
    caja.textContent = err.message;
    caja.classList.remove('oculto');
    boton.disabled = false;
    boton.textContent = 'Ingresar';
  }
});
