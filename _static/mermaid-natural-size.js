// Draw each mermaid diagram no larger than its natural size, so its text is never bigger than the body text.
// sphinxcontrib-mermaid forces max-width: 100% !important, which overrides mermaid's own natural-width cap.
// This script only records the natural width (--mm-w); site.css caps the width and, on a phone, lets a wide diagram scroll.
new MutationObserver(() => {
  for (const svg of document.querySelectorAll('pre.mermaid > svg:not([data-natural])')) {
    const w = svg.viewBox && svg.viewBox.baseVal && svg.viewBox.baseVal.width;
    if (!w) continue;
    svg.setAttribute('data-natural', '');
    svg.style.setProperty('--mm-w', `${Math.ceil(w)}px`);  // site.css turns this into the width rules
  }
}).observe(document.documentElement, { childList: true, subtree: true });
