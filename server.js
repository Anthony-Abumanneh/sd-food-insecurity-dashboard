// San Diego Food Insecurity Dashboard: static site server for Railway.
// Environment variables (set in Railway → Variables):
//   PORT                 set by Railway automatically
//   MAPTILER_KEY         optional; unlocks MapTiler light/streets/satellite basemaps
//   DASHBOARD_USER       optional; with DASHBOARD_PASSWORD, turns on a login prompt
//   DASHBOARD_PASSWORD   optional
const express = require('express');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 3000;
const USER = process.env.DASHBOARD_USER;
const PASS = process.env.DASHBOARD_PASSWORD;

app.get('/healthz', (_req, res) => res.send('ok'));

// Optional password protection (HTTP basic auth)
if (USER && PASS) {
  app.use((req, res, next) => {
    const [scheme, token] = (req.headers.authorization || '').split(' ');
    if (scheme === 'Basic' && token) {
      const [u, p] = Buffer.from(token, 'base64').toString().split(':');
      if (u === USER && p === PASS) return next();
    }
    res.set('WWW-Authenticate', 'Basic realm="SD Food Insecurity Dashboard"');
    return res.status(401).send('Login required');
  });
}

// Browser config: only public, client-side values go here.
app.get('/config.js', (_req, res) => {
  res.type('application/javascript').set('Cache-Control', 'no-store');
  res.send(`window.MAP_CONFIG = ${JSON.stringify({ maptilerKey: process.env.MAPTILER_KEY || '' })};`);
});

app.use(express.static(path.join(__dirname, 'public'), { extensions: ['html'], maxAge: '1h' }));
app.use((_req, res) => res.status(404).sendFile(path.join(__dirname, 'public', 'index.html')));

app.listen(PORT, () => console.log(`Dashboard running on port ${PORT}`));
