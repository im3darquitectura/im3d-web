/* IM3D Arquitectura — menú móvil, lightbox de galerías, filtro de proyectos, recorrido 360° y mensaje del formulario */
(function () {
  // Menú móvil
  var btn = document.querySelector('.menu-btn');
  var menu = document.querySelector('.menu');
  if (btn && menu) {
    btn.addEventListener('click', function () {
      var abierto = menu.classList.toggle('abierto');
      btn.setAttribute('aria-expanded', abierto ? 'true' : 'false');
      document.body.style.overflow = abierto ? 'hidden' : '';
    });
  }

  // Lightbox
  var fotos = Array.prototype.slice.call(document.querySelectorAll('.apertura-sketch, .apertura-foto.foto, .galeria .foto'));
  var lb = document.getElementById('lightbox');
  if (fotos.length && lb) {
    var lbImg = lb.querySelector('img');
    var actual = 0;
    function mostrar(i) {
      actual = (i + fotos.length) % fotos.length;
      lbImg.src = fotos[actual].getAttribute('href');
      lbImg.alt = fotos[actual].querySelector('img').alt;
      lb.hidden = false;
      document.body.style.overflow = 'hidden';
    }
    function cerrar() {
      lb.hidden = true;
      document.body.style.overflow = '';
    }
    fotos.forEach(function (a, i) {
      a.addEventListener('click', function (e) { e.preventDefault(); mostrar(i); });
    });
    lb.querySelector('.lb-cerrar').addEventListener('click', cerrar);
    lb.querySelector('.lb-prev').addEventListener('click', function () { mostrar(actual - 1); });
    lb.querySelector('.lb-next').addEventListener('click', function () { mostrar(actual + 1); });
    lb.addEventListener('click', function (e) { if (e.target === lb) cerrar(); });
    document.addEventListener('keydown', function (e) {
      if (lb.hidden) return;
      if (e.key === 'Escape') cerrar();
      if (e.key === 'ArrowLeft') mostrar(actual - 1);
      if (e.key === 'ArrowRight') mostrar(actual + 1);
    });
    // deslizar en móvil
    var x0 = null;
    lb.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 40) mostrar(actual + (dx < 0 ? 1 : -1));
    });
  }

  // Filtro por tipo de proyecto (página de proyectos)
  var filtro = document.querySelector('.filtro');
  if (filtro) {
    var tiras = Array.prototype.slice.call(document.querySelectorAll('.seccion-indice .tira'));
    var botones = Array.prototype.slice.call(filtro.querySelectorAll('button'));
    var cuenta = document.querySelector('.seccion-indice .seccion-cabeza span');
    var filtrar = function (f, escribir) {
      if (!botones.some(function (b) { return b.getAttribute('data-f') === f; })) f = '';
      var n = 0;
      tiras.forEach(function (a) {
        var ver = !f || a.getAttribute('data-tipo') === f;
        a.hidden = !ver;
        if (ver) n++;
      });
      botones.forEach(function (b) {
        var on = b.getAttribute('data-f') === f;
        b.classList.toggle('activo', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      if (cuenta) cuenta.textContent = cuenta.textContent.replace(/^\d+/, (n < 10 ? '0' : '') + n);
      if (escribir && window.history && history.replaceState) history.replaceState(null, '', f ? '#' + f : location.pathname + location.search);
    };
    var delHash = function () { try { return decodeURIComponent(location.hash.slice(1)); } catch (err) { return ''; } };
    botones.forEach(function (b) {
      b.addEventListener('click', function () { filtrar(b.getAttribute('data-f'), true); });
    });
    if (location.hash) filtrar(delHash(), false);
    window.addEventListener('hashchange', function () { filtrar(delHash(), false); });
  }

  // Recorrido 360°: el visor se carga solo cuando el visitante lo pide
  Array.prototype.forEach.call(document.querySelectorAll('.tour'), function (caja) {
    var boton = caja.querySelector('.tour-inicio');
    if (!boton) return;
    boton.addEventListener('click', function () {
      var visor = document.createElement('iframe');
      visor.src = caja.getAttribute('data-tour');
      visor.title = boton.getAttribute('aria-label') || '360';
      visor.setAttribute('allowfullscreen', '');
      visor.setAttribute('allow', 'fullscreen; accelerometer; gyroscope; magnetometer; xr-spatial-tracking');
      caja.removeChild(boton);
      caja.appendChild(visor);
    });
  });

  // Confirmación del formulario (?enviado=1)
  if (/[?&]enviado=1/.test(location.search)) {
    var ok = document.querySelector('.form-ok');
    if (ok) { ok.hidden = false; ok.scrollIntoView({ block: 'center' }); }
  }
})();
