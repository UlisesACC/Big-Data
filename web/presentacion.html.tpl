<!doctype html>
<html lang="es-MX">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="theme-color" content="#103c3d">
  <title>Presentación · Metrobús y COVID-19</title>
  <style>
@@ESTILO@@
  </style>
</head>
<body>
<noscript><p class="note">Activa JavaScript en el navegador para visualizar los datos y utilizar los filtros.</p></noscript>
<a class="skip" href="#contenido">Saltar al contenido</a>
<header class="mast"><div class="wrap mast-inner">
  <a class="brand" href="#inicio">Metrobús CDMX <small>Movilidad y salud</small></a>
  <div class="mast-actions"><label for="indice" class="sr">Ir a sección de la presentación</label><select id="indice"></select><a class="button primary" href="dashboard.html">Abrir dashboard</a></div>
</div></header>
<main id="contenido" tabindex="-1" class="wrap">
  <section class="slide" id="inicio" data-nombre="Portada">
    <div class="cover"><div><div class="kicker">ESCOM-IPN · Big Data · 7.º semestre · CDMX 2020–2021</div><h1>Metrobús<br>y COVID-19</h1>
      <p>¿Las semanas con más viajes coincidieron con más casos confirmados atendidos en la ciudad?</p>
      <div class="controls-inline"><a class="button primary" href="#cobertura">Ver el análisis</a><a class="button" href="dashboard.html">Explorar el dashboard</a></div></div>
      <figure class="cover-plot"><h3>Casos confirmados por semana</h3><div id="heroPlot"></div><figcaption id="heroPie"></figcaption></figure>
    </div>
    <div id="heroCards" class="cards"></div>
  </section>
<section class="slide" id="objetivo" data-nombre="Objetivo y problemas H1–H3"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>Objetivo y problemas H1–H3</h2></header><div class="panel evidencia" data-vista="objetivo"></div></section>
<section class="slide" id="programa" data-nombre="Mapa del programa"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>Mapa del programa</h2></header><div class="panel evidencia" data-vista="programa"></div></section>
<section class="slide" id="practicas" data-nombre="Diez prácticas del programa"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>Diez prácticas del programa</h2></header><div class="panel evidencia" data-vista="practicas"></div></section>
<section class="slide" id="arquitectura" data-nombre="Arquitectura y linaje"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>Arquitectura y linaje</h2></header><div class="panel evidencia" data-vista="arquitectura"></div></section>
<section class="slide" id="principios" data-nombre="Cuatro V del corte"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>Cuatro V del corte</h2></header><div class="panel evidencia" data-vista="principios"></div></section>
<section class="slide" id="gobierno" data-nombre="Gobierno y ética"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>Gobierno y ética</h2></header><div class="panel evidencia" data-vista="gobierno"></div></section>
<section class="slide" id="cluster" data-nombre="Clúster y tolerancia a fallos"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>Clúster y tolerancia a fallos</h2></header><div class="panel evidencia" data-vista="cluster"></div></section>
<section class="slide" id="ingesta" data-nombre="Ingesta y MapReduce"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>Ingesta y MapReduce</h2></header><div class="panel evidencia" data-vista="ingesta"></div></section>
<section class="slide" id="almacenamiento" data-nombre="Parquet y consultas SQL"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>Parquet y consultas SQL</h2></header><div class="panel evidencia" data-vista="almacenamiento"></div></section>
<section class="slide" id="benchmark" data-nombre="Rendimiento de tres motores"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>Rendimiento de tres motores</h2></header><div class="panel evidencia" data-vista="benchmark"></div></section>
  <section class="slide" id="cobertura" data-nombre="Cobertura">
    <header class="slide-head"><div class="kicker">Cobertura</div><h2>¿Cuántos datos entran al estudio?</h2><p class="lead">Una fila de movilidad representa una línea en un día. Una fila sanitaria reúne los casos de toda la ciudad en ese día.</p></header>
    <div class="grid wide"><article class="panel"><h3>De las fuentes al modelo</h3><div id="conteos"></div></article>
      <article class="panel"><h3>Calidad de los registros</h3><div id="calidad"></div><div class="note" id="semanaParcial"></div></article></div>
  </section>
  <section class="slide" id="evolucion" data-nombre="Evolución semanal">
    <header class="slide-head"><div class="kicker">Evolución semanal</div><h2>Los viajes y las olas de casos</h2><p class="lead">Las gráficas comparten el calendario. Cada eje vertical conserva las unidades de su serie.</p></header>
    <div class="plots"><figure class="panel"><h3>Viajes en la red</h3><div id="grafVia"></div></figure><figure class="panel"><h3>Casos confirmados en CDMX</h3><div id="grafCas"></div></figure></div>
    <div class="panel dash-block"><label class="scrub" for="semDeck">Inspeccionar una semana<input id="semDeck" type="range" min="0" value="0" step="1"></label><output id="valorDeck" class="lectura" for="semDeck"></output><p id="picos" class="note"></p></div>
