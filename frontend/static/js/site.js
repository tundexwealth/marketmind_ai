(function () {
  const themeBtn = document.getElementById('theme-toggle');
  const themeIcon = document.getElementById('theme-toggle-icon');
  const themeBtnMobile = document.getElementById('theme-toggle-mobile');
  const themeIconMobile = document.getElementById('theme-toggle-icon-mobile');
  const themeLabelMobile = document.getElementById('theme-toggle-label-mobile');

  function syncThemeUI() {
    const isDark = document.documentElement.classList.contains('dark');
    const iconName = isDark ? 'light_mode' : 'dark_mode';
    if (themeIcon) themeIcon.textContent = iconName;
    if (themeIconMobile) themeIconMobile.textContent = iconName;
    if (themeLabelMobile) themeLabelMobile.textContent = isDark ? 'Light Mode' : 'Dark Mode';
  }

  function toggleTheme() {
    const isDark = document.documentElement.classList.toggle('dark');
    try {
      localStorage.setItem('marketmind_theme', isDark ? 'dark' : 'light');
    } catch (error) {
      // Theme changes still apply for the current page when storage is unavailable.
    }
    syncThemeUI();
  }

  syncThemeUI();
  if (themeBtn) themeBtn.addEventListener('click', toggleTheme);
  if (themeBtnMobile) themeBtnMobile.addEventListener('click', toggleTheme);

  const mobileMenuToggle = document.getElementById('mobile-menu-toggle');
  const mobileMenuIcon = document.getElementById('mobile-menu-icon');
  const mobileMenu = document.getElementById('mobile-menu');

  function setMobileMenu(open) {
    if (!mobileMenu || !mobileMenuToggle) return;
    mobileMenu.classList.toggle('hidden', !open);
    mobileMenuToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    mobileMenuToggle.setAttribute('aria-label', open ? 'Close navigation menu' : 'Open navigation menu');
    if (mobileMenuIcon) mobileMenuIcon.textContent = open ? 'close' : 'menu';
  }

  if (mobileMenuToggle && mobileMenu) {
    mobileMenuToggle.addEventListener('click', function () {
      const isOpen = mobileMenuToggle.getAttribute('aria-expanded') === 'true';
      setMobileMenu(!isOpen);
    });
    document.querySelectorAll('.mobile-nav-link').forEach(function (link) {
      link.addEventListener('click', function () {
        setMobileMenu(false);
      });
    });
  }
})();
