// S8-1: click the first link to each in-page target and report where its heading ends up.
// VitePress starts to scroll up to about 0.75 s after the click, so each click is given 1.6 s.
(async () => {
  const links = [...document.querySelectorAll('.vp-doc a[href*="#"]')].filter(
    (a) => a.pathname === location.pathname && !a.classList.contains('header-anchor'));
  const out = { page: location.pathname, browser: navigator.userAgent.match(/Chrome\/[\d.]+/)[0], links: links.length, targets: {} };
  for (const hash of new Set(links.map((a) => a.hash))) {
    links.find((a) => a.hash === hash).click();
    await new Promise((r) => setTimeout(r, 1600));
    const t = document.getElementById(decodeURIComponent(hash.slice(1)));
    out.targets[hash] = t ? `${t.tagName} at ${Math.round(t.getBoundingClientRect().top)} px, address ${location.hash === hash ? 'ok' : location.hash}` : 'MISSING';
  }
  const rows = [...document.querySelectorAll('.vp-doc tr')].map((r) => r.innerText.trim().replace(/\s*\t\s*/g, ' | '));
  out.newRows = rows.filter((r) => /^(allow_unauthenticated_remote|allowed_hosts|allowed_origins) \|/.test(r)).map((r) => r.slice(0, 80));
  const h = document.getElementById('testing-your-server');
  out.section = h.innerText.replace(/\u200b/g, '').trim();
  out.output = [...document.querySelectorAll('.vp-doc code')].map((c) => c.innerText.trim()).find((t) => t.startsWith('allowed: ')).split('\n');
  out.skipMarkerVisible = document.querySelector('.vp-doc').innerText.includes('vv:skip');
  h.scrollIntoView({ behavior: 'instant' });
  return out;
})()
