// sphinxcontrib-mermaid imports Mermaid as an ES module (`import mermaid from <url>`). The self-hosted copy is
// Mermaid's single-file build (figures/vendor/mermaid.min.js, fetched by scripts/fetch_media.py), which is a classic
// script that sets globalThis.mermaid. Load it, then export it.
await new Promise((resolve, reject) => {
  const script = document.createElement('script');
  script.src = new URL('figures/vendor/mermaid.min.js', import.meta.url).href;
  script.onload = resolve;
  script.onerror = () => reject(new Error('could not load ' + script.src));
  document.head.appendChild(script);
});
export default globalThis.mermaid;
