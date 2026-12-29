/* 静态展示站专用：图鉴列表的本地搜索与科属筛选（无后端，纯前端过滤十张卡片）。 */
(function () {
  'use strict';

  var form = document.querySelector('[data-static-filter]');
  var wrap = document.querySelector('.guide-grid-wrap');
  if (!form || !wrap) return;

  var grid = wrap.querySelector('.plant-grid');
  var cards = grid ? Array.prototype.slice.call(grid.querySelectorAll('.plant-card')) : [];
  var input = document.getElementById('staticSearch');
  var clear = document.getElementById('staticClear');
  var count = document.getElementById('staticCount');
  var empty = document.getElementById('staticEmpty');
  var pills = Array.prototype.slice.call(document.querySelectorAll('[data-static-filters] .filter-pill'));

  function currentCategory() {
    var active = pills.filter(function (p) { return p.classList.contains('is-active'); })[0];
    return active ? (active.getAttribute('data-cat') || '') : '';
  }

  function apply() {
    var q = input ? input.value.trim().toLowerCase() : '';
    var cat = currentCategory();
    var shown = 0;

    cards.forEach(function (card) {
      var famEl = card.querySelector('.plant-family');
      var fam = famEl ? famEl.textContent.trim() : '';
      var hay = (card.textContent || '').toLowerCase();
      var ok = (!cat || fam === cat) && (!q || hay.indexOf(q) !== -1);
      card.style.display = ok ? '' : 'none';
      if (ok) shown += 1;
    });

    if (grid) grid.style.display = shown ? '' : 'none';
    if (empty) empty.style.display = shown ? 'none' : '';
    if (count) count.textContent = String(shown);
    if (clear) clear.style.display = (q || cat) ? '' : 'none';
  }

  function setCategory(cat) {
    pills.forEach(function (pill) {
      var on = (pill.getAttribute('data-cat') || '') === cat;
      pill.classList.toggle('is-active', on);
    });
  }

  function syncUrl() {
    try {
      var params = new URLSearchParams();
      var cat = currentCategory();
      if (input && input.value.trim()) params.set('q', input.value.trim());
      if (cat) params.set('category', cat);
      var qs = params.toString();
      history.replaceState(null, '', qs ? '?' + qs : location.pathname);
    } catch (err) { /* file:// 或旧浏览器忽略地址同步 */ }
  }

  // 初始状态从 URL 读取：?q=樱花 或 ?category=蔷薇科
  try {
    var init = new URLSearchParams(location.search);
    var initQ = init.get('q') || '';
    var initCat = init.get('category') || '';
    if (input && initQ) input.value = initQ;
    if (initCat) setCategory(initCat);
  } catch (err) { /* ignore */ }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    apply();
    syncUrl();
  });

  if (input) {
    input.addEventListener('input', function () {
      apply();
      syncUrl();
    });
  }

  pills.forEach(function (pill) {
    pill.addEventListener('click', function (e) {
      e.preventDefault();
      setCategory(pill.getAttribute('data-cat') || '');
      apply();
      syncUrl();
    });
  });

  if (clear) {
    clear.addEventListener('click', function (e) {
      e.preventDefault();
      if (input) input.value = '';
      setCategory('');
      apply();
      syncUrl();
    });
  }

  apply();
})();
