try {
  if (localStorage.getItem('marketmind_theme') === 'light') {
    document.documentElement.classList.remove('dark');
  }
} catch (error) {
  // Storage may be unavailable in private or restricted browsing contexts.
}
