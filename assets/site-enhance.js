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

  var lockedScrollY = 0;
  var mobileQuery = window.matchMedia('(max-width: 1250px)');

  function isOpen() {
    return nav.classList.contains('is-open');
  }

  function lockScroll() {
    lockedScrollY = window.scrollY || window.pageYOffset || 0;
    document.documentElement.classList.add('nav-open');
    document.body.classList.add('nav-open');
    document.body.style.top = '-' + lockedScrollY + 'px';
  }

  function unlockScroll() {
    document.documentElement.classList.remove('nav-open');
    document.body.classList.remove('nav-open');
    document.body.style.top = '';
    window.scrollTo(0, lockedScrollY);
  }

  function setOpen(open, restoreFocus) {
    var currentlyOpen = isOpen();
    if (open === currentlyOpen) {
      if (!open && restoreFocus) btn.focus();
      return;
    }
    nav.classList.toggle('is-open', open);
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    btn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    if (open) {
      lockScroll();
    } else {
      unlockScroll();
      if (restoreFocus) btn.focus();
    }
  }

  btn.addEventListener('click', function () {
    setOpen(!isOpen(), true);
  });

  nav.addEventListener('click', function (event) {
    var link = event.target.closest && event.target.closest('a');
    if (!link || !isOpen()) return;
    setOpen(false, true);
  });

  document.addEventListener('keydown', function (event) {
    if (event.key !== 'Escape' || !isOpen()) return;
    event.preventDefault();
    setOpen(false, true);
  });

  function onViewportChange() {
    if (!mobileQuery.matches && isOpen()) setOpen(false, false);
  }
  if (mobileQuery.addEventListener) {
    mobileQuery.addEventListener('change', onViewportChange);
  } else if (mobileQuery.addListener) {
    mobileQuery.addListener(onViewportChange);
  }
})();
