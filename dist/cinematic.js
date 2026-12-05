(() => {
  const root = document.documentElement;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const opening = document.querySelector('.n-opening');
  const arrival = document.querySelector('.house-transition');
  function removeOpening() { opening?.remove(); }
  function clearArrival() {
    delete root.dataset.arriving;
    arrival?.remove();
  }
  if (reduced.matches || root.dataset.intro === 'skip' || root.dataset.arriving === 'true') {
    removeOpening();
  } else {
    opening?.addEventListener('animationend', event => {
      if (event.target === opening) removeOpening();
    });
    // CSS completes without JavaScript too. This handles interrupted animations.
    setTimeout(removeOpening, 1900);
  }
  arrival?.addEventListener('animationend', event => {
    if (event.target === arrival) clearArrival();
  });
  setTimeout(clearArrival, 900);
  addEventListener('pagereveal', event => {
    if (event.viewTransition) {
      root.dataset.nativeTransition = 'true';
      clearArrival();
      event.viewTransition.finished.finally(() => delete root.dataset.nativeTransition);
    }
  });
  addEventListener('pageshow', event => {
    if (event.persisted) {
      removeOpening();
      clearArrival();
      document.querySelectorAll('.motion-reveal').forEach(element => element.classList.add('visible'));
    }
  });
  function destination(event) {
    const anchor = event.target.closest?.('a[href]');
    if (!anchor || anchor.hasAttribute('download') || (anchor.target && anchor.target !== '_self')) return;
    const url = new URL(anchor.href, location.href);
    if (url.origin !== location.origin || !['http:', 'https:'].includes(url.protocol)) return;
    if (url.pathname === location.pathname && url.search === location.search) return;
    return url;
  }
  // Preserve native navigation, history, anchors and modified clicks.
  document.addEventListener('click', event => {
    if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const url = destination(event);
    if (!url) return;
    try {
      sessionStorage.setItem('nabili-route', JSON.stringify({path: url.pathname, time: Date.now()}));
    } catch { /* Navigation also works when storage is unavailable. */ }
  });
  const warmed = new Set();
  let prefetchTimer;
  function prefetch(url) {
    if (!url || warmed.size >= 6 || warmed.has(url.href) || navigator.connection?.saveData) return;
    warmed.add(url.href);
    const link = document.createElement('link');
    link.rel = 'prefetch';
    link.as = 'document';
    link.href = url.href;
    document.head.append(link);
  }
  document.addEventListener('pointerover', event => {
    if (event.pointerType === 'touch') return;
    clearTimeout(prefetchTimer);
    const url = destination(event);
    if (url) prefetchTimer = setTimeout(() => prefetch(url), 90);
  }, {passive: true});
  document.addEventListener('focusin', event => prefetch(destination(event)));
  if (!reduced.matches && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observer.unobserve(entry.target);
        }
      });
    }, {threshold: 0.04, rootMargin: '0px 0px 30px 0px'});
    document.querySelectorAll('.film-card, .section-head, .film-heading, .photo-expansion-grid figure, .contact-hub > h2').forEach(element => {
      if (element.closest('.reveal')) return;
      element.classList.add('motion-reveal');
      if (element.getBoundingClientRect().top < innerHeight) element.classList.add('visible');
      else observer.observe(element);
    });
    reduced.addEventListener('change', event => {
      if (event.matches) {
        observer.disconnect();
        removeOpening();
        clearArrival();
        document.querySelectorAll('.motion-reveal').forEach(element => element.classList.add('visible'));
      }
    });
  }
})();
