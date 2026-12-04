export default async function handler(req, res) {
  if (req.method !== 'POST') {
    return res.status(405).json({ ok: false, error: 'Method not allowed' });
  }

  const DRIVE_WEBHOOK_URL =
    process.env.DRIVE_WEBHOOK_URL ||
    'https://script.google.com/macros/s/AKfycbx-POwDRIlSIvSkfbf3Eej9ZWYcGCG3wB5m1wGa126hfSFHb71Wnnd0PnqH3YjdQzgzQQ/exec';
  const DRIVE_SECRET_TOKEN = process.env.DRIVE_SECRET_TOKEN || 'INGAMA-DRIVE-2026';

  try {
    const body = typeof req.body === 'string' ? JSON.parse(req.body) : (req.body || {});
    const payload = {
      token: DRIVE_SECRET_TOKEN,
      codigo_registro: body.codigo_registro || 'RC.PD.01',
      datos: body.datos || {},
    };

    const upstream = await fetch(DRIVE_WEBHOOK_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'text/plain;charset=utf-8' },
      body: JSON.stringify(payload),
      redirect: 'follow',
    });

    const text = await upstream.text();
    let parsed;
    try {
      parsed = JSON.parse(text);
    } catch {
      return res.status(502).json({ ok: false, error: 'Respuesta no JSON de Google Drive', raw: text.slice(0, 300) });
    }

    return res.status(upstream.ok ? 200 : 502).json(parsed);
  } catch (err) {
    return res.status(500).json({ ok: false, error: err.message || String(err) });
  }
}
