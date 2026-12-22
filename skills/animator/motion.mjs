// Call after mount with a real element. Render a useful poster until motion starts.
// draw({elapsedMs, quality}) receives 'full' or 'light'. It must reduce actual
// work for 'light'. still() must leave the content usable without animation.
export function adaptiveMotion(element, { draw, still, onMiss = () => {} }) {
  const budget = 1000 / 24;
  const preference = window.matchMedia('(prefers-reduced-motion: reduce)');
  let frame = null;
  let previous = null;
  let elapsedMs = 0;
  let quality = 'full';
  let visible = !('IntersectionObserver' in window);
  let paused = false;
  let disposed = false;
  const misses = [];

  function active() {
    return !disposed && !paused && !document.hidden && visible &&
      !preference.matches && quality !== 'still';
  }

  function render(now) {
    frame = null;
    if (!active()) return;
    const delta = previous === null ? 0 : now - previous;
    previous = now;
    elapsedMs += delta;
    if (delta > budget) {
      onMiss({ gapMs: delta, quality });
      while (misses.length && misses[0] < now - 1000) misses.shift();
      misses.push(now);
      if (misses.length >= 2) {
        quality = quality === 'full' ? 'light' : 'still';
        misses.length = 0;
      }
    }
    if (!active()) {
      if (quality === 'still' && !disposed) still();
      return;
    }
    draw({ elapsedMs, quality });
    if (active() && frame === null) frame = window.requestAnimationFrame(render);
  }

  function sync() {
    if (disposed) return;
    if (frame !== null) window.cancelAnimationFrame(frame);
    frame = null;
    previous = null;
    misses.length = 0;
    if (active()) frame = window.requestAnimationFrame(render);
    else if (preference.matches || quality === 'still') still();
  }

  const observer = visible ? null : new window.IntersectionObserver(entries => {
    const next = entries[entries.length - 1].isIntersecting;
    if (visible === next) return;
    visible = next;
    sync();
  });
  document.addEventListener('visibilitychange', sync);
  preference.addEventListener('change', sync);
  observer?.observe(element);
  sync();

  return {
    pause() { paused = true; sync(); },
    resume() { paused = false; sync(); },
    dispose() {
      if (disposed) return;
      disposed = true;
      if (frame !== null) window.cancelAnimationFrame(frame);
      observer?.disconnect();
      document.removeEventListener('visibilitychange', sync);
      preference.removeEventListener('change', sync);
    }
  };
}
