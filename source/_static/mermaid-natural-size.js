// Draw each mermaid diagram no larger than its natural size, so its text is never bigger than the body text.
// sphinxcontrib-mermaid forces max-width: 100% !important, which overrides mermaid's own natural-width cap.
new MutationObserver(() => {
  for (const svg of document.querySelectorAll('pre.mermaid > svg:not([data-natural])')) {
    const w = svg.viewBox && svg.viewBox.baseVal && svg.viewBox.baseVal.width;
    if (!w) continue;
    svg.setAttribute('data-natural', '');
    svg.style.setProperty('max-width', `min(100%, ${Math.ceil(w)}px)`, 'important');
  }
}).observe(document.documentElement, { childList: true, subtree: true });
