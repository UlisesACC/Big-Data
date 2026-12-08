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

function lecturaH1(c) {
  const bloques = c.validacion.slice(0,-1), prueba = c.validacion.at(-1);
  return `Resultado no concluyente. La regresión con viajes superó a persistencia en ${bloques.filter(b=>b[0]).length} de ${bloques.length} bloques de validación y en ${prueba[1]} de ${prueba[2]} semanas de prueba.`;
}
const etiquetasKPI = [
  ['Semanas','Domingos completos','semanas',0],['Viajes','Suma de afluencia','viajes',0],
  ['Casos CDMX','Suma de casos de la ciudad','casos_cdmx',0],
  ['Participación (%)','100 × viajes seleccionados / viajes de red','participacion_pct',2],
  ['Pearson','Correlación entre viajes y casos semanales','pearson',5],
  ['MAE H3','Media del error absoluto por línea–día en prueba','mae_h3',2],
  ['Días de revisión','Fechas distintas seleccionadas por la regla en prueba','dias_refuerzo',0]
];
function cifrasBench(E, filas) {
  const n=E.numero, tope=Math.max(...filas.map(r=>r.segundos));
  return E.tabla(['Escala','Motor','Mediana (s)','RSS pico (MiB)','Disco (bytes)'],filas.map(r=>[
    r.escala+'×',r.motor,n(r.segundos,3),n(r.rss_pico_bytes/2**20,1),n(r.disco_bytes)]))+
    filas.map(r=>`<div class="bar-row"><span>${r.motor} ${r.escala}×</span><div class="bar-track"><span class="bar-fill" style="width:${100*r.segundos/tope}%"></span></div><strong>${n(r.segundos,3)} s</strong></div>`).join('');
}
function bandaH1(E, rows) {
  if (!rows.length) return '<p>Sin dato en este intervalo de prueba.</p>';
  const low=Math.min(0,...rows.map(r=>r.pred_inf)), high=Math.max(...rows.flatMap(r=>[r.pred_sup,r.real,r.completo,r.persistencia]));
  const x=i=>62+i*613/Math.max(1,rows.length-1), y=v=>178-154*(v-low)/(high-low);
  const pts=k=>rows.map((r,i)=>x(i)+','+y(r[k]));
  const curvas=[['real','#b54d22'],['persistencia','#765185'],['completo','#3759a3'],['media','#10675f']];
  return `<figure><svg viewBox="0 0 730 215" role="img" aria-label="Casos semanales con banda predictiva bayesiana de 95 %"><polygon fill="#c1e3d6" points="${pts('pred_sup').concat(pts('pred_inf').reverse()).join(' ')}"/>${curvas.map(([k,color])=>`<polyline fill="none" stroke="${color}" stroke-width="2.5" points="${pts(k).join(' ')}"/>`).join('')}${[low,0,high].map(v=>`<text x="0" y="${y(v)}" class="eje">${E.numero(v)}</text>`).join('')}<text x="62" y="207">${rows[0].fecha}</text><text x="675" y="207" text-anchor="end">${rows.at(-1).fecha}</text></svg><figcaption>Observado (naranja) · Persistencia (violeta) · OLS (azul) · Bayes (verde). Sombreado: intervalo predictivo de 95 % en casos.</figcaption></figure>`;
}
function h1Filas(E) {
  const base=new Map(E.datos.modelo.prueba.map(r=>[r.fin,r]));
  return E.datos.curso.pred_bayes.filter(r=>r.bloque==='prueba').map(r=>({...base.get(r.fecha),...r}));
}
function dibujarCurso(E) {
  const c=E.datos.curso,n=E.numero,t=E.tabla;
  const html=(id,render)=>{const el=document.querySelector('[data-vista="'+id+'"]');if(el) el.innerHTML=render();};
  const p=c.perfil, cl=c.compose_final, hardware=c.hardware;
  const enlace=([label,url])=>`<a href="${url.replace(/^\.\.\//,'').replace(/^arquitectura\.md$/,'docs/arquitectura.md')}">${label}</a>`;
  html('programa',()=>t(['Unidad y tema','Práctica','Evidencia'],c.mapa.map(([tema,pr,ev])=>[tema,enlace(pr),ev.map(enlace).join(' · ')||enlace(pr)])));
  html('arquitectura',()=>`<div class="ruta"><b>CSV congelado / CKAN</b> → <b>ETL por lotes</b> → <b>Parquet Zstandard</b> → <b>DuckDB / Spark SQL</b></div><div class="ruta"><b>Panel semanal / línea–día</b> → <b>Modelos H1–H3</b> → <b>KPIs y refuerzos</b> → <b>Streamlit / HTML</b></div><p>DuckDB reúne siete líneas por fecha antes de sumar casos por semana. Spark SQL y el RDD contrastan los totales con pandas. El panel de pandas alimenta los modelos y los HTML. Streamlit combina Parquet, pronósticos e indicadores.</p><h3>Manifiesto del corte</h3>${t(['Tabla','Filas','Bytes','SHA-256'],Object.entries(c.corte.salidas).map(([k,v])=>[k,n(v.filas),n(v.bytes),'<code>'+v.sha256+'</code>']))}`);
  html('principios',()=>t(['Dimensión','Medición del corte'],[
    ['Volumen',n(p.filas_movilidad)+' filas de movilidad · '+n(p.bytes_movilidad)+' bytes. El volumen real es pequeño.'],
    ['Velocidad',n(p.lineas)+' filas por día en '+n(p.fechas_movilidad)+' fechas. La publicación se observa por corte.'],
    ['Variedad','CSV de movilidad y salud, catálogo JSON y texto auxiliar. '+n(p.etiquetas_linea)+' etiquetas originales de línea.'],
    ['Veracidad',n(p.nulos_pct,2)+' % de afluencias faltantes · '+n(p.fracciones)+' fracciones de L4 · '+n(p.duplicados)+' claves repetidas.'],
    ['Valor','Los datos se convierten en pronósticos, referencias y revisiones de servicio que apoyan decisiones sobre demanda y salud.']]));
  html('gobierno',()=>t(['Campo o material','Interpretación y control'],[
    ['fecha + linea_id','Una clave por línea–día. Se conservan la etiqueta, el literal y el valor decimal.'],
    ['Fecha de ingreso + ciudad','Casos confirmados en unidades médicas de CDMX. La residencia y el lugar del contagio son desconocidos.'],
    ['Licencias','SEMOVI: CC BY 4.0. Serie derivada de MexiCOVID19 y código propio: avisos MIT respectivos.'],
    ['Falacia ecológica','Una correlación entre totales de ciudad no permite atribuir riesgo individual a quienes viajaron.']])+ '<a href="practicas/01_gobierno/README.md">Diccionario y atribuciones</a>');
  const cluster=()=>`<p>Spark standalone distribuyó tareas desde un master a ${cl.activos_con_tarea_antes.length} workers. Tras perder uno con tareas activas, quedó ${cl.activos_despues.length} ejecutor activo y coincidieron ${n(cl.grupos_iguales_a_pandas)} totales línea–semana con pandas.</p><p>El laboratorio controla recursos y discos propios. La nube permite aprovisionar workers y almacenamiento por demanda. El ensayo usa un solo host: el master y el volumen compartido son puntos únicos de fallo.</p><a href="${cl.workflow}">Ejecución de CI</a>`;
  html('cluster',cluster);
  html('ingesta',()=>`<p>CKAN identifica el recurso y su licencia. El ETL calcula SHA-256 y publica un corte Parquet. El RDD transforma cada registro en una clave (domingo, línea); reduceByKey suma viajes y cuenta días completos.</p>${t(['Comparación con descarga oficial','Resultado'],[['Claves compartidas',n(c.comparacion_cortes.claves_compartidas)],['Literales distintos',n(c.comparacion_cortes.literales_afluencia_distintos_en_claves_compartidas)],['SHA-256 de la descarga','<code>'+c.comparacion_cortes.sha256_descarga+'</code>']])}`);
  function bench(){
    const sel=document.getElementById('escalaBench');
    const filas=c.medianas.filter(r=>!sel||r.escala===Number(sel.value));
    html('benchmark',()=>cifrasBench(E,filas)+`<p>1× es el corte real. 10× y 100× son réplicas sintéticas. pandas/CSV fue el más rápido en las tres escalas de esta consulta, incluyendo el arranque del motor. Cada mediana reúne tres procesos nuevos.</p><p>${hardware.cpu} · ${hardware.logicos_visibles} CPU lógicas · ${n(hardware.ram_sistema_bytes)} bytes RAM · Python ${hardware.python} · ${hardware.java} · ${Object.entries(hardware.versiones).map(([k,v])=>k+' '+v).join(' · ')} · Spark ${hardware.modo_spark}.</p>`);
  }
  const escala=document.getElementById('escalaBench');
  if(escala){escala.innerHTML=[...new Set(c.medianas.map(r=>r.escala))].map(v=>`<option value="${v}">${v}×</option>`).join('');escala.onchange=bench;}
  bench();
  html('bayes',()=>{
    const b=c.bayes_coef.find(r=>r.parametro==='viajes_millones'&&r.bloque==='prueba');
    return `<p>Por millón de viajes previos, la media posterior es ${n(b.media,2)} casos, con intervalo creíble de 95 % [${n(b.creible_inf,2)}, ${n(b.creible_sup,2)}]. El intervalo cruza cero. El MAE bayesiano en prueba es ${n(c.h1_bayes.find(r=>r.bloque==='prueba').mae,2)} casos frente a ${n(E.metricas(E.datos.modelo.prueba,'persistencia').mae,2)} de persistencia. ${lecturaH1(c)}</p>`+bandaH1(E,h1Filas(E));
  });
  html('alertas',()=>{const nb=c.h2.find(r=>r.bloque==='prueba' && r.modelo==='Naive Bayes');return t(['Modelo','F1 alza','AP','VP','FP','FN','VN'],c.h2.filter(r=>r.bloque==='prueba').map(r=>[r.modelo,n(r.f1,3),n(r.ap,3),r.tp,r.fp,r.fn,r.tn]))+t(['Naive Bayes · observado','Pronóstico sin alza','Pronóstico de alza'],[['Sin alza',nb.tn,nb.fp],['Alza',nb.fn,nb.tp]])+'<p>Repetir la dirección anterior gana por F1. La matriz de confusión muestra cuántas falsas alarmas acompañan los aciertos. AP mide la ordenación de probabilidades a través de los umbrales.</p>';});
  html('demanda',()=>{const a=c.mayores_errores[0];return t(['Referencia o modelo','MAE (viajes)','WAPE (%)'],c.h3.filter(r=>r.bloque==='prueba').map(r=>[({r1:'Día anterior',r7:'Mismo día de la semana anterior',ridge:'Ridge'})[r.modelo],n(r.mae,2),n(100*r.wape,2)]))+`<p>El percentil 90 del entrenamiento por línea y día ordena el exceso previsto. Se prioriza una revisión por día: ${c.regla.dias_alerta} de ${c.regla.dias_prueba} días tuvieron señal. Esta frecuencia discrimina poco los días excepcionales.</p><p>Mayor error: ${a.fecha}, L${a.linea_id}. Se previeron ${n(a.r7)} viajes y se observaron ${n(a.real)}.</p>`;});
  html('lenguaje',()=>t(['Dominio reservado','Macro-F1'],c.sentimiento.evaluacion.map(r=>[r.dominio_prueba,n(r.macro_f1,3)]))+'<p>Corpus UCI en inglés de reseñas de productos, cine y restaurantes, ajeno al Metrobús. Método: limpieza, deduplicación, TF-IDF con unigramas y bigramas y Multinomial Naive Bayes entrenado en dos dominios y evaluado en el tercero.</p><h3>LLM experimental · borrador rechazado</h3><blockquote>'+c.primer_borrador_llm.texto_generado+'</blockquote><h3>Redacción verificada con gramática</h3><blockquote>'+c.resumen_llm.texto_generado+'</blockquote>');
  html('indicadores-deck',()=>t(['Indicador','Fórmula','Valor de red'],etiquetasKPI.map(([label,f,key,d])=>[label,f,n(c.kpis[key],d)]))+'<a class="button primary" href="dashboard.html">Explorar los indicadores</a>');
  const nombreFase=['Preparación del entorno y EDA','Parquet, DuckDB y benchmark','Spark, MapReduce y clúster','Modelos predictivos y analítica','KPIs, tablero y narrativa controlada','Reproducción integral y entrega'];
  const fases=()=>t(['Fase','Pasos ejecutados','Resultado'],c.fases.map(r=>[r.fase+' · '+(nombreFase[r.fase-1]||''),r.pasos.length,r.completa?'Completa':'Incompleta']));
  const tarjeta=(valor,etiqueta)=>`<div class="metric"><strong>${valor}</strong><span>${etiqueta}</span></div>`;
  html('estado',()=>cluster()+fases()+'<p>'+c.pruebas+' pruebas en el clon certificado.</p>');
  html('reproducir',()=>{const u=c.fases.at(-1);return '<div class="cards" style="grid-template-columns:repeat(auto-fit,minmax(11rem,1fr))">'+tarjeta(n(u.pasos.length),'pasos de la ejecución final')+tarjeta(n(c.pruebas),'pruebas aprobadas en la certificación')+tarjeta(n(E.suma(u.pasos.map(x=>x.segundos)),1)+' s','tiempo de verificación final')+'</div><pre>python -m pip install -r requirements.txt\npython -m src.cuadernos metrobus_covid.ipynb\npython -m pytest -q\npython -m src.verificar --fase 6</pre>'+fases()+`<p>La certificación original registró ${c.pruebas} pruebas. La bitácora conserva el primer fallo del worker y la repetición exitosa.</p><a href="docs/verificacion.md">Bitácora</a> · <a href="${cl.workflow}">CI con Docker</a>`;});

  html('objetivo',()=>{
    const viajesTot=E.suma(E.datos.semanas.map(E.total)), casosTot=E.suma(E.datos.semanas.map(s=>s.casos));
    return '<p>Analizar la afluencia de las siete líneas del Metrobús y comprobar si la movilidad ayuda a anticipar los casos confirmados de COVID-19, sobre una infraestructura de datos reproducible que permita comparar tecnologías de Big Data.</p>'+
    t(['Problema','Pregunta','Tipo','Se compara con'],[
      ['H1 · Pronóstico sanitario','¿La afluencia de la semana anterior mejora la predicción de los casos de la siguiente semana?','Regresión semanal','Persistencia, OLS y regresión bayesiana'],
      ['H2 · Alza de casos','¿Se puede anticipar si los casos aumentarán la semana siguiente?','Clasificación binaria','Clase mayoritaria y dirección previa; Gaussian Naive Bayes'],
      ['H3 · Demanda por línea','¿Cuántos viajes tendrá cada línea el día siguiente?','Regresión diaria','Día anterior, misma semana anterior y Ridge']])+
    '<div class="cards" style="grid-template-columns:repeat(auto-fit,minmax(11rem,1fr))">'+tarjeta(n(p.filas_movilidad),'registros de movilidad, 2005–2026')+tarjeta(n(p.filas_salud),'registros sanitarios diarios')+tarjeta(n(viajesTot),'viajes en las semanas del estudio')+tarjeta(n(casosTot),'casos confirmados analizados')+'</div>'+
    `<p>Fuentes: datos abiertos de afluencia diaria del Metrobús (portal de datos abiertos de la CDMX) y casos confirmados de MexiCOVID19. El estudio va del ${E.fecha(E.datos.inventario.inicioVentana)} al ${E.fecha(E.datos.inventario.finVentana)}; con semanas completas quedan ${n(E.datos.semanas.length)} observaciones semanales. Un extractor con la API CKAN permite incorporar cortes nuevos del portal.</p>`;
  });
  html('practicas',()=>{
    const r=(carpeta,nombre,actividad)=>[`<a href="practicas/${carpeta}/README.md">${nombre}</a>`,actividad];
    return t(['Práctica','Actividad realizada'],[
      r('01_gobierno','01 · Gobierno de datos','Calidad, ética, licencias, procedencia y diccionario de datos.'),
      r('02_principios','02 · Principios de Big Data','Exploración, estructura, distribuciones y cuatro V.'),
      r('03_cluster_nube','03 · Clúster y nube','Docker, Spark, trabajadores y tolerancia a fallos.'),
      r('04_ingesta_mapreduce','04 · Ingesta y MapReduce','API CKAN, ETL, Parquet y procesamiento distribuido.'),
      r('05_bayesiano','05 · Análisis bayesiano','Regresión bayesiana, incertidumbre y Gaussian Naive Bayes.'),
      r('06_sentimiento','06 · Análisis de sentimiento','PLN, TF-IDF y Multinomial Naive Bayes.'),
      r('07_analitica_empresarial','07 · Analítica empresarial','Analítica descriptiva, diagnóstica, predictiva, prescriptiva y cognitiva.'),
      r('08_narrativa_kpis','08 · Narrativa y KPIs','Inteligencia de negocios, indicadores y dashboards.'),
      r('09_motor_unificado','09 · Motor unificado','Jupyter Notebook, Spark SQL y conciliación de resultados.'),
      r('10_benchmark','10 · Benchmark','Comparación de motores, memoria, tiempo y almacenamiento.')]);
  });
  html('almacenamiento',()=>{
    const esc=Math.max(...c.medianas.map(m=>m.escala)), g=c.medianas.filter(m=>m.escala===esc);
    const csv=g.find(m=>m.motor==='pandas').disco_bytes, pq=g.find(m=>m.motor==='duckdb').disco_bytes;
    const mb=b=>n(b/1e6,2)+' MB', barra=(nombre,b)=>`<div class="bar-row"><span>${nombre}</span><div class="bar-track"><span class="bar-fill" style="width:${100*b/csv}%"></span></div><strong>${mb(b)}</strong></div>`;
    return `<p>Los CSV originales se convirtieron a Apache Parquet con compresión Zstandard. El lago reúne las tablas de movilidad, salud y agregaciones semanales, y conserva el literal original de la afluencia.</p>`+
    `<h3>Almacenamiento con ${n(p.filas_movilidad*esc)} registros (${esc}× sintético)</h3>`+barra('CSV',csv)+barra('Parquet',pq)+
    `<p>Parquet ocupó ${n(100*(1-pq/csv),1)} % menos que el CSV proyectado con las mismas columnas. DuckDB consulta los Parquet con SQL sin servidor propio: selección, filtros, agrupación, integración de fuentes y agregación temporal. Spark SQL, DataFrames y RDD procesan las mismas tablas y un notebook comprueba que los resultados coinciden con pandas.</p>`;
  });
  html('analitica',()=>`<p>Se desarrollaron los cinco tipos de analítica del programa.</p>`+t(['Tipo','Aplicación desarrollada'],[
    ['Descriptiva','Tendencias, distribuciones y comportamiento histórico.'],
    ['Diagnóstica','Correlaciones, análisis de errores y diferencias entre líneas.'],
    ['Predictiva','Pronósticos sanitarios y de demanda mediante H1, H2 y H3.'],
    ['Prescriptiva','Reglas que recomiendan revisar posibles refuerzos del servicio.'],
    ['Cognitiva','Generación experimental de explicaciones con un modelo de lenguaje.']])+
    `<p>La regla prescriptiva usa los pronósticos de demanda y los percentiles del entrenamiento. Recomendó revisión en ${n(c.regla.dias_alerta)} de ${n(c.regla.dias_prueba)} días de prueba, con un máximo de una línea por día. No es una optimización de flota: faltan capacidad de unidades, ocupación, frecuencia de servicio y costos operativos.</p>`);
  html('conclusion',()=>`<h3>Perspectiva sanitaria</h3><p>La afluencia del Metrobús no aportó evidencia suficientemente consistente para mejorar los pronósticos de COVID-19 en todos los periodos evaluados.</p>`+
    `<h3>Perspectiva operativa</h3><p>Los patrones temporales permitieron anticipar la demanda diaria con modelos relativamente sencillos.</p>`+
    `<h3>Perspectiva computacional</h3><p>Los resultados coincidieron entre motores, el almacenamiento columnar redujo el espacio, se midieron escalas de millones de registros sintéticos y el clúster se recuperó de la pérdida de un worker.</p>`+
    `<p>En conjunto, dos fuentes abiertas se transformaron en una solución reproducible de procesamiento, análisis y visualización.</p>`);
  html('tecnologias',()=>[
    ['Análisis y modelos','Python, pandas, NumPy, Matplotlib, scikit-learn','procesamiento, estadística, regresión, clasificación y evaluación.'],
    ['Procesamiento distribuido','Apache Spark, PySpark, Spark SQL, Java','MapReduce con RDD, DataFrames, consultas y entorno de ejecución de Spark.'],
    ['Almacenamiento y consulta','Apache Parquet, Zstandard, DuckDB','almacenamiento columnar comprimido y consultas SQL analíticas.'],
    ['Infraestructura y datos','Docker, Docker Compose, API CKAN, Git y GitHub','clúster, adquisición de datos abiertos y control de versiones.'],
    ['Presentación y pruebas','Jupyter, Streamlit, HTML, CSS y JavaScript, Pytest','notebooks, tableros, presentación interactiva y pruebas automatizadas.'],
    ['IA generativa','Qwen','generación experimental de narrativa a partir de resultados.']
  ].map(([cat,tec,uso])=>`<h3>${cat}</h3><p><strong>${tec}</strong> · ${uso}</p>`).join(''));
  html('calidad-dash',()=>`<p>Histórico completo · ${n(p.nulos)} faltantes, ${n(p.fracciones)} fracciones en L4 y ${p.duplicados} claves duplicadas.</p>`+t(['Línea','Faltantes','Fracciones','Primer dato'],c.perfil_lineas.map(r=>[r.linea,n(r.nulas),r.fracciones,r.primer_dato])));
}


