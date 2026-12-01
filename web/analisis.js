function crearEstudio(datos) {
  const corto = ['Casos', 'Red', 'L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7'];
  const nombre = ['Casos CDMX', 'Red completa', ...Array.from({length: 7}, (_, i) => `Línea ${i + 1}`)];
  const colorViajes = '#12776d', colorCasos = '#b54d22', colorModelo = '#3759a3';
  const suma = lista => lista.reduce((acum, valor) => acum + valor, 0);
  const media = lista => lista.length ? suma(lista) / lista.length : null;
  const total = semana => suma(semana.lineas);
  const formatos = new Map();
  function numero(valor, decimales = 0) {
    if (!Number.isFinite(valor)) return '—';
    if (!formatos.has(decimales)) {
      formatos.set(decimales, new Intl.NumberFormat('es-MX', {
        minimumFractionDigits: decimales, maximumFractionDigits: decimales
      }));
    }
    return formatos.get(decimales).format(Math.abs(valor) < 0.5 * 10 ** -decimales ? 0 : valor);
  }
  const formatosFecha = [true, false].map(conAnio => new Intl.DateTimeFormat('es-MX', {
    day: 'numeric', month: 'short', ...(conAnio ? {year: 'numeric'} : {}), timeZone: 'UTC'
  }));
  function fecha(iso, breve = false) {
    return formatosFecha[breve ? 1 : 0].format(new Date(iso + 'T00:00:00Z')).replace(/\./g, '');
  }
  function desplazar(iso, dias) {
    const dia = new Date(iso + 'T00:00:00Z');
    dia.setUTCDate(dia.getUTCDate() + dias);
    return dia.toISOString().slice(0, 10);
  }
  function cuantiles(lista, p) {
    if (!lista.length) return null;
    const orden = [...lista].sort((a, b) => a - b);
    const pos = p * (orden.length - 1), inf = Math.floor(pos);
    return orden[inf] + (pos - inf) * (orden[Math.ceil(pos)] - orden[inf]);
  }
  function filas(semanas, escala = 'nivel') {
    const niveles = semanas.map(s => ({fin: s.fin, valores: [s.casos, total(s), ...s.lineas]}));
    if (escala === 'nivel') return niveles;
    const indice = new Map(niveles.map(s => [s.fin, s]));
    return niveles.flatMap(s => {
      const previa = indice.get(desplazar(s.fin, -7));
      return previa ? [{fin: s.fin, valores: s.valores.map((v, i) => v - previa.valores[i])}] : [];
    });
  }
  function pares(serie, columnaX, columnaY, desfase = 0) {
    const indice = new Map(serie.map(s => [s.fin, s]));
    return serie.flatMap(actual => {
      const previa = indice.get(desplazar(actual.fin, -7 * desfase));
      return previa ? [{fin: actual.fin, origen: previa.fin, x: previa.valores[columnaX], y: actual.valores[columnaY]}] : [];
    });
  }
  function rangos(valores) {
    const orden = valores.map((valor, i) => ({valor, i})).sort((a, b) => a.valor - b.valor);
    const salida = Array(valores.length);
    for (let i = 0; i < orden.length;) {
      let j = i + 1;
      while (j < orden.length && orden[j].valor === orden[i].valor) j++;
      for (let k = i; k < j; k++) salida[orden[k].i] = (i + j + 1) / 2;
      i = j;
    }
    return salida;
  }
  function correlacion(x, y, metodo = 'pearson') {
    if (x.length < 3 || x.length !== y.length) return null;
    if (metodo === 'spearman') { x = rangos(x); y = rangos(y); }
    const mx = media(x), my = media(y);
    let xx = 0, yy = 0, xy = 0;
    for (let i = 0; i < x.length; i++) {
      const dx = x[i] - mx, dy = y[i] - my;
      xx += dx * dx; yy += dy * dy; xy += dx * dy;
    }
    return xx && yy ? Math.max(-1, Math.min(1, xy / Math.sqrt(xx * yy))) : null;
  }
  function matriz(serie, metodo) {
    const columnas = nombre.map((_, i) => serie.map(s => s.valores[i]));
    return columnas.map(x => columnas.map(y => correlacion(x, y, metodo)));
  }
  function metricas(prueba, clave) {
    const errores = prueba.map(f => f[clave] - f.observado);
    const mse = media(errores.map(e => e ** 2)), promedio = media(prueba.map(f => f.observado));
    const variacion = media(prueba.map(f => (f.observado - promedio) ** 2));
    const maximo = errores.reduce((mejor, e, i) => Math.abs(e) > Math.abs(errores[mejor]) ? i : mejor, 0);
    return {mae: media(errores.map(Math.abs)), rmse: Math.sqrt(mse), r2: variacion ? 1 - mse / variacion : null,
      sesgo: media(errores), peor: prueba[maximo], errorMax: errores[maximo]};
  }
  function tono(r) {
    if (!Number.isFinite(r)) return 'background:#f1f3f2;color:#4e5f5d';
    const fondo = [248,249,246], extremo = r < 0 ? [100,62,137] : [12,104,96];
    const t = Math.abs(r), rgb = fondo.map((v, i) => Math.round(v + (extremo[i] - v) * t));
    const lum = rgb.map(c => { const u = c / 255; return u <= .04045 ? u / 12.92 : ((u + .055) / 1.055) ** 2.4; });
    const l = .2126 * lum[0] + .7152 * lum[1] + .0722 * lum[2];
    return `background:rgb(${rgb.join(',')});color:${l < .18 ? '#fff' : '#101c1a'}`;
  }
  function tabla(encabezados, cuerpo, titulo = '') {
    return `<div class="tabla-scroll"><table>${titulo ? `<caption>${titulo}</caption>` : ''}<thead><tr>${encabezados.map(x => `<th scope="col">${x}</th>`).join('')}</tr></thead><tbody>${cuerpo.map(f => `<tr><th scope="row">${f[0]}</th>${f.slice(1).map(x => `<td>${x}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  }
  function resumenMatriz(contenedor, detalle, serie, metodo, estado) {
    const valores = matriz(serie, metodo);
    const etiqueta = metodo === 'spearman' ? 'ρ de Spearman' : 'r de Pearson';
    contenedor.innerHTML = `<table class="heat"><caption class="sr">Correlación de la misma semana. ${serie.length} pares por celda.</caption><thead><tr><th scope="col"><span class="sr">Variable</span></th>${corto.map((t, i) => `<th scope="col"><abbr title="${nombre[i]}">${t}</abbr></th>`).join('')}</tr></thead><tbody>${valores.map((r, i) => `<tr><th scope="row"><abbr title="${nombre[i]}">${corto[i]}</abbr></th>${r.map((v, j) => `<td><button type="button" data-i="${i}" data-j="${j}" style="${tono(v)}" aria-label="${nombre[i]} y ${nombre[j]}, ${etiqueta} ${numero(v, 3)}">${numero(v, 2)}</button></td>`).join('')}</tr>`).join('')}</tbody></table>`;
    function seleccionar(i, j, enfocar = false) {
      estado.i = i; estado.j = j;
      contenedor.querySelectorAll('button').forEach(b => {
        const activo = Number(b.dataset.i) === i && Number(b.dataset.j) === j;
        b.setAttribute('aria-pressed', String(activo)); b.tabIndex = activo ? 0 : -1;
        if (activo && enfocar) b.focus();
      });
      const valor = valores[i][j];
      let nota = i === j ? 'La diagonal compara una serie consigo misma.' : '';
      if ((i === 1 && j > 1) || (j === 1 && i > 1)) nota = 'El total de la red incluye los viajes de esta línea.';
      if (valor === null) nota = 'Se requieren al menos tres pares y variación en ambas series.';
      detalle.textContent = `${nombre[i]} × ${nombre[j]} · ${etiqueta} = ${numero(valor, 3)} · ${numero(serie.length)} pares. ${nota}`;
    }
    contenedor.onclick = e => {
      const b = e.target.closest('button');
      if (b) seleccionar(Number(b.dataset.i), Number(b.dataset.j));
    };
    contenedor.onkeydown = e => {
      const deltas = {ArrowUp: [-1,0], ArrowDown: [1,0], ArrowLeft: [0,-1], ArrowRight: [0,1]};
      if (!e.target.closest('button') || !deltas[e.key]) return;
      e.preventDefault(); e.stopPropagation();
      const [di, dj] = deltas[e.key];
      seleccionar(Math.max(0, Math.min(8, estado.i + di)), Math.max(0, Math.min(8, estado.j + dj)), true);
    };
    seleccionar(estado.i, estado.j);
  }
  function abreviar(v) {
    const a = Math.abs(v);
    if (a >= 1e6) return numero(v / 1e6, a % 1e6 === 0 ? 0 : 1) + ' M';
    if (a >= 1e3) return numero(v / 1e3, a % 1e3 === 0 ? 0 : 1) + ' mil';
    return numero(v);
  }
  function lineaTemporal(fechas, series, titulo, activo = null) {
    if (!fechas.length) return '<p class="vacio">El intervalo seleccionado no contiene semanas completas.</p>';
    const W = 720, H = 204, L = 72, R = 32, T = 15, B = 34;
    const max = Math.max(1, ...series.flatMap(s => s.valores));
    const pasoBase = 10 ** Math.floor(Math.log10(max / 3));
    const paso = Math.ceil(max / (3 * pasoBase)) * pasoBase, techo = 3 * paso;
    const x = i => fechas.length === 1 ? (W + L - R) / 2 : L + i * (W - L - R) / (fechas.length - 1);
    const y = v => H - B - v / techo * (H - B - T);
    const cuadricula = [0, 1, 2, 3].map(k => `<line class="guia" x1="${L}" x2="${W - R}" y1="${y(k * paso)}" y2="${y(k * paso)}"/><text class="eje" x="${L - 8}" y="${y(k * paso) + 5}" text-anchor="end">${abreviar(k * paso)}</text>`).join('');
    const ticks = [...new Set([0, Math.floor((fechas.length - 1) / 2), fechas.length - 1])];
    const fechasEje = ticks.map(i => `<text class="eje" x="${x(i)}" y="${H - 6}" text-anchor="${fechas.length === 1 ? 'middle' : i === 0 ? 'start' : i === fechas.length - 1 ? 'end' : 'middle'}">${fecha(fechas[i])}</text>`).join('');
    const caminos = series.map(s => {
      const puntos = s.valores.map((v, i) => `${x(i).toFixed(2)},${y(v).toFixed(2)}`).join(' ');
      const elegido = activo ?? (fechas.length === 1 ? 0 : null);
      const marca = elegido === null ? '' : `<circle cx="${x(elegido)}" cy="${y(s.valores[elegido])}" r="4.5" fill="${s.color}" stroke="white" stroke-width="1.7"/>`;
      return `<polyline fill="none" stroke="${s.color}" stroke-width="3" ${s.discontinua ? 'stroke-dasharray="7 4"' : ''} stroke-linejoin="round" points="${puntos}"/>${marca}`;
    }).join('');
    const cursor = activo === null ? '' : `<line x1="${x(activo)}" x2="${x(activo)}" y1="${T}" y2="${H - B}" stroke="#718884" stroke-dasharray="3 4"/>`;
    return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${titulo}">${cuadricula}${fechasEje}${cursor}${caminos}</svg>`;
  }
  function dispersion(puntos, etiquetaX, etiquetaY) {
    if (!puntos.length) return '<p class="vacio">Amplía el intervalo o reduce el desfase para obtener pares.</p>';
    const W = 660, H = 288, L = 78, R = 35, T = 35, B = 54;
    function dominio(v) {
      let min = Math.min(...v), max = Math.max(...v);
      const margen = (max - min) * .06 || Math.max(1, Math.abs(min) * .05);
      return [min - margen, max + margen];
    }
    const [x0, x1] = dominio(puntos.map(p => p.x)), [y0, y1] = dominio(puntos.map(p => p.y));
    const x = v => L + (v - x0) / (x1 - x0) * (W - L - R);
    const y = v => H - B - (v - y0) / (y1 - y0) * (H - B - T);
    const gridas = [0, .5, 1].map(k => {
      const xv = x0 + k * (x1 - x0), yv = y0 + k * (y1 - y0);
      return `<line class="guia" x1="${L}" x2="${W - R}" y1="${y(yv)}" y2="${y(yv)}"/><text class="eje" x="${L - 8}" y="${y(yv) + 5}" text-anchor="end">${abreviar(yv)}</text><text class="eje" x="${x(xv)}" y="${H - B + 21}" text-anchor="middle">${abreviar(xv)}</text>`;
    }).join('');
    const puntosSvg = puntos.map(p => `<circle cx="${x(p.x).toFixed(2)}" cy="${y(p.y).toFixed(2)}" r="4.5" fill="${colorViajes}" fill-opacity=".68"><title>Viajes: ${numero(p.x)} (${fecha(p.origen)}). Casos: ${numero(p.y)} (${fecha(p.fin)}).</title></circle>`).join('');
    return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${etiquetaY} en función de ${etiquetaX}">${gridas}<text class="rotulo" x="${L}" y="20">${etiquetaY}</text>${puntosSvg}<text class="rotulo" x="${(L + W - R) / 2}" y="${H - 4}" text-anchor="middle">${etiquetaX}</text></svg>`;
  }
  return {datos, corto, nombre, colorViajes, colorCasos, colorModelo, suma, media, total, numero, fecha,
    desplazar, cuantiles, filas, pares, correlacion, matriz, metricas, tabla, resumenMatriz, lineaTemporal, dispersion};
}
