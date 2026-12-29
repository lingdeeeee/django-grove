/**
 * home.js —— 把数据库注入的 home_data 渲染到首页 3D 场景的 HTML 叠加层：
 * 实时统计、精选标本浮卡、最新手记浮卡。纯 DOM 操作，不参与 WebGL 渲染。
 */
(function () {
  const dataEl = document.getElementById('grove-data');
  if (!dataEl) return;
  let data;
  try { data = JSON.parse(dataEl.textContent); } catch (e) { return; }

  /* ---------- 统计数字：从 0 缓动到目标值 ---------- */
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('[data-stat]').forEach((el) => {
    const key = el.getAttribute('data-stat');
    const target = Number(data.stats && data.stats[key] != null ? data.stats[key] : 0);
    if (reduceMotion || target === 0) { el.textContent = String(target); return; }
    const start = performance.now();
    const dur = 1100;
    function step(now) {
      const t = Math.min((now - start) / dur, 1);
      const eased = 1 - Math.pow(1 - t, 3);
      el.textContent = String(Math.round(target * eased));
      if (t < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  });

  /* ---------- 精选标本浮卡 ---------- */
  const featured = data.featured && data.featured[0];
  if (featured) {
    const card = document.getElementById('featuredCard');
    if (card) {
      const set = (field, value) => {
        const el = card.querySelector(`[data-field="${field}"]`);
        if (el) el.textContent = value;
      };
      set('family', `${featured.family} · ${featured.name}`);
      set('title', featured.name);
      set('summary', `${featured.latin}${featured.alias ? '（' + featured.alias + '）' : ''} —— ${featured.summary}`);
      const link = card.querySelector('[data-field="link"]');
      if (link) link.href = featured.url;
      const cover = card.querySelector('.card-cover');
      if (cover && featured.photo) {
        cover.style.backgroundImage = `linear-gradient(180deg, rgba(20, 14, 22, 0.08) 0%, rgba(20, 14, 22, 0.42) 100%), url("${featured.photo}")`;
        cover.style.backgroundSize = 'cover';
        cover.style.backgroundPosition = 'center';
      }
      card.setAttribute('aria-label', `精选标本：${featured.name}，点击查看详情`);
    }
  }

  /* ---------- 最新手记浮卡 ---------- */
  const note = data.notes && data.notes[0];
  if (note) {
    const card = document.getElementById('noteCard');
    if (card) {
      const set = (field, value) => {
        const el = card.querySelector(`[data-field="${field}"]`);
        if (el) el.textContent = value;
      };
      set('note-index', String(note.id).padStart(2, '0'));
      set('note-title', note.title);
      set('note-excerpt', note.excerpt);
      set('note-meta', `${note.plant} · ${note.author} · ${note.date}`);
      const noteCover = card.querySelector('.card-cover');
      if (noteCover && note.photo) {
        noteCover.style.backgroundImage = `linear-gradient(180deg, rgba(18, 12, 20, 0.04) 0%, rgba(18, 12, 20, 0.46) 100%), url("${note.photo}")`;
        noteCover.style.backgroundSize = 'cover';
        noteCover.style.backgroundPosition = 'center';
        noteCover.classList.add('has-photo');
      }
      const link = card.querySelector('[data-field="note-link"]');
      if (link) {
        link.href = note.url;
        link.setAttribute('aria-label', `查看手记：${note.title}`);
      }
      card.setAttribute('aria-label', `图鉴手记：${note.title}，点击查看`);
    }
  }

  /* ---------- 背景 3D 场景（Sylva 苔藓根须世界，独立 iframe）桥接 ---------- */
  const sceneFrame = document.getElementById('sylvaScene');
  if (sceneFrame) {
    const post = (msg) => {
      try { sceneFrame.contentWindow.postMessage(msg, '*'); } catch (e) { /* iframe 尚未就绪 */ }
    };
    /* 场景每 0.5s 上报一次渲染帧率，写回左下角读数 */
    window.addEventListener('message', (e) => {
      const msg = e.data;
      if (!msg || msg.type !== 'sylva-fps') return;
      const fpsEl = document.getElementById('fpsValue');
      if (fpsEl) fpsEl.textContent = String(msg.fps);
    });
    /* 播放 / 暂停按钮：暂停场景内的时间推进（根须生长、花粉、蝴蝶、扫描光），只留静态画面 */
    const playBtn = document.getElementById('heroPlay');
    if (playBtn) {
      let paused = false;
      playBtn.addEventListener('click', () => {
        paused = !paused;
        playBtn.classList.toggle('is-paused', paused);
        playBtn.setAttribute('aria-pressed', String(paused));
        playBtn.setAttribute('aria-label', paused ? '播放场景动画' : '暂停场景动画');
        post({ type: 'sylva-pause', paused });
      });
    }
  }

  /* ---------- 浮卡的轻微视差（与 Three.js 相机视差呼应） ---------- */
  const cards = Array.from(document.querySelectorAll('.float-card'));
  if (!cards.length || reduceMotion) return;
  let raf = null;
  let tx = 0, ty = 0;
  window.addEventListener('pointermove', (e) => {
    tx = (e.clientX / window.innerWidth) * 2 - 1;
    ty = (e.clientY / window.innerHeight) * 2 - 1;
    if (raf) return;
    raf = requestAnimationFrame(() => {
      raf = null;
      cards.forEach((card, i) => {
        const depth = i === 0 ? 8 : 12;
        card.style.transform = `rotate(var(--rot)) translate3d(${(-tx * depth).toFixed(2)}px, ${(-ty * depth * 0.7).toFixed(2)}px, 0)`;
      });
    });
  }, { passive: true });
})();
