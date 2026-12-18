/*
 * Terminal de Hefesto (0.6.2.j): lo propio que envuelve a xterm.js.
 *
 * Hacia la app (objeto `Hefesto`, puesto por addJavascriptInterface):
 *   entrada(texto)      lo tecleado, ya convertido a lo que espera el pseudo-terminal
 *   tamano(cols, filas) el tamaño real en celdas, para TIOCSWINSZ
 *   listo()             la página está montada y medida: la app vuelca el historial
 *   prompt(datos)       «código;cwd» que manda PROMPT_COMMAND con el OSC 7779
 *   titulo(texto)       OSC 0/2 (nano, vim, ssh… lo usan)
 *   seleccion(texto)    cambió la selección (vacío = nada seleccionado)
 *   enlace(url)         se tocó una dirección web
 *   ruta(ruta, linea)   se tocó una ruta de archivo
 *   armado(mod)         el modificador pegajoso (ctrl/alt) cambió ('' = ninguno)
 *   fuenteCambiada(px)  el tamaño de letra cambió (pellizco o botones)
 *   campana()           BEL
 *   registro(texto)     una línea para el registro de la app (medidas, avisos)
 *
 * Desde la app (objeto `hefesto`):
 *   escribir(b64)  bytes del PTY en base64 → pantalla
 *   reiniciar()    pantalla en blanco (cambio de sesión) antes de volcar otro historial
 *   limpiar()      borra lo visible y el historial de desplazamiento
 *   tecla(nombre)  esc, tab, up, down, left, right, home, end, pgup, pgdn, del, ctrlc, ctrld, ctrlz, ctrll
 *   armar(mod)     'ctrl' | 'alt' | '' — el siguiente carácter sale con ese modificador
 *   pegar(texto)   pega respetando el modo de pegado entre corchetes
 *   fuente(delta)  tamaño de letra ±1 (0 = solo informar)
 *   ajustar()      recalcula columnas y filas (teclado abierto/cerrado, giro)
 *   ajustarPronto() lo mismo, pero juntando los avisos de una misma animación (0.6.5.c)
 *   enfocar()      pide el teclado
 *   seleccion()    texto seleccionado (sin las líneas vacías del final)
 *   todo()         todo el texto del búfer, sin colores
 *   ultimas(n)     las últimas n líneas con texto
 *   seleccionarTodo()   selecciona solo lo escrito, no el hueco de debajo (0.6.5.c)
 *   limpiarSeleccion()  quita la selección (0.6.2.r)
 *
 * 0.6.5.c: la barrita de la selección (Copiar · Todo · Al chat · ✕) ya no se dibuja aquí encima
 * del texto; la pinta la app en la fila de teclas mientras haya selección (aviso `seleccion`).
 */
