// First script on the wallet page. Links made for the original comparison (#s323-…, #s32-…, any #s<number>) belong there.
// Nothing else on this page reads, saves or counts anything when one arrives.
(() => {
  const forward = () => {
    if (!/^#s\d+/.test(location.hash)) return;
    window.LEGACY_LINK = true;
    const to = new URL(location.protocol === 'file:' ? 'original/index.html' : 'original/', location.href);
    to.search = location.search; to.hash = location.hash;
    location.replace(to.href);
  };
  addEventListener('hashchange', forward);
  forward();
})();