<div id="lineas"></div>
    <header class="slide-head"><div class="kicker">Distribución de la afluencia</div><h2>¿Qué líneas concentraron los viajes?</h2><p class="lead">La participación usa los viajes de cada línea como numerador y el total de la red del mismo periodo como denominador.</p></header>
    <div class="grid"><article class="panel"><div class="block-head"><h3>Participación por línea</h3><label class="control">Semanas de cierre<select id="anioLineas"><option value="">Todo el periodo</option><option>2020</option><option>2021</option></select></label></div><div id="barrasLineas"></div><p id="totalBarras" class="help"></p></article>
      <article class="panel"><h3>Lunes a viernes frente al fin de semana</h3><div id="calendario"></div><h3>Distribución semanal de la red</h3><div id="distribucion"></div></article></div>
  </section>
  <section class="slide" id="correlaciones" data-nombre="Matriz de correlación">
    <header class="slide-head"><div class="kicker">Asociación contemporánea</div><h2>Una matriz para las siete líneas</h2><p class="lead">Selecciona una celda para leer el coeficiente y su tamaño de muestra. Compara los totales con los cambios respecto de la semana anterior.</p></header>
    <div class="grid wide"><article class="panel"><div class="block-head"><h3>Matriz de Pearson</h3><label class="control">Variables<select id="escalaDeck"><option value="nivel">Totales semanales</option><option value="cambio">Cambios semanales</option></select></label></div>
      <div id="matDeck" class="heat-scroll"></div><div class="heatkey" aria-label="Escala de correlación">−1 <i></i> 0 <i></i> +1</div><p class="lectura" id="detalleDeck" aria-live="polite"></p></article>
      <article class="panel"><h3>¿Qué relación tiene la red con los casos?</h3><p id="lecturaMatriz"></p><p>La red es la suma de las siete líneas. Una correlación alta entre una línea y la red refleja en parte esa relación aritmética.</p><p>Los casos corresponden a unidades médicas de la ciudad. El conjunto de salud carece de un identificador de línea o de pasajero.</p><p><a href="dashboard.html#matriz">Explorar la matriz por fechas y método</a></p></article></div>
<div id="desfases"></div>
    <header class="slide-head"><div class="kicker">Sensibilidad temporal</div><h2>¿Cambia la asociación con el calendario?</h2><p class="lead">Desplazamos los viajes hacia atrás para compararlos con casos de una, dos o tres semanas después.</p></header>
    <div class="grid"><article class="panel"><h3>Red y casos con distinto desfase</h3><div id="tablaDesfases"></div><p class="help">Cada desfase reduce los pares disponibles. Calcular el cambio semanal consume otra observación.</p></article>
      <article class="panel"><h3>Comparación por año de cierre</h3><div id="tablaAnios"></div><p class="note" id="notaAnios"></p></article></div>
  </section>
  <section class="slide" id="pronostico" data-nombre="Regresión y prueba">
    <header class="slide-head"><div class="kicker">Pronóstico a una semana</div><h2>¿Qué aporta conocer la afluencia?</h2><p class="lead" id="split"></p></header>
    <div class="grid wide"><article class="panel"><div class="block-head"><h3>Casos observados y pronosticados</h3><label class="control">Comparar con<select id="modeloDeck"><option value="completo">Historial y viajes</option><option value="historial">Solo historial</option><option value="persistencia">Persistencia</option></select></label></div><div class="leyenda"><span class="keyline" style="--color:#b54d22">Observados</span><span class="keyline dashed" style="--color:#3759a3">Pronosticados</span></div><div id="pronPlot"></div><p id="peorError" class="note"></p></article>
      <article class="panel"><h3>Desempeño en prueba</h3><div id="metricasDeck"></div><p class="help">MAE es el error absoluto medio en casos. RMSE penaliza más los errores grandes. R² indica el ajuste frente a la media del periodo de prueba.</p><p class="lectura" id="ganancia"></p><details><summary>Ecuación e interpretación</summary><p id="ecuacion"></p></details></article></div>
  </section>