(function () {
  'use strict';

  var FUENTE_MIN = 8;
  var FUENTE_MAX = 28;
  var params = new URLSearchParams(location.search);
  var fontSize = parseInt(params.get('fs') || '13', 10);
  if (!(fontSize >= FUENTE_MIN && fontSize <= FUENTE_MAX)) fontSize = 13;
  var fondo = params.get('bg') || '#100f0d';
  var tinta = params.get('fg') || '#ecebe5';
  var acento = params.get('ac') || '#ffd166';
  var claro = params.get('claro') === '1';

  document.body.style.background = fondo;
  document.documentElement.style.background = fondo;
  // 0.6.2.n: en xterm 6 el visor (.xterm-viewport) ya no se pinta con el tema y queda negro
  // detrás de las filas; se le da el fondo del tema para que nunca se vea una franja negra.
  (function () {
    var st = document.createElement('style');
    st.textContent = '.xterm .xterm-viewport { background-color: ' + fondo + ' !important; }';
    document.head.appendChild(st);
  })();

  var tema = {
    background: fondo,
    foreground: tinta,
    cursor: acento,
    cursorAccent: fondo,
    selectionBackground: claro ? 'rgba(150, 66, 10, 0.28)' : 'rgba(255, 209, 102, 0.30)',
    selectionInactiveBackground: claro ? 'rgba(150, 66, 10, 0.18)' : 'rgba(255, 209, 102, 0.18)',
    black: claro ? '#3b3127' : '#1a1815',
    red: claro ? '#b3261e' : '#ff6b6b',
    green: claro ? '#0e8a5f' : '#3ddc97',
    yellow: claro ? '#8a6100' : '#ffd166',
    blue: claro ? '#3f5bd8' : '#7c9cff',
    magenta: claro ? '#6d43d6' : '#d79cff',
    cyan: claro ? '#0b7285' : '#5fd7e6',
    white: claro ? '#5d5343' : '#d8d4cc',
    brightBlack: claro ? '#7a6f60' : '#6e6861',
    brightRed: claro ? '#d2423a' : '#ff8a8a',
    brightGreen: claro ? '#17a876' : '#6ff0b7',
    brightYellow: claro ? '#b7791f' : '#ffe08a',
    brightBlue: claro ? '#5c78f0' : '#a4b8ff',
    brightMagenta: claro ? '#8a66e8' : '#e8bfff',
    brightCyan: claro ? '#1596ab' : '#8fe6f2',
    brightWhite: claro ? '#251d13' : '#ffffff'
  };

  var puente = function () { return window.Hefesto || null; };
  function avisar(nombre) {
    var h = puente();
    if (!h || typeof h[nombre] !== 'function') return;
    try { h[nombre].apply(h, Array.prototype.slice.call(arguments, 1)); } catch (e) { /* el puente se fue */ }
  }

  var term = new Terminal({
    allowProposedApi: true,
    convertEol: false,
    // 0.6.2.t: sin parpadeo del cursor (cada parpadeo era un repintado más en un teléfono justo)
    // y menos líneas guardadas: 2000 bastan para mirar atrás y pesan menos en memoria.
    cursorBlink: false,
    cursorStyle: 'bar',
    cursorWidth: 2,
    fontFamily: '"JetBrains Mono", "Droid Sans Mono", monospace',
    fontSize: fontSize,
    lineHeight: 1.15,
    scrollback: 2000,
    scrollSensitivity: 2,
    theme: tema,
    macOptionIsMeta: false,
    screenReaderMode: false,
    // Cajas y líneas (nano, htop, mc) las dibuja xterm, enteras aunque la fuente no las traiga.
    customGlyphs: true
  });

  var fit = new FitAddon.FitAddon();
  term.loadAddon(fit);
  term.loadAddon(new WebLinksAddon.WebLinksAddon(function (ev, uri) { avisar('enlace', uri); }));

  var contenedor = document.getElementById('terminal');
  term.open(contenedor);

  // 0.6.2.t: pintar con WebGL en vez de con el DOM. El pintor DOM crea un elemento por celda que
  // cambia y en el teléfono se notaba (la app entera iba a tirones mientras corría algo con mucha
  // salida). Si el WebView no tiene WebGL o lo pierde, se vuelve al DOM sin que se note.
  var pintor = 'dom';
  function activarWebgl() {
    if (!window.WebglAddon || typeof WebglAddon.WebglAddon !== 'function') return;
    try {
      var webgl = new WebglAddon.WebglAddon();
      webgl.onContextLoss(function () {
        try { webgl.dispose(); } catch (e) { /* ya estaba */ }
        pintor = 'dom';
        avisar('registro', 'pintor: WebGL perdido, de vuelta al DOM');
      });
      term.loadAddon(webgl);
      pintor = 'webgl';
    } catch (e) {
      pintor = 'dom';
      avisar('registro', 'pintor: sin WebGL (' + (e && e.message ? e.message : e) + ')');
    }
  }
  activarWebgl();
  avisar('registro', 'pintor ' + pintor);

  // ---- modificadores pegajosos (Ctrl / Alt de la fila de teclas)
  var armado = '';
  function ponerArmado(m) {
    armado = m || '';
    avisar('armado', armado);
  }

  term.onData(function (d) {
    if (armado && d.length === 1) {
      if (armado === 'ctrl') {
        var code = d.toUpperCase().charCodeAt(0);
        if (code >= 64 && code <= 95) d = String.fromCharCode(code & 31);
        else if (d === ' ') d = '\x00';
      } else if (armado === 'alt') {
        d = '\x1b' + d;
      }
      ponerArmado('');
    }
    avisar('entrada', d);
  });

  term.onResize(function (t) { avisar('tamano', t.cols, t.rows); });
  term.onTitleChange(function (t) { avisar('titulo', t); });
  term.onBell(function () { avisar('campana'); });
  // 0.6.5.c: sin las líneas vacías del final (una selección hasta abajo traía el hueco de la pantalla).
  function recortarFinal(texto) { return (texto || '').replace(/[ \t\r\n]+$/, ''); }
  term.onSelectionChange(function () { avisar('seleccion', recortarFinal(term.getSelection())); });

  // 0.6.5.c: un programa de pantalla completa que muere mal (Gemini CLI, htop, vim cortado con ^C)
  // deja encendidos modos que la shell no conoce: el ratón (cada toque manda «[<0;12;5M» a la línea
  // de órdenes: «cosas que yo no escribo»), el pegado entre corchetes (lo pegado llega con «[200~»),
  // las teclas de aplicación. Al volver al prompt se apagan aquí, en la pantalla, que es donde viven.
  // El pegado entre corchetes se apaga en el acto (bash lo vuelve a encender él mismo justo después,
  // al empezar a leer, y un escrito diferido llegaría tarde y se lo apagaría); el resto, por secuencia.
  function modosSueltos() {
    var m = term.modes || {};
    var lista = [];
    if (m.mouseTrackingMode && m.mouseTrackingMode !== 'none') lista.push('ratón');
    if (m.bracketedPasteMode) lista.push('pegado entre corchetes');
    if (m.applicationCursorKeysMode) lista.push('cursor de aplicación');
    if (m.applicationKeypadMode) lista.push('teclado de aplicación');
    if (m.sendFocusMode) lista.push('foco');
    if (m.wraparoundMode === false) lista.push('sin ajuste de línea');
    try {
      if (term._core && term._core.coreService && term._core.coreService.isCursorHidden) lista.push('cursor oculto');
    } catch (e) { /* sin acceso */ }
    return lista;
  }
  function apagarModosSueltos() {
    var lista = modosSueltos();
    if (!lista.length) return;
    try {
      var core = term._core;
      var dec = core && core.coreService && core.coreService.decPrivateModes;
      if (dec) dec.bracketedPasteMode = false;
    } catch (e) { /* sin acceso: se apaga por secuencia más abajo */ }
    term.write('\x1b[?1000l\x1b[?1002l\x1b[?1003l\x1b[?1004l\x1b[?1005l\x1b[?1006l\x1b[?1015l\x1b[?1l\x1b>\x1b[?7h\x1b[?25h');
    avisar('registro', 'modos apagados al volver al prompt: ' + lista.join(', '));
  }
  // PROMPT_COMMAND de la sesión: "\e]7779;<código>;<cwd>\a" antes de cada prompt.
  (term.parser || term).registerOscHandler(7779, function (datos) {
    apagarModosSueltos();
    avisar('prompt', datos || '');
    return true;
  });

  // 0.6.5.c: lo que el teclado del móvil entrega sin pasar por una tecla (el chip del portapapeles
  // de Gboard, texto arrastrado). xterm solo atiende «insertText»; un pegado que llegue como tal se
  // pega aquí, y cualquier otro tipo queda en el registro para ver qué mandó el teclado cuando algo
  // «no pega».
  var TIPOS_CONOCIDOS = { insertText: 1, insertCompositionText: 1, insertFromComposition: 1, deleteCompositionText: 1, deleteByComposition: 1,
    deleteContentBackward: 1, deleteContentForward: 1, deleteWordBackward: 1, insertLineBreak: 1, insertParagraph: 1 };
  if (term.textarea) {
    term.textarea.addEventListener('input', function (ev) {
      var tipo = ev.inputType || '';
      if (tipo === 'insertFromPaste' || tipo === 'insertFromDrop') {
        var datos = ev.data || (ev.dataTransfer && ev.dataTransfer.getData && ev.dataTransfer.getData('text')) || ev.target.value || '';
        ev.target.value = '';
        if (datos) {
          term.paste(datos);
          avisar('registro', 'teclado: ' + tipo + ' (' + datos.length + ' caracteres) pegado aquí');
        }
        return;
      }
      if (!TIPOS_CONOCIDOS[tipo]) {
        avisar('registro', 'teclado: evento ' + (tipo || 'sin tipo') + (ev.data ? ' (' + ev.data.length + ' caracteres)' : '') + ' sin atender');
      }
    });
  }

  // ---- rutas de archivo tocables (lo que no es una URL)
  var RUTA = /((?:\.{1,2}\/|\/|~\/)?(?:[\w.@+-]+\/)*[\w.@+-]+\.(?:kt|kts|java|gd|tscn|tres|godot|py|js|mjs|ts|tsx|jsx|json|md|txt|xml|gradle|toml|yaml|yml|html|htm|css|c|cc|cpp|h|hpp|rs|go|sh|cfg|ini|csv|sql|svg|glb|gltf|obj|fbx|png|jpg|jpeg|webp|gif|wav|mp3|ogg|zip|apk|pck|log|lock|properties))(?::(\d+))?(?![\w.\/])/g;
  term.registerLinkProvider({
    provideLinks: function (y, cb) {
      var linea = term.buffer.active.getLine(y - 1);
      if (!linea) { cb(undefined); return; }
      var texto = linea.translateToString(true);
      var enlaces = [];
      var m;
      RUTA.lastIndex = 0;
      while ((m = RUTA.exec(texto)) !== null) {
        var ruta = m[1];
        var nLinea = m[2] || '';
        var inicio = m.index;
        var antes = inicio > 0 ? texto.charAt(inicio - 1) : ' ';
        // Dentro de una URL (http://…/a.js) o pegado a letras: no es una ruta suelta.
        if (/[\w\/.:-]/.test(antes) && !/[\s"'`(\[=:,]/.test(antes)) continue;
        if (ruta.indexOf('://') >= 0) continue;
        var largo = ruta.length + (nLinea ? nLinea.length + 1 : 0);
        enlaces.push({
          range: { start: { x: inicio + 1, y: y }, end: { x: inicio + largo, y: y } },
          text: ruta + (nLinea ? ':' + nLinea : ''),
          activate: (function (r, l) { return function () { avisar('ruta', r, l); }; })(ruta, nLinea)
        });
      }
      cb(enlaces.length ? enlaces : undefined);
    }
  });

  // ---- teclas de la fila extra (respetan el modo de cursor de aplicación de vim/less/htop)
  var SECUENCIAS = {
    esc: '\x1b', tab: '\t', enter: '\r', bs: '\x7f', del: '\x1b[3~', ins: '\x1b[2~',
    pgup: '\x1b[5~', pgdn: '\x1b[6~',
    ctrlc: '\x03', ctrld: '\x04', ctrlz: '\x1a', ctrll: '\x0c'
  };
  var FLECHAS = { up: 'A', down: 'B', right: 'C', left: 'D', home: 'H', end: 'F' };

  function secuenciaDe(nombre) {
    if (FLECHAS[nombre]) {
      var app = term.modes && term.modes.applicationCursorKeysMode;
      return (app ? '\x1bO' : '\x1b[') + FLECHAS[nombre];
    }
    return SECUENCIAS[nombre];
  }

  function tecla(nombre) {
    var seq = secuenciaDe(nombre);
    if (seq === undefined) return;
    if (armado) {
      if (armado === 'ctrl' && FLECHAS[nombre]) seq = '\x1b[1;5' + FLECHAS[nombre];
      else if (armado === 'alt') seq = '\x1b' + seq;
      ponerArmado('');
    }
    avisar('entrada', seq);
    term.scrollToBottom();
  }

  // ---- bytes del PTY
  function aBytes(b64) {
    var bin = atob(b64);
    var out = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }

  function lineasDelBufer() {
    var b = term.buffer.active;
    var lineas = [];
    for (var i = 0; i < b.length; i++) {
      var l = b.getLine(i);
      lineas.push(l ? l.translateToString(true) : '');
    }
    while (lineas.length && lineas[lineas.length - 1].trim() === '') lineas.pop();
    return lineas;
  }

  // ---- tamaño en celdas
  // 0.6.2.n: antes se confiaba en fit() una vez al arrancar y en el evento resize de la ventana.
  // En el teléfono la terminal se quedaba en UNA fila (todo lo demás negro): fit mide la altura
  // «calculada» del contenedor, que en el WebView puede ser 0 en el arranque, y luego no llegaba
  // ningún resize. Ahora se mide la caja real del contenedor, se observa con ResizeObserver, la
  // app avisa cuando cambia el tamaño de la vista y, por si acaso, se comprueba al escribir.
  var ajusteProgramado = null;
  var ultimoRegistro = '';
  function celda() {
    var core = term._core;
    var dims = core && core._renderService && core._renderService.dimensions;
    var c = dims && dims.css && dims.css.cell;
    if (!c || !(c.width > 0) || !(c.height > 0)) return null;
    return c;
  }
  function medidaPropuesta() {
    var c = celda();
    if (!c) return null;
    var est = window.getComputedStyle(contenedor);
    var padV = (parseFloat(est.paddingTop) || 0) + (parseFloat(est.paddingBottom) || 0);
    var padH = (parseFloat(est.paddingLeft) || 0) + (parseFloat(est.paddingRight) || 0);
    // 1.0.4: con el teclado abierto la caja real manda (la ventana puede no encogerse nunca);
    // window.innerHeight solo vale de respaldo mientras la caja aún no mide nada.
    var altoCaja = contenedor.clientHeight;
    var alto = (altoCaja > 0 ? altoCaja : (window.innerHeight || 0)) - padV;
    var ancho = Math.max(contenedor.clientWidth, window.innerWidth || 0) - padH - 14;
    if (!(alto > 0) || !(ancho > 0)) return null;
    return {
      cols: Math.max(2, Math.floor(ancho / c.width)),
      rows: Math.max(1, Math.floor(alto / c.height)),
      alto: alto, ancho: ancho, celda: c
    };
  }
  function ajustar() {
    var m = medidaPropuesta();
    if (!m) {
      try { fit.fit(); } catch (e) { /* aún sin medidas */ }
      return;
    }
    if (m.cols === term.cols && m.rows === term.rows) return;
    try {
      var core = term._core;
      if (core && core._renderService && typeof core._renderService.clear === 'function') core._renderService.clear();
      term.resize(m.cols, m.rows);
    } catch (e) {
      try { fit.fit(); } catch (e2) { /* nada */ }
    }
    var linea = term.cols + 'x' + term.rows + ' (caja ' + Math.round(m.ancho) + 'x' + Math.round(m.alto) +
      ', celda ' + m.celda.width.toFixed(1) + 'x' + m.celda.height.toFixed(1) + ', ventana ' + window.innerWidth + 'x' + window.innerHeight + ')';
    if (linea !== ultimoRegistro) { ultimoRegistro = linea; avisar('registro', 'tamaño ' + linea); }
  }
  // 0.6.5.c: 110 ms en vez de 60: la animación del teclado manda un tamaño por cuadro y cada
  // ajuste borra y repinta la pantalla (y avisa al programa, que se redibuja entero si es de
  // pantalla completa): con el margen más ancho queda un solo ajuste al final del gesto.
  function ajustarPronto() {
    if (ajusteProgramado) clearTimeout(ajusteProgramado);
    ajusteProgramado = setTimeout(function () { ajusteProgramado = null; ajustar(); }, 110);
  }
  /** Si la terminal se quedó con una o dos filas y la caja da para más, se vuelve a medir. */
  function vigilarFilas() {
    if (term.rows > 2) return;
    var c = celda();
    if (c && contenedor.clientHeight >= 3 * c.height) ajustar();
  }
  if (window.ResizeObserver) {
    try { new ResizeObserver(function () { ajustarPronto(); }).observe(contenedor); } catch (e) { /* sin observador */ }
  }

  // ---- tamaño de letra (botones y pellizco)
  // 1.0.2: con xterm 4 la API es setOption; con la 5/6, asignar term.options. Los dos valen.
  function ponFuente(px) {
    if (typeof term.setOption === 'function') term.setOption('fontSize', px);
    else term.options.fontSize = px;
  }

  function fuente(delta) {
    var nuevo = Math.max(FUENTE_MIN, Math.min(FUENTE_MAX, fontSize + (delta | 0)));
    if (nuevo !== fontSize) {
      fontSize = nuevo;
      ponFuente(fontSize);
      ajustar();
    }
    avisar('fuenteCambiada', fontSize);
    return fontSize;
  }

  // ---- 0.6.2.r: el dedo manda. xterm trae el gesto táctil de VS Code (escuchado en el documento,
  // con inercia pensada para ratón y ventanas grandes) y nada para seleccionar con el dedo. Aquí se
  // atrapan los toques en fase de captura antes de que lleguen a nadie: un dedo arrastrando
  // desplaza línea a línea (con un empujón al soltar), una pulsación larga selecciona la palabra y
  // arrastrando desde ahí se estira la selección, dos dedos cambian la letra y un toque suelto pide
  // el teclado como siempre.
  var pantalla = contenedor.querySelector('.xterm-screen');
  var UMBRAL_MOVER = 8;
  var UMBRAL_LARGA = 450;
  var toque = null;       // { x, y, t, ultimaY, ultimoT, movido, seleccionando, ancla, vel }
  var temporizadorLarga = null;
  var pellizco = null;
  var acumulado = 0;
  var inercia = null;

  function distancia(t) {
    var dx = t[0].clientX - t[1].clientX;
    var dy = t[0].clientY - t[1].clientY;
    return Math.sqrt(dx * dx + dy * dy);
  }
  function pararInercia() {
    if (inercia) { cancelAnimationFrame(inercia); inercia = null; }
  }
  function desplazarPx(dy) {
    var c = celda();
    if (!c || !(c.height > 0)) return;
    acumulado += dy / c.height;
    var lineas = acumulado > 0 ? Math.floor(acumulado) : Math.ceil(acumulado);
    if (lineas !== 0) {
      acumulado -= lineas;
      // Dedo hacia abajo = ver lo de arriba.
      term.scrollLines(-lineas);
    }
  }
  function celdaEn(x, y) {
    var c = celda();
    if (!c || !pantalla) return null;
    var r = pantalla.getBoundingClientRect();
    var col = Math.floor((x - r.left) / c.width);
    var fila = Math.floor((y - r.top) / c.height);
    return {
      col: Math.min(term.cols - 1, Math.max(0, col)),
      fila: Math.min(term.rows - 1, Math.max(0, fila)),
      fuera: fila < 0 ? -1 : (fila >= term.rows ? 1 : 0)
    };
  }
  function enBufer(celdaVista) {
    return { col: celdaVista.col, fila: term.buffer.active.viewportY + celdaVista.fila };
  }
  var SEPARADORES = ' \t"\'`()[]{}<>,;|&';
  function esSeparador(ch) { return SEPARADORES.indexOf(ch) >= 0; }
  function seleccionarPalabra(pos) {
    var linea = term.buffer.active.getLine(pos.fila);
    if (!linea) return false;
    var texto = linea.translateToString(false);
    var col = Math.min(pos.col, Math.max(0, texto.length - 1));
    if (!texto.length || esSeparador(texto.charAt(col))) {
      // Sobre un hueco: se selecciona la celda sola, para poder estirar desde ahí.
      term.select(pos.col, pos.fila, 1);
      return true;
    }
    var ini = col, fin = col;
    while (ini > 0 && !esSeparador(texto.charAt(ini - 1))) ini--;
    while (fin < texto.length - 1 && !esSeparador(texto.charAt(fin + 1))) fin++;
    term.select(ini, pos.fila, fin - ini + 1);
    return { col: ini, fila: pos.fila, hasta: fin };
  }
  function estirarSeleccion(ancla, pos) {
    var a = ancla, b = pos;
    if (b.fila < a.fila || (b.fila === a.fila && b.col < a.col)) {
      // Hacia atrás: desde el dedo hasta el final de la palabra ancla.
      var finAncla = { col: ancla.hasta !== undefined ? ancla.hasta : ancla.col, fila: ancla.fila };
      a = b; b = finAncla;
    }
    var largo = (b.fila - a.fila) * term.cols + (b.col - a.col) + 1;
    if (largo > 0) term.select(a.col, a.fila, largo);
  }
  function cancelarLarga() {
    if (temporizadorLarga) { clearTimeout(temporizadorLarga); temporizadorLarga = null; }
  }

  contenedor.addEventListener('touchstart', function (e) {
    e.stopPropagation();
    pararInercia();
    if (e.touches.length >= 2) {
      cancelarLarga();
      toque = null;
      pellizco = distancia(e.touches);
      return;
    }
    var t = e.touches[0];
    toque = { x: t.clientX, y: t.clientY, t: Date.now(), ultimaY: t.clientY, ultimoT: Date.now(), movido: false, seleccionando: false, ancla: null, vel: 0 };
    acumulado = 0;
    cancelarLarga();
    temporizadorLarga = setTimeout(function () {
      temporizadorLarga = null;
      if (!toque || toque.movido) return;
      var cv = celdaEn(toque.x, toque.y);
      if (!cv) return;
      var ancla = seleccionarPalabra(enBufer(cv));
      if (!ancla) return;
      toque.seleccionando = true;
      toque.ancla = ancla === true ? enBufer(cv) : ancla;
      if (navigator.vibrate) { try { navigator.vibrate(18); } catch (err) { /* sin vibración */ } }
    }, UMBRAL_LARGA);
  }, { capture: true, passive: false });

  contenedor.addEventListener('touchmove', function (e) {
    e.stopPropagation();
    if (e.touches.length >= 2) {
      if (pellizco === null) pellizco = distancia(e.touches);
      var d = distancia(e.touches);
      var razon = d / pellizco;
      if (razon > 1.18) { fuente(1); pellizco = d; }
      else if (razon < 0.85) { fuente(-1); pellizco = d; }
      if (e.cancelable) e.preventDefault();
      return;
    }
    if (!toque) return;
    var t = e.touches[0];
    var dx = t.clientX - toque.x;
    var dy = t.clientY - toque.y;
    if (!toque.movido && !toque.seleccionando && Math.sqrt(dx * dx + dy * dy) > UMBRAL_MOVER) {
      toque.movido = true;
      cancelarLarga();
    }
    if (toque.seleccionando) {
      var cv = celdaEn(t.clientX, t.clientY);
      if (cv) {
        if (cv.fuera < 0) term.scrollLines(-1);
        else if (cv.fuera > 0) term.scrollLines(1);
        estirarSeleccion(toque.ancla, enBufer(cv));
      }
      if (e.cancelable) e.preventDefault();
      return;
    }
    if (toque.movido) {
      var ahora = Date.now();
      var paso = t.clientY - toque.ultimaY;
      var dt = Math.max(1, ahora - toque.ultimoT);
      toque.vel = 0.6 * toque.vel + 0.4 * (paso / dt);
      toque.ultimaY = t.clientY;
      toque.ultimoT = ahora;
      desplazarPx(paso);
      if (e.cancelable) e.preventDefault();
    }
  }, { capture: true, passive: false });

  function terminarToque(e) {
    e.stopPropagation();
    if (e.touches.length < 2) pellizco = null;
    if (e.touches.length > 0) return;
    cancelarLarga();
    var fin = toque;
    toque = null;
    if (!fin) return;
    if (fin.seleccionando) {
      // Sin clic sintético: xterm lo tomaría por un ratón y borraría la selección.
      if (e.cancelable) e.preventDefault();
      return;
    }
    if (fin.movido) {
      if (e.cancelable) e.preventDefault();
      var vel = fin.vel; // px por ms
      if (Math.abs(vel) > 0.25 && Date.now() - fin.ultimoT < 80) {
        var anterior = performance.now();
        var paso = function (ahora) {
          var dt = Math.min(48, ahora - anterior);
          anterior = ahora;
          desplazarPx(vel * dt);
          vel *= Math.pow(0.94, dt / 16);
          if (Math.abs(vel) > 0.03) inercia = requestAnimationFrame(paso);
          else inercia = null;
        };
        inercia = requestAnimationFrame(paso);
      }
      return;
    }
    // Toque suelto: el clic que sigue pide el teclado y, si había selección, xterm la quita.
  }
  contenedor.addEventListener('touchend', terminarToque, { capture: true, passive: false });
  contenedor.addEventListener('touchcancel', function (e) {
    e.stopPropagation();
    cancelarLarga();
    toque = null;
    pellizco = null;
  }, { capture: true, passive: true });

  // Android dispara «contextmenu» tras la pulsación larga; aquí la pulsación larga ya tiene dueño.
  contenedor.addEventListener('contextmenu', function (e) { e.preventDefault(); e.stopPropagation(); }, true);

  // Un toque pide el teclado (xterm lo hace al hacer clic; en Android conviene insistir).
  contenedor.addEventListener('click', function () { term.focus(); });

  // 0.6.5.c: «Todo» selecciona desde la primera línea hasta la última con texto; antes selectAll()
  // cogía también las filas vacías de debajo y al copiar iban decenas de saltos de línea.
  function seleccionarTodo() {
    var lineas = lineasDelBufer();
    if (!lineas.length) { term.clearSelection(); return; }
    term.selectLines(0, lineas.length - 1);
  }

  window.addEventListener('resize', ajustarPronto);
  // 1.0.4: en el teléfono el teclado a veces NO encoge la ventana (la terminal quedaba tapada
  // por la mitad de abajo) pero la vista visual SÍ se encoge: se le copia la altura al contenedor
  // y el ajuste de celdas hace el resto. Al cerrar el teclado, la altura vuelve sola.
  function aplicarVistaVisual() {
    var vv = window.visualViewport;
    if (!vv || !(vv.height > 0)) return;
    // piso (no round): medio píxel de más y la última fila se pinta cortada.
    var alto = Math.max(120, Math.floor(vv.height)) + 'px';
    if (contenedor.style.height !== alto) {
      contenedor.style.height = alto;
    }
    ajustarPronto();
  }
  if (window.visualViewport) {
    window.visualViewport.addEventListener('resize', aplicarVistaVisual);
    window.visualViewport.addEventListener('scroll', ajustarPronto);
    aplicarVistaVisual();
  }

  window.hefesto = {
    escribir: function (b64) {
      if (!b64) return;
      // 0.6.2.t: los trozos grandes (el historial al volver) dejan su tiempo en el registro.
      var grande = b64.length > 65536;
      var t0 = grande ? Date.now() : 0;
      var bytes = aBytes(b64);
      if (grande) {
        term.write(bytes, function () { avisar('registro', 'volcado ' + bytes.length + ' B en ' + (Date.now() - t0) + ' ms (' + pintor + ')'); });
      } else {
        term.write(bytes);
      }
      vigilarFilas();
    },
    reiniciar: function () { term.reset(); ponerArmado(''); },
    limpiar: function () { term.clear(); },
    tecla: tecla,
    armar: function (m) { ponerArmado(armado === m ? '' : m); },
    pegar: function (texto) { term.clearSelection(); if (texto) term.paste(texto); term.scrollToBottom(); },
    limpiarSeleccion: function () { term.clearSelection(); },
    fuente: fuente,
    ajustar: ajustar,
    ajustarPronto: ajustarPronto,
    enfocar: function () { term.focus(); },
    // Devuelven texto plano: evaluateJavascript ya lo entrega como JSON a la app.
    seleccion: function () { return recortarFinal(term.getSelection()); },
    todo: function () { return lineasDelBufer().join('\n'); },
    ultimas: function (n) {
      var lineas = lineasDelBufer();
      return lineas.slice(Math.max(0, lineas.length - (n | 0))).join('\n');
    },
    seleccionarTodo: seleccionarTodo,
    abajo: function () { term.scrollToBottom(); }
  };

  // Primero la letra (si la fuente variable tarda, xterm mide con la de respaldo y luego se corrige).
  var arrancado = false;
  function arrancar() {
    if (arrancado) return;
    arrancado = true;
    window.hefestoArranco = true;
    ponFuente(fontSize);
    ajustar();
    avisar('tamano', term.cols, term.rows);
    avisar('listo');
    term.focus();
    // Por si la vista aún no tenía su tamaño final al arrancar (y no llega ningún resize).
    [250, 800, 2000].forEach(function (ms) { setTimeout(ajustar, ms); });
  }
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(arrancar, arrancar);
  }
  window.addEventListener('load', function () { setTimeout(arrancar, 0); });
  setTimeout(arrancar, 1500);
})();
