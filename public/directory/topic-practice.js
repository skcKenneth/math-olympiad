(() => {
  const root = document.getElementById('mc-practice');
  if (!root) return;
  const t = (zh, en) => document.documentElement.lang.startsWith('zh') ? zh : en;
  const rows = JSON.parse(root.querySelector('#mc-rows').textContent).reverse();
  const year = root.querySelector('#mc-year');
  const level = root.querySelector('#mc-level');
  const summary = root.querySelector('#mc-summary');
  const results = root.querySelector('#mc-results');
  const more = root.querySelector('#mc-more');
  const buttons = [...root.querySelectorAll('[data-topic]')];
  const lang = document.querySelector('[data-language-switch]');
  const groups = Object.fromEntries([...level.options].map(o => [o.value, o.textContent]));
  const heading = document.getElementById('mc-topics-title');
  let topic = '', expanded = false;
  function append(parent, tag, label, href) {
    const el = document.createElement(tag);
    el.textContent = label;
    if (href) el.href = href;
    parent.append(el);
    return el;
  }
  function render() {
    const selected = buttons.find(b => b.dataset.topic === topic);
    for (const b of buttons) b.setAttribute('aria-pressed', String(b === selected));
    const filtered = rows.filter(([y, d, q, page, topics]) =>
      (!topic || topics.includes(topic)) && (!level.value || d === level.value) &&
      (!year.value || y === year.value));
    filtered.sort((a, b) => b[0].localeCompare(a[0]) || a[1].localeCompare(b[1]) || a[2] - b[2]);
    const title = selected?.firstChild.textContent.trim() || t('全部知識點', 'All topics');
    const count = filtered.length;
    summary.textContent = title + ' · ' + (count ? t(count+' 題',count+(count === 1 ? ' problem':' problems')) :
      t('沒有相符題目，請更改年份或組別。','No problems match. Try another year or division.'));
    results.replaceChildren();
    more.hidden = expanded || count <= 10;
    for (const [y,d,q,p,tags,film] of expanded ? filtered : filtered.slice(0,10)) {
      const card = append(results, 'li', '');
      const paper = y.replace('-', '/')+' · '+groups[d]+' · '+t('第 '+q+' 題', 'Q'+q);
      append(card, 'strong', paper);
      const links = append(card, 'div', '');
      const action = (name, target) => append(links, 'a', name, target)
        .setAttribute('aria-label', paper+' · '+name);
      action(t('官方原卷目錄','Official papers'), root.dataset.source);
      action(t('題解第 '+p+' 頁','Solution p. '+p), root.dataset.pdf+'#page='+(p+1));
      if (film) action(t('動畫講解','Video'), './'+y+'-'+d+'/#question-'+q);
    }
    if (lang) {
      const u = new URL(lang.href);
      u.search = location.search;
      u.hash = location.hash;
      lang.href = u.href;
    }
  }
  function update(all = false) {
    expanded = all === true;
    const u = new URL(location.href);
    for (const [k,v] of Object.entries({topic, year:year.value, division:level.value, show: expanded?'all':''})) {
      if (v) u.searchParams.set(k,v);
      else u.searchParams.delete(k);
    }
    u.hash = heading.id;
    history.replaceState(history.state, '', u);
    render();
  }
  function restore() {
    const params = new URLSearchParams(location.search);
    expanded = params.get('show') === 'all';
    topic = buttons.find(b => b.dataset.topic === params.get('topic'))?.dataset.topic || '';
    for (const [field,key] of [[year,'year'], [level,'division']]) {
      field.value = params.get(key) || '';
      if (field.selectedIndex < 0) field.selectedIndex = 0;
    }
    render();
  }
  for (const b of buttons) b.addEventListener('click', () => {
    topic = b.dataset.topic === topic ? '' : b.dataset.topic;
    update();
  });
  year.addEventListener('change', update);
  level.addEventListener('change', update);
  more.addEventListener('click', () => {
    update(true);
    results.children[10]?.querySelector('a').focus();
  });
  root.querySelector('#mc-reset').addEventListener('click', () => {
    topic = year.value = level.value = '';
    update();
  });
  window.addEventListener('popstate', restore);
  restore();
  root.querySelector('.mc-interactive').hidden = false;
})();
