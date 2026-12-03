import express from 'express';
import path from 'path';
import { createServer as createViteServer } from 'vite';
import { buildApp } from './app';

async function startServer() {
  const app = await buildApp();
  app.disable('x-powered-by');
  app.use((_req, res, next) => {
    res.setHeader('X-Content-Type-Options', 'nosniff');
    res.setHeader('Referrer-Policy', 'same-origin');
    res.setHeader('X-Frame-Options', 'SAMEORIGIN');
    next();
  });
  const PORT = Number(process.env.PORT) || 3000;

  // Serve favicon cleanly so browsers never emit a 404 console error (OS-TVX-003 Secao 21)
  app.get('/favicon.ico', (_req, res) => {
    const svgPath = path.join(process.cwd(), 'dist', 'terravox-icon.svg');
    res.type('image/svg+xml');
    res.sendFile(svgPath, (err) => {
      if (err) res.status(204).end();
    });
  });

  // Bundled offline previews contain compiled assets, not Vite source files.
  // Detect the bundled entry point so npm start works on Windows without NODE_ENV.
  const isProduction = process.env.NODE_ENV === 'production' || path.basename(__filename) === 'server.cjs';
  if (!isProduction) {
    const vite = await createViteServer({ server: { middlewareMode: true }, appType: 'spa' });
    app.use(vite.middlewares);
  } else {
    const distPath = path.join(process.cwd(), 'dist');
    app.use(
      express.static(distPath, {
        setHeaders: (res, filePath) => {
          if (filePath.endsWith('.glb')) {
            res.setHeader('Cache-Control', 'public, max-age=604800');
          }
        },
      })
    );
    app.get('*', (_req, res) => res.sendFile(path.join(distPath, 'index.html')));
  }
  app.listen(PORT, '0.0.0.0', () => console.log(`Server running on http://0.0.0.0:${PORT}`));
}

startServer();
