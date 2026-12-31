(function () {
  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (prefersReducedMotion || !('IntersectionObserver' in window)) return;

  const main = document.querySelector('main');
  if (!main) return;

  const targets = new Set();
  const addTargets = function (selector, scope) {
    (scope || main).querySelectorAll(selector).forEach(function (element) {
      targets.add(element);
    });
  };

  if (document.getElementById('hero-quick-form')) {
    const hero = main.querySelector(':scope > section:first-child');
    if (hero) {
      addTargets(':scope > *', hero.querySelector('.max-w-3xl'));
      addTargets(':scope > .max-w-5xl', hero);
    }

    addTargets('main > section:not(:first-child)');
    const workflow = document.getElementById('how-it-works');
    if (workflow) {
      targets.delete(workflow);
      addTargets(':scope > .max-w-2xl, article', workflow);
    }
  } else if (document.getElementById('generator-form')) {
    addTargets(':scope > .mb-10', main);
    addTargets(':scope > section, :scope > div', document.getElementById('generator-form'));
  } else {
    addTargets(':scope > section', main);
  }

  const visibleNow = [];
  let delay = 0;
  targets.forEach(function (element) {
    if (!element) return;
    element.classList.add('reveal-item');
    element.style.setProperty('--reveal-delay', `${delay}ms`);
    delay = (delay + 130) % 650;
    if (element.getBoundingClientRect().top < window.innerHeight * 0.85) {
      visibleNow.push(element);
    }
  });

  if (targets.size === 0) return;
  document.documentElement.classList.add('reveal-ready');

  const observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      entry.target.classList.add('is-visible');
      observer.unobserve(entry.target);
    });
  }, {
    threshold: 0.12,
    rootMargin: '0px 0px -8% 0px'
  });

  targets.forEach(function (element) {
    if (element) observer.observe(element);
  });

  requestAnimationFrame(function () {
    visibleNow.forEach(function (element) {
      element.classList.add('is-visible');
    });
  });
})();
