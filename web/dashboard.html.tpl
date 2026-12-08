<!doctype html>
<html lang="es-MX">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="theme-color" content="#103c3d">
  <title>Dashboard · Metrobús y COVID-19</title>
  <style>
@@ESTILO@@
  </style>
</head>
<body>
<noscript><p class="note">Activa JavaScript en el navegador para visualizar los datos y utilizar los filtros.</p></noscript>
<a class="skip" href="#contenido">Saltar al contenido</a>
<header class="mast"><div class="wrap mast-inner"><a class="brand" href="presentacion.html">Metrobús CDMX <small>Movilidad y salud</small></a><a class="button" href="presentacion.html">Volver a la presentación</a></div></header>
<aside class="aviso">Volumen real pequeño · Asociación observacional sin interpretación causal · Casos de toda la CDMX</aside><main class="wrap" tabindex="-1" id="contenido">
  <header class="dash-head"><div class="kicker">Ciudad de México · 2020–2021</div><h1>Dashboard de movilidad y salud</h1><p class="lead">Explora los viajes de la red o de una línea y compáralos con los casos registrados en unidades médicas de toda la ciudad.</p>
  <nav class="section-nav" aria-label="Secciones del dashboard"><a href="#tendencias">Series</a><a href="#matriz">Matriz de correlación</a><a href="#dispersion">Desfases</a><a href="#datos">Datos semanales</a><a href="#predicciones">Pronósticos de casos y demanda</a><a href="#refuerzos">Refuerzos diarios</a><a href="#errores">Errores de demanda</a><a href="#calidad-dash">Calidad del histórico</a><a href="#benchmark">Benchmark por escala</a><a href="#estado">Clúster y pruebas</a></nav></header>
  <section class="panel" aria-label="Filtros del dashboard"><div class="filter-grid">
    <label class="control">Desde el domingo<select id="desde"></select></label><label class="control">Hasta el domingo<select id="hasta"></select></label>
    <label class="control">Afluencia de<select id="linea"></select></label><button class="action" type="button" id="restablecer">Restablecer</button></div>
    <p id="rango" class="help" aria-live="polite"></p>
  </section>
  <div id="indicadores" class="cards"></div>
  <section id="tendencias" class="panel dash-block"><div class="block-head"><h2>Series semanales</h2></div>
    <div class="plots"><figure><h3 id="nomVia"></h3><div id="plotVia"></div></figure><figure><h3>Casos confirmados en CDMX</h3><div id="plotCas"></div></figure></div>
    <label for="semDash" class="scrub">Inspeccionar una semana del intervalo<input id="semDash" type="range" value="0" min="0" step="1"></label><output id="valorDash" for="semDash" class="lectura"></output>
  </section>
  <section id="matriz" class="panel dash-block"><div class="block-head"><h2>Matriz de correlación</h2>
    <div class="controls-inline"><label class="control">Escala de asociación<select id="escala"><option value="nivel">Totales semanales</option><option value="cambio">Cambios semanales</option></select></label>
    <label class="control">Coeficiente<select id="metodo"><option value="pearson">Pearson</option><option value="spearman">Spearman</option></select></label></div></div>
    <div class="grid wide"><div><div class="heat-scroll" id="heatDash"></div><div class="heatkey" aria-label="Escala de correlación">−1 <i></i> 0 <i></i> +1</div></div>
    <div><h3>Leer una celda</h3><p id="celdaDash" class="lectura" aria-live="polite"></p><p>La matriz compara todas las líneas, la red y los casos en la misma semana del intervalo. Selecciona una celda o muévete con las flechas.</p><p id="queMetodo" class="help"></p><p class="help">Los totales de red incluyen las líneas. Los casos siempre tienen cobertura de ciudad. Los controles de escala y método también actualizan la dispersión.</p></div></div>
  </section>
  <section id="dispersion" class="panel dash-block"><div class="block-head"><h2>Viajes y casos posteriores</h2>
    <label class="control">Casos medidos<select id="desfase"><option value="0">La misma semana</option><option value="1">Una semana después</option><option value="2">Dos semanas después</option><option value="3">Tres semanas después</option></select></label></div>
    <div class="grid wide"><div id="plotPares"></div><div><h3 id="nomPares">Pares semanales</h3><p id="rPares" class="lectura" aria-live="polite"></p><p id="notaPares"></p>
    <details id="detallePares"><summary>Consultar pares de la dispersión</summary><div id="filasPares"></div></details></div></div>
  </section>
  <section id="datos" class="panel dash-block"><div class="block-head"><h2>Datos del intervalo</h2><button type="button" class="action" id="descargar">Descargar CSV del intervalo</button></div>
    <div id="resumenDash"></div><details><summary>Ver registros por semana</summary><div id="tablaDash"></div></details><p class="help">La tabla y la descarga contienen totales de viajes del ámbito elegido y casos de la CDMX para cada semana completa seleccionada.</p></section>
  <section class="panel dash-block" id="predicciones"><h2>Pronósticos de casos y demanda</h2><div data-vista="predicciones"></div></section><section class="panel dash-block" id="refuerzos"><h2>Refuerzos diarios</h2><div data-vista="refuerzos"></div></section><section class="panel dash-block" id="errores"><h2>Errores de demanda</h2><div data-vista="errores"></div></section><section class="panel dash-block" id="calidad-dash"><h2>Calidad del histórico</h2><div data-vista="calidad-dash"></div></section><section class="panel dash-block" id="benchmark"><h2>Benchmark por escala</h2><label>Escala <select id="escalaBench"></select></label><div data-vista="benchmark"></div></section><section class="panel dash-block" id="estado"><h2>Clúster y pruebas</h2><div data-vista="estado"></div></section><footer class="nav-foot"><a href="presentacion.html#pronostico">Ver el modelo de regresión</a><a href="presentacion.html#cobertura">Consultar cobertura y conteos</a></footer>
