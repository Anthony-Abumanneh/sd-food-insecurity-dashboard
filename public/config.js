// Static fallback for GitHub Pages. On Railway, server.js serves /config.js from the MAPTILER_KEY variable instead.
window.MAP_CONFIG = window.MAP_CONFIG || { maptilerKey: '' };