<section class="slide" id="bayes" data-nombre="H1 · Incertidumbre bayesiana"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>H1 · Incertidumbre bayesiana</h2></header><div class="panel evidencia" data-vista="bayes"></div></section>
<section class="slide" id="alertas" data-nombre="H2 · Alzas semanales"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>H2 · Alzas semanales</h2></header><div class="panel evidencia" data-vista="alertas"></div></section>
<section class="slide" id="demanda" data-nombre="H3 · Demanda y refuerzo"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>H3 · Demanda y refuerzo</h2></header><div class="panel evidencia" data-vista="demanda"></div></section>
<section class="slide" id="analitica" data-nombre="Analítica empresarial"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>Analítica empresarial</h2></header><div class="panel evidencia" data-vista="analitica"></div></section>
<section class="slide" id="lenguaje" data-nombre="Sentimiento y narrativa experimental"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>Sentimiento y narrativa experimental</h2></header><div class="panel evidencia" data-vista="lenguaje"></div></section>
<section class="slide" id="indicadores-deck" data-nombre="Siete indicadores de desempeño"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>Siete indicadores de desempeño</h2></header><div class="panel evidencia" data-vista="indicadores-deck"></div></section>
  <section class="slide" id="lectura" data-nombre="Conclusiones y fuentes">
    <header class="slide-head"><div class="kicker">Interpretación</div><h2>Qué podemos concluir</h2></header>
    <div class="grid"><article class="panel"><h3>Asociación en la ciudad</h3><p id="cierreRelacion"></p><p>Las restricciones de movilidad, la intensidad de las pruebas y la decisión de viajar durante una ola pueden mover ambas series. Para identificar contagios atribuibles al transporte harían falta datos de exposición individual y un diseño que controle esos factores.</p><p><a class="button primary" href="dashboard.html">Abrir dashboard</a></p></article>
      <article class="panel"><h3>Fuentes y reproducción</h3><p>Metrobús registra viajes, incluidos los que una persona realiza de forma repetida. MexiCOVID19 agrupa los confirmados por fecha de ingreso y entidad de la unidad médica. La residencia y la fecha del contagio pueden diferir.</p><p>La evaluación del modelo usa conteos retrospectivos y un único tramo de prueba. En operación, cada pronóstico dependería de la oportunidad del reporte sanitario.</p>
      <p>Un master y un volumen compartido limitan la disponibilidad. Nube, HDFS y scraping se estudiaron como diseño. Para validar la utilidad operativa hacen falta fechas reales de publicación, capacidad de flota y otro periodo de prueba.</p><nav class="section-nav" aria-label="Fuentes del análisis"><a href="https://github.com/UlisesACC/Big-Data/blob/main/afluencia_metrobus.csv">CSV de afluencia</a><a href="https://github.com/mexicovid19/Mexico-datos/blob/a31057626f6a82e79f1070c5d45267d0d5eed602/datos_abiertos/series_de_tiempo/nuevos/covid19_mex_confirmados.csv">Serie sanitaria</a><a href="https://github.com/UlisesACC/Big-Data/blob/main/metrobus_covid.ipynb">Notebook</a></nav></article></div>
  </section>
<section class="slide" id="conclusion" data-nombre="Conclusión general"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>Conclusión general</h2></header><div class="panel evidencia" data-vista="conclusion"></div></section>
<section class="slide" id="tecnologias" data-nombre="Tecnologías utilizadas"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>Tecnologías utilizadas</h2></header><div class="panel evidencia" data-vista="tecnologias"></div></section>
<section class="slide" id="reproducir" data-nombre="Reproducibilidad"><header class="slide-head"><div class="kicker">Big Data · ESCOM-IPN</div><h2>Reproducibilidad</h2></header><div class="panel evidencia" data-vista="reproducir"></div></section>
  <footer class="nav-foot"><div class="controls-inline"><span id="pos" class="help" aria-live="polite"></span><progress id="avance" aria-label="Avance de la presentación"></progress></div>
    <div class="controls-inline"><a id="prev" href="#inicio">Anterior</a><a id="next" href="#cobertura">Siguiente</a></div></footer>
