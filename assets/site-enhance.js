(function () {
  var header = document.querySelector('header.site .nav-in');
  var nav = header && header.querySelector('.nav-links');
  if (!header || !nav || header.querySelector('.nav-toggle')) return;
  var btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'nav-toggle';
  btn.setAttribute('aria-expanded', 'false');
  btn.setAttribute('aria-controls', 'primary-nav');
  btn.setAttribute('aria-label', 'Open menu');
  btn.textContent = 'Menu';
  if (!nav.id) nav.id = 'primary-nav';
  header.insertBefore(btn, nav);
  btn.addEventListener('click', function () {
    var open = nav.classList.toggle('is-open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    btn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  });
})();