</main>
<script type="application/json" id="datos-estudio">
@@DATOS@@
</script>
<script>
'use strict';
@@MOTOR@@
function iniciarDashboard(E) {
  const $ = id => document.getElementById(id);
  const {datos, numero:n, fecha, suma, total, media, cuantiles, tabla, lineaTemporal} = E;
  const semanas = datos.semanas, ult = semanas.length-1, estado = {i:0,j:1};
  let seleccion = [], niveles = [], serieAsociacion = [], columna = 1;
  const opciones = semanas.map((s,i) => `<option value="${i}">${fecha(s.fin)}</option>`).join('');
  $('desde').innerHTML = opciones; $('hasta').innerHTML = opciones; $('hasta').value = String(ult);
  $('linea').innerHTML = E.nombre.slice(1).map((t,i)=>`<option value="${i+1}">${t}</option>`).join('');
  function actualizarSeries() {
    const i = Number($('semDash').value), fechas = seleccion.map(s => s.fin);
    const viajes = niveles.map(r=>r.valores[columna]), casos = seleccion.map(s=>s.casos);
    $('nomVia').textContent = `Viajes · ${E.nombre[columna]}`;
    $('plotVia').innerHTML = lineaTemporal(fechas,[{valores:viajes,color:E.colorViajes}],$('nomVia').textContent,i);
    $('plotCas').innerHTML = lineaTemporal(fechas,[{valores:casos,color:E.colorCasos}],'Casos semanales en la CDMX',i);
    $('valorDash').textContent = `${fecha(fechas[i])} · ${n(viajes[i])} viajes (${E.nombre[columna]}) · ${n(casos[i])} casos (CDMX).`;
  }
  function actualizarPares() {
    const k = Number($('desfase').value), metodo = $('metodo').value, cambio = $('escala').value === 'cambio';
    const puntos = E.pares(serieAsociacion,columna,0,k);
    const r = E.correlacion(puntos.map(p=>p.x),puntos.map(p=>p.y),metodo);
    const x = (cambio ? 'Cambio de viajes' : 'Viajes') + ` · ${E.nombre[columna]}`;
    const y = (cambio ? 'Cambio de casos' : 'Casos') + ' · CDMX';
    $('plotPares').innerHTML = E.dispersion(puntos,x,y);
    const simbolo = metodo === 'pearson' ? 'r de Pearson' : 'ρ de Spearman';
    $('rPares').textContent = `${simbolo} = ${n(r,3)} · ${n(puntos.length)} pares`;
    $('notaPares').textContent = `${k ? `Cada punto compara los viajes con los casos de ${k} semana${k>1?'s':''} después.` : 'Cada punto compara viajes y casos de la misma semana.'} ${cambio ? 'Cada cambio resta la semana anterior. ' : ''}Todas las fechas de cada par deben quedar dentro del intervalo.${r === null ? ' Se necesitan al menos tres pares y variación en las dos series para estimar el coeficiente.' : ''}`;
    $('filasPares').innerHTML = puntos.length ? tabla(['Cierre viajes', x, 'Cierre casos', y],puntos.map(p=>[fecha(p.origen),n(p.x),fecha(p.fin),n(p.y)])) : '<p class="vacio">Sin pares en este intervalo.</p>';
  }
  function actualizarAsociacion() {
    const metodo = $('metodo').value;
    serieAsociacion = E.filas(seleccion,$('escala').value);
    E.resumenMatriz($('heatDash'),$('celdaDash'),serieAsociacion,metodo,estado);
    $('queMetodo').textContent = metodo === 'pearson'
      ? 'Pearson mide asociación lineal. Un valor cercano a cero puede coexistir con relaciones no lineales o con diferencias entre periodos.'
      : 'Spearman correlaciona los rangos y promedia los empates. Mide si valores mayores de una variable suelen acompañar valores mayores o menores de otra.';
    actualizarPares();
  }
  function actualizarFiltro(origen) {
    let inicio = Number($('desde').value), fin = Number($('hasta').value);
    if (inicio > fin) {
      if (origen === 'hasta') inicio = fin; else fin = inicio;
      $('desde').value = String(inicio); $('hasta').value = String(fin);
    }
    const anterior = seleccion[Number($('semDash').value)]?.fin;
    seleccion = semanas.slice(inicio,fin+1);
    niveles = E.filas(seleccion); columna = Number($('linea').value);
    if (origen === 'linea') { estado.i = 0; estado.j = columna; }
    const indice = seleccion.findIndex(s=>s.fin === anterior);
    $('semDash').max = String(seleccion.length-1); $('semDash').value = String(Math.max(0,indice));
    $('semDash').disabled = seleccion.length === 1;
    $('rango').textContent = `Del lunes ${fecha(E.desplazar(seleccion[0].fin,-6))} al domingo ${fecha(seleccion.at(-1).fin)}. Los filtros usan semanas completas.`;
    const viajes = niveles.map(r=>r.valores[columna]), casos = seleccion.map(s=>s.casos);
    const kpi = (v,t)=>`<div class="metric"><strong>${v}</strong><span>${t}</span></div>`;
    $('indicadores').innerHTML = kpi(n(seleccion.length),'semanas seleccionadas') + kpi(n(suma(viajes)),`viajes · ${E.nombre[columna]}`) + kpi(n(suma(casos)),'casos · CDMX');
    $('resumenDash').innerHTML = tabla(['Variable','Mínimo','Mediana','Media','Máximo'], [[`Viajes · ${E.nombre[columna]}`,viajes],['Casos · CDMX',casos]].map(([titulo,serie])=>[titulo,n(Math.min(...serie)),n(cuantiles(serie,.5),1),n(media(serie),1),n(Math.max(...serie))]));
    $('tablaDash').innerHTML = tabla(['Domingo de cierre',`Viajes · ${E.nombre[columna]}`,'Casos · CDMX'],seleccion.map((s,i)=>[fecha(s.fin),n(viajes[i]),n(s.casos)]));
    actualizarSeries(); actualizarAsociacion();
    dashboardCurso(E,seleccion,columna);
  }
  for (const id of ['desde','hasta','linea']) $(id).addEventListener('change',()=>actualizarFiltro(id));
  for (const id of ['escala','metodo']) $(id).addEventListener('change',actualizarAsociacion);
  $('desfase').addEventListener('change',actualizarPares);
  $('semDash').addEventListener('input',actualizarSeries);
  $('restablecer').addEventListener('click',()=>{
    $('desde').value = '0'; $('hasta').value = String(ult); $('linea').value = '1';
    $('escala').value = 'nivel'; $('metodo').value = 'pearson'; $('desfase').value = '0';
    seleccion=[]; actualizarFiltro('linea');
  });
  $('descargar').addEventListener('click',()=>{
    const csv = ['domingo_cierre,ambito,viajes,casos_cdmx',...niveles.map(r=>[r.fin,E.nombre[columna],r.valores[columna],r.valores[0]].join(','))].join('\r\n');
    const url = URL.createObjectURL(new Blob(['\uFEFF',csv,'\r\n'],{type:'text/csv;charset=utf-8'}));
    const a = document.createElement('a'); a.href = url;
    a.download = `metrobus_${columna===1?'red':'L'+(columna-1)}_${seleccion[0].fin}_${seleccion.at(-1).fin}.csv`;
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(url),1000);
  });
  dibujarCurso(E);
  actualizarFiltro('inicio');
}

iniciarDashboard(crearEstudio(JSON.parse(document.getElementById('datos-estudio').textContent)));
descargasTablas();
</script>
</body>
</html>
