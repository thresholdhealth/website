{
  // Slow fade between pages and between sections on the same page.
  const OUT = 550;
  const here = location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nav a').forEach(a => { if (a.getAttribute('href').split('/').pop() === here) a.setAttribute('aria-current', 'page'); });
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fadeIn = () => {
    document.body.classList.remove('is-leaving');
    document.body.classList.add('is-refading');
    void document.body.offsetWidth;
    document.body.classList.remove('is-refading');
    document.querySelectorAll('main, .site-footer').forEach(el => { el.style.animation = 'none'; void el.offsetWidth; el.style.animation = ''; });
  };
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href]');
    if (!a || reduce || e.metaKey || e.ctrlKey || e.shiftKey || a.target === '_blank') return;
    const url = new URL(a.getAttribute('href'), location.href);
    if (url.origin !== location.origin || url.protocol === 'mailto:') return;
    e.preventDefault();
    const samePage = url.pathname === location.pathname;
    document.body.classList.add('is-leaving');
    setTimeout(() => {
      if (samePage) {
        const target = url.hash ? document.querySelector(url.hash) : null;
        if (target) target.scrollIntoView({ behavior: 'instant', block: 'start' });
        else window.scrollTo(0, 0);
        if (url.hash) history.replaceState(null, '', url.hash);
        fadeIn();
      } else {
        location.href = url.href;
      }
    }, OUT);
  });
  const header = document.querySelector('.site-header');
  const onScroll = () => header && header.classList.toggle('is-scrolled', window.scrollY > 4);
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();
  // Coming back with the browser's Back button: make sure the page is visible.
  window.addEventListener('pageshow', ev => { if (ev.persisted) fadeIn(); });
}
