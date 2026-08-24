// Runs before first paint (non-deferred) so disabled motion never flashes.
try {
  if (localStorage.getItem("otodavar-motion") === "off") {
    document.documentElement.classList.add("no-anim");
  }
} catch (e) {}
