/**
 * main.js —— 全站通用交互：Toast 自动消失、顶部导航滚动态。
 */
(function () {
  /* Toast：4.5 秒后淡出并移除 */
  const toasts = document.querySelectorAll('.toast');
  toasts.forEach((toast, i) => {
    setTimeout(() => {
      toast.style.transition = 'opacity .45s ease, transform .45s ease';
      toast.style.opacity = '0';
      toast.style.transform = 'translateY(-8px)';
      setTimeout(() => toast.remove(), 480);
    }, 4200 + i * 300);
  });

  /* 顶部导航：滚动后加深背景 */
  const nav = document.getElementById('siteNav');
  if (nav && !document.body.classList.contains('page-home')) {
    const onScroll = () => {
      if (window.scrollY > 24) nav.style.background = 'rgba(20, 13, 24, 0.92)';
      else nav.style.background = '';
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }
})();
