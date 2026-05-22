

const express = require('express');
const path = require('path');
const fetch = require('node-fetch');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3000;

const OPENROUTER_KEY = process.env.OPENROUTER_KEY || process.env.API_KEY || '';

app.use(express.json({ limit: '10mb' }));

app.use(express.static(path.join(__dirname)));

app.post('/api/proxy', async (req, res) => {
  try {
    if (!OPENROUTER_KEY) {
      return res.status(500).json({ error: 'OPENROUTER_KEY not set in environment' });
    }

    const upstream = await fetch('https://openrouter.ai/api/v1/chat/completions', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${OPENROUTER_KEY}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(req.body)
    });

    const data = await upstream.json();
    res.status(upstream.status).json(data);
  } catch (err) {
    console.error('Proxy error:', err);
    res.status(502).json({ error: 'Proxy failed', details: err.message });
  }
});

app.listen(PORT, () => {
  console.log(`Dev server running at http://localhost:${PORT}`);
  console.log('Serving static files from', path.join(__dirname));
});