function dashboardCurso(E,semanas,columna) {
  const c=E.datos.curso, n=E.numero, t=E.tabla, desde=E.desplazar(semanas[0].fin,-6), hasta=semanas.at(-1).fin;
  const enPeriodo=r=>r.fecha>=desde&&r.fecha<=hasta, enLinea=r=>columna===1||r.linea_id===columna-1;
  const dias=c.demanda.filter(r=>enPeriodo(r)&&enLinea(r));
  const reglas=c.refuerzos.filter(r=>enPeriodo(r)&&enLinea(r)), senales=reglas.filter(r=>r.revisar_refuerzo);
  const viajes=semanas.map(s=>columna===1?E.total(s):s.lineas[columna-2]), casos=semanas.map(s=>s.casos);
  const k={semanas:semanas.length,viajes:E.suma(viajes),casos_cdmx:E.suma(casos),participacion_pct:100*E.suma(viajes)/E.suma(semanas.map(E.total)),pearson:E.correlacion(viajes,casos),mae_h3:E.media(reglas.map(r=>Math.abs(r.prediccion-r.real))),dias_refuerzo:reglas.length?senales.length:null};
  document.getElementById('indicadores').innerHTML=etiquetasKPI.map(([label,f,key,d])=>`<div class="metric"><strong>${k[key]===null?'Sin dato':n(k[key],d)}</strong><span>${label}</span></div>`).join('');
  const area=id=>document.querySelector('[data-vista="'+id+'"]');
  const h=h1Filas(E).filter(enPeriodo), pred=area('predicciones');
  pred.innerHTML='<h3>H1 · Casos de toda la ciudad</h3>'+bandaH1(E,h);
  function paginar(parent,headers,rows,title){
    const box=document.createElement('div');parent.append(box);
    if(!rows.length){box.textContent='Sin dato en este intervalo de prueba.';return;}
    let start=0;
    function render(){
      box.innerHTML=t(headers,rows.slice(start,start+8),title)+`<div class="controls-inline"><button class="action" data-prev>Anterior</button><span>${start+1}–${Math.min(start+8,rows.length)} de ${rows.length}</span><button class="action" data-next>Siguiente</button><button class="action" data-csv>CSV completo</button></div>`;
      box.querySelector('table').dataset.paginada='1';
      const prev=box.querySelector('[data-prev]'),next=box.querySelector('[data-next]');
      prev.disabled=!start;next.disabled=start+8>=rows.length;
      prev.onclick=()=>{start-=8;render();box.querySelector('[data-prev]:not(:disabled),[data-next]').focus();};
      next.onclick=()=>{start+=8;render();box.querySelector('[data-next]:not(:disabled),[data-prev]').focus();};
      box.querySelector('[data-csv]').onclick=()=>descargarFilas(title,[headers,...rows]);
    }
    render();
  }
  paginar(pred,['Cierre','Real','Persistencia','OLS','Bayes','Límite inferior','Límite superior'],h.map(r=>[r.fecha,r.real,r.persistencia,n(r.completo,2),n(r.media,2),n(r.pred_inf,2),n(r.pred_sup,2)]),'Casos semanales');
  pred.insertAdjacentHTML('beforeend','<h3>H3 · Demanda diaria del ámbito seleccionado</h3>');
  if(dias.length){
    const agrupados=new Map();
    for(const r of dias){const par=agrupados.get(r.fecha)||[0,0];par[0]+=r.real;par[1]+=r.r7;agrupados.set(r.fecha,par);}
    pred.insertAdjacentHTML('beforeend',E.lineaTemporal([...agrupados.keys()],[{valores:[...agrupados.values()].map(a=>a[0]),color:E.colorViajes},{valores:[...agrupados.values()].map(a=>a[1]),color:E.colorCasos,discontinua:true}],'Demanda observada y pronóstico semanal')+'<p>Verde: viajes observados. Naranja discontinuo: mismo día de la semana anterior.</p>');
  }
  paginar(pred,['Fecha','Línea','Observado','Día anterior','Semana anterior','Ridge'],dias.map(r=>[r.fecha,r.linea_id,r.real,r.r1,r.r7,n(r.ridge,2)]),'Demanda por fecha y línea');
  const refs=area('refuerzos');refs.innerHTML='<p>Línea priorizada por exceso sobre el percentil 90 del entrenamiento. El real se conoce después.</p>';
  if(reglas.length&&!senales.length)refs.insertAdjacentHTML('beforeend','<p>Ninguna línea seleccionada para revisión en este filtro.</p>');
  else paginar(refs,['Fecha','Línea','Pronóstico','Umbral','Real posterior'],senales.map(r=>[r.fecha,r.linea_id,r.prediccion,n(r.p90_entrenamiento,2),r.real]),'Revisiones sugeridas');
  const err=area('errores');err.innerHTML='';
  const diasES=['Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo'];
  for(const key of ['linea_id','dia']){
    const grupos=new Map();
    for(const r of dias){const a=grupos.get(r[key])||[0,0,0];a[0]++;a[1]+=r.real;a[2]+=Math.abs(r.r7-r.real);grupos.set(r[key],a);}
    const label=key==='dia'?'Día de semana':'Línea';
    paginar(err,[label,'Observaciones','MAE','WAPE (%)'],[...grupos].sort((a,b)=>a[0]-b[0]).map(([v,[num,real,abs]])=>[key==='dia'?diasES[v]:v,num,n(abs/num,2),n(100*abs/real,2)]),'Errores por '+label);
  }
  const peores=[...dias].sort((a,b)=>Math.abs(b.r7-b.real)-Math.abs(a.r7-a.real)).slice(0,5);
  paginar(err,['Fecha','Línea','Real','Pronóstico','Error absoluto'],peores.map(r=>[r.fecha,r.linea_id,r.real,r.r7,Math.abs(r.r7-r.real)]),'Mayores errores del periodo');
}
function descargarFilas(nombre, filas) {
  const csv=filas.map(row=>row.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',')).join('\r\n');
  const url=URL.createObjectURL(new Blob(['\uFEFF',csv],{type:'text/csv;charset=utf-8'}));
  const a=document.createElement('a');a.href=url;a.download=nombre+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
function descargasTablas(){
  function enlazar(){
    document.querySelectorAll('table:not([data-paginada]):not([data-exportada])').forEach(table=>{
      table.dataset.exportada='1';
      const button=document.createElement('button');button.className='action csv-tabla';button.textContent='Descargar tabla CSV';
      table.after(button);button.onclick=()=>descargarFilas(table.caption?.textContent||table.closest('section')?.id||'tabla',[...table.rows].map(row=>[...row.cells].map(cell=>cell.innerText)));
    });
  }
  enlazar();new MutationObserver(enlazar).observe(document.querySelector('main'),{childList:true,subtree:true});
}

