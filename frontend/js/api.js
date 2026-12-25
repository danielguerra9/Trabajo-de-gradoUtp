// Comunicación con el API Gateway (todas las rutas empiezan con /api)
const CLAVE = 'ignite_sesion';

export const sesion = {
  get() { try { return JSON.parse(localStorage.getItem(CLAVE)); } catch { return null; } },
  set(valor) { try { localStorage.setItem(CLAVE, JSON.stringify(valor)); } catch { /* sin almacenamiento */ } },
  clear() { try { localStorage.removeItem(CLAVE); } catch { /* sin almacenamiento */ } },
};

export async function api(ruta, { metodo = 'GET', cuerpo, params } = {}) {
  const s = sesion.get();
  let url = ruta;
  if (params) {
    const q = new URLSearchParams();
    for (const [k, v] of Object.entries(params)) if (v !== '' && v != null) q.append(k, v);
    if (q.toString()) url += '?' + q.toString();
  }
  const r = await fetch(url, {
    method: metodo,
    headers: { 'Content-Type': 'application/json', ...(s ? { Authorization: 'Bearer ' + s.token } : {}) },
    body: cuerpo ? JSON.stringify(cuerpo) : undefined,
  });
  let datos = null;
  try { datos = await r.json(); } catch { /* respuesta sin cuerpo */ }
  if (!r.ok) {
    if (r.status === 401 && !ruta.includes('/auth/login')) {
      sesion.clear();
      location.href = 'index.html';
      throw new Error('Sesión expirada');
    }
    let msg = datos && datos.detail;
    if (Array.isArray(msg)) msg = msg.map((d) => d.msg).join('; ');
    throw new Error(msg || `Error ${r.status}`);
  }
  return datos;
}