</main>
<script type="application/json" id="datos-estudio">
@@DATOS@@
</script>
<script>
'use strict';
@@MOTOR@@
function iniciarPresentacion(E) {
  const $ = id => document.getElementById(id);
  const {datos, numero:n, fecha, suma, media, total, filas, pares, correlacion, tabla, metricas, lineaTemporal} = E;
  const {semanas, inventario: inv, modelo, calendario: cal} = datos;
  const fines = semanas.map(s => s.fin), viajes = semanas.map(total), casos = semanas.map(s => s.casos);
  const niveles = filas(semanas), cambios = filas(semanas, 'cambio');
  const serieViajes = {valores: viajes, color: E.colorViajes}, serieCasos = {valores: casos, color: E.colorCasos};
  const nombres = {persistencia: 'Persistencia', historial: 'Historial', completo: 'Historial y viajes'};
  function rRed(serie, lag = 0) {
    const p = pares(serie, 1, 0, lag);
    return {r: correlacion(p.map(v => v.x), p.map(v => v.y)), n: p.length};
  }
  const totVia = suma(viajes), totCas = suma(casos), rNivel = rRed(niveles).r, rCambio = rRed(cambios).r;
  const minV = viajes.indexOf(Math.min(...viajes)), maxC = casos.indexOf(Math.max(...casos));
  const card = (valor, etiqueta) => `<div class="metric"><strong>${valor}</strong><span>${etiqueta}</span></div>`;
  $('heroPlot').innerHTML = lineaTemporal(fines, [serieCasos], 'Casos por semana en toda la ciudad');
  $('heroPie').textContent = `Máximo del periodo: ${n(casos[maxC])} casos en la semana que cerró el ${fecha(fines[maxC])}.`;
  $('heroCards').innerHTML = card(n(semanas.length), 'semanas completas') + card(n(totVia), 'viajes en esas semanas') + card(n(totCas), 'casos en esas semanas');
  const nPrueba = modelo.prueba.length, nModelo = modelo.nEntrena + nPrueba;
  $('conteos').innerHTML = tabla(['Etapa', 'Cantidad', 'Unidad'], [
    ['Afluencia original', n(inv.filasMovilidad), 'filas línea–día'],
    ['Salud original', n(inv.filasSalud), 'filas ciudad–día'],
    ['Afluencia en la ventana', n(inv.filasVentana), 'filas línea–día'],
    ['Cruce diario completo', n(inv.diasPareados), 'días'],
    ['Días en semanas completas', n(inv.diasUtiles), 'días'],
    ['Panel agregado', n(semanas.length), 'semanas'],
    ['Modelo con rezago', n(nModelo), 'pares de semanas'],
    ['Entrenamiento / prueba', `${n(modelo.nEntrena)} / ${n(nPrueba)}`, 'semanas objetivo']
  ]);
  $('calidad').innerHTML = `<p>El archivo de afluencia abarca ${n(inv.fechasMovilidad)} fechas, del ${fecha(inv.inicioMovilidad)} al ${fecha(inv.finMovilidad)}. Tiene ${n(inv.filasMovilidad-inv.nulosMovilidad)} conteos disponibles, ${n(inv.nulosMovilidad)} registros sin afluencia y ${n(inv.duplicadosMovilidad)} claves línea–fecha repetidas tras unificar el nombre de la línea.</p><p>La serie sanitaria cubre ${n(inv.fechasSalud)} fechas, del ${fecha(inv.inicioSalud)} al ${fecha(inv.finSalud)}, con ${n(inv.nulosSalud)} conteos faltantes.</p><p>Entre el ${fecha(inv.inicioVentana)} y el ${fecha(inv.finVentana)}, cada uno de los ${n(inv.diasPareados)} días del cruce cuenta con siete líneas y un conteo sanitario.</p>`;
  $('semanaParcial').textContent = `Del ${fecha(E.desplazar(fines.at(-1),1), true)} al ${fecha(inv.finVentana)} quedan ${n(inv.diasVentana - inv.diasUtiles)} días fuera de la agregación porque su semana está incompleta. El primer domingo completo proporciona el antecedente para el modelo.`;
  $('semDeck').max = String(semanas.length - 1); $('semDeck').value = String(maxC);
  function actualizarSeries() {
    const i = Number($('semDeck').value);
    $('grafVia').innerHTML = lineaTemporal(fines, [serieViajes], 'Viajes semanales en las siete líneas', i);
    $('grafCas').innerHTML = lineaTemporal(fines, [serieCasos], 'Casos confirmados semanales de CDMX', i);
    $('valorDeck').textContent = `Cierre del ${fecha(fines[i])} · ${n(viajes[i])} viajes · ${n(casos[i])} casos.`;
  }
  $('semDeck').addEventListener('input', actualizarSeries); actualizarSeries();
  $('picos').textContent = `El mínimo de movilidad fue de ${n(viajes[minV])} viajes el ${fecha(fines[minV])}. El máximo sanitario llegó en otra semana, la del ${fecha(fines[maxC])}, con ${n(casos[maxC])} casos. Las fechas corresponden al domingo de cierre.`;
  function actualizarLineas() {
    const periodo = $('anioLineas').value, elegidas = semanas.filter(s => s.fin.startsWith(periodo));
    const red = suma(elegidas.map(total));
    const barras = E.nombre.slice(2).map((linea,i) => ({linea, viajes: suma(elegidas.map(s => s.lineas[i]))})).sort((a,b) => b.viajes-a.viajes);
    $('barrasLineas').innerHTML = barras.map(b => `<div class="bar-row"><span>${b.linea}</span><div class="bar-track"><span class="bar-fill" style="width:${100*b.viajes/red}%"></span></div><strong>${n(100*b.viajes/red,1)} %</strong></div>`).join('');
    $('totalBarras').textContent = `Total de referencia: ${n(red)} viajes en ${elegidas.length} semanas. Cada barra usa una escala de 0 a 100 %.`;
  }
  $('anioLineas').addEventListener('change', actualizarLineas); actualizarLineas();
  $('calendario').innerHTML = `<p>En los ${n(cal.diasHabiles)} días de lunes a viernes se registraron ${n(cal.mediaHabiles)} viajes diarios en promedio. En los ${n(cal.diasFin)} sábados y domingos, el promedio fue de ${n(cal.mediaFin)}: ${n(100*(1-cal.mediaFin/cal.mediaHabiles),1)} % menos. Se usa el calendario de las semanas completas, incluidos los festivos.</p>`;
  $('distribucion').innerHTML = tabla(['Serie', 'Mediana', 'Media'], [['Viajes', n(E.cuantiles(viajes,.5)),n(media(viajes))],['Casos', n(E.cuantiles(casos,.5)), n(media(casos))]]);
  const estadoMatriz = {i:0,j:1};
  function actualizarMatriz() {
    const cambio = $('escalaDeck').value === 'cambio', serie = cambio ? cambios : niveles;
    E.resumenMatriz($('matDeck'),$('detalleDeck'),serie,'pearson',estadoMatriz);
    $('lecturaMatriz').textContent = cambio
      ? `Al comparar variaciones semanales, r = ${n(rCambio,3)} en ${serie.length} pares. Los aumentos de viajes tendieron a coincidir débilmente con aumentos de casos.`
      : `En totales semanales, r = ${n(rNivel,3)} en ${serie.length} pares. Un volumen mayor de viajes no distinguió de forma lineal las semanas con más casos en el periodo completo.`;
  }
  $('escalaDeck').addEventListener('change', actualizarMatriz); actualizarMatriz();
  $('tablaDesfases').innerHTML = tabla(['Desfase', 'Pares', 'r niveles', 'Pares Δ', 'r cambios'], [0,1,2,3].map(k => {
    const a = rRed(niveles,k), b = rRed(cambios,k);
    return [`${k} sem.`, n(a.n), n(a.r,3), n(b.n), n(b.r,3)];
  }));
  const anios = [...new Set(fines.map(d => d.slice(0,4)))].map(anio => {
    const parte = semanas.filter(s => s.fin.startsWith(anio));
    return {anio, n: parte.length, v: media(parte.map(total)), c: media(parte.map(s => s.casos)), r: rRed(filas(parte)).r};
  });
  $('tablaAnios').innerHTML = tabla(['Año', 'Sem.', 'Viajes / sem.', 'Casos / sem.', 'r'], anios.map(a => [a.anio,n(a.n),n(a.v),n(a.c),n(a.r,3)]));
  $('notaAnios').textContent = `El resultado global oculta diferencias. En las semanas disponibles de ${anios[0].anio}, r = ${n(anios[0].r,3)} y en ${anios[1].anio}, r = ${n(anios[1].r,3)}. Los tramos tienen distinta duración y abarcan distintas fases de las olas.`;
  $('split').textContent = `Se ajustaron los modelos con ${modelo.nEntrena} semanas objetivo (${fecha(modelo.inicioEntrena)} a ${fecha(modelo.finEntrena)}). Las ${nPrueba} siguientes se reservaron para la prueba cronológica, con coeficientes fijos.`;
  const resumen = Object.fromEntries(Object.keys(nombres).map(k => [k,metricas(modelo.prueba,k)]));
  $('metricasDeck').innerHTML = tabla(['Modelo','MAE','RMSE','R²'],Object.keys(nombres).map(k => [nombres[k],n(resumen[k].mae),n(resumen[k].rmse),n(resumen[k].r2,3)]));
  const bloques = datos.curso.validacion;
  $('ganancia').textContent = lecturaH1(datos.curso);
  const [b0,b1,b2] = modelo.beta;
  $('ecuacion').textContent = `Casos estimados la semana siguiente = ${n(b0,1)} + ${n(b1,3)} × casos actuales ${b2 < 0 ? '−' : '+'} ${n(Math.abs(b2),1)} × viajes actuales en millones. El coeficiente de viajes es una asociación condicionada al historial, con una sola partición temporal.`;
  function actualizarModelo() {
    const k = $('modeloDeck').value, met = resumen[k], p = met.peor;
    $('pronPlot').innerHTML = lineaTemporal(modelo.prueba.map(f => f.fin), [
      {valores:modelo.prueba.map(f=>f.observado),color:E.colorCasos},
      {valores:modelo.prueba.map(f=>f[k]),color:E.colorModelo,discontinua:true}
    ],`Casos observados y modelo ${nombres[k]}`);
    $('peorError').textContent = `Mayor error absoluto de ${nombres[k].toLowerCase()}: ${n(Math.abs(met.errorMax))} casos en la semana del ${fecha(p.fin)}. Se observaron ${n(p.observado)} y el modelo estimó ${n(p[k])}.`;
  }
  $('modeloDeck').addEventListener('change', actualizarModelo); actualizarModelo();
  $('cierreRelacion').textContent = `La relación contemporánea fue cercana a cero en niveles (r = ${n(rNivel,3)}) y positiva débil en cambios (r = ${n(rCambio,3)}). ${lecturaH1(datos.curso)}`;
  const slides = [...document.querySelectorAll('.slide')], indice = $('indice'), ids = slides.map(s => s.id);
  indice.innerHTML = slides.map((s,i)=>`<option value="${s.id}">${i+1}. ${s.dataset.nombre}</option>`).join('');
  const aliases = {lineas:'evolucion',desfases:'correlaciones',s1:'inicio',s2:'cobertura',s3:'evolucion',s4:'correlaciones',s5:'lectura',s6:'pronostico',s7:'pronostico'};
  function mostrar(moverFoco = false) {
    const hash = location.hash.slice(1);
    const i = Math.max(0, ids.indexOf(aliases[hash] || hash));
    slides.forEach((s,j)=> { s.hidden = i !== j; });
    indice.value = ids[i];
    $('pos').textContent = `Sección ${i+1} de ${slides.length}`;
    $('avance').max = slides.length; $('avance').value = i+1;
    for (const [id,j] of [['prev',i-1],['next',i+1]]) {
      const a = $(id), valido = j >= 0 && j < ids.length;
      if (valido) a.setAttribute('href','#'+ids[j]); else a.removeAttribute('href');
      a.setAttribute('aria-disabled',String(!valido)); a.classList.toggle('inactive',!valido);
    }
    if (moverFoco) { $('contenido').focus({preventScroll:true}); window.scrollTo(0,0); }
  }
  indice.addEventListener('change',()=> { location.hash = indice.value; });
  window.addEventListener('hashchange',()=>mostrar(true));
  document.addEventListener('keydown', e => {
    if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey || e.target.closest?.('input,select,button,summary,textarea,[contenteditable="true"]')) return;
    const i = ids.indexOf(indice.value);
    const j = {ArrowLeft:i-1,ArrowRight:i+1,Home:0,End:ids.length-1}[e.key];
    if (j >= 0 && j < ids.length) { e.preventDefault(); location.hash = ids[j]; }
  });
  dibujarCurso(E);
  mostrar();
}

iniciarPresentacion(crearEstudio(JSON.parse(document.getElementById('datos-estudio').textContent)));
</script>
</body>
</html>
