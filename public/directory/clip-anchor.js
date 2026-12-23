// Open the linked question without forcing audio or playback.
(() => {
  function reveal() {
    const id = location.hash.slice(1);
    if (!/^question-\d+$/.test(id)) return;
    const clip = document.getElementById(id);
    if (!clip?.matches('details.clip')) return;
    clip.open = true;
    clip.style.scrollMarginBlockStart = '6rem';
    requestAnimationFrame(() => clip.scrollIntoView({ block: 'start' }));
  }
  window.addEventListener('hashchange', reveal);
  reveal();
})();
