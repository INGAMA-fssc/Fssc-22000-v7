const SHEET_IDS_2027 = {
  'RC.PD.01': '1Te0Y_BDVk7TeBhW84HIocVK7potDeAD65TAiOiyPykU',
  'RC.PD.02': '1_BuyFsNwZBmGhBY9XzIkfOFTKc2ZsQKaY0kiNkJ4feA',
  'RC.PD.03': '1MHFf_S64MDX3ESzyv1UFwDOWK1SfIHxHKXrAQvaTZ9Q',
  'RC.PD.04': '1IaWUVrat-NDpfNCa1KNiebrxeRdOPHoD6bKqsKg7-vg',
  'RC.PD.05': '1lVguGljb-e1ighSVayAx77yfjol6vy1qP1vkizpGLIc',
  'RC.PD.06': '18P3TbaKX9GjFD3ye2UBtR5iVnK4HFv79V7-knpT3JHg',
  'RC.PD.07': '1z-tkPzDyZ5HG0N3dKcpTmXOj3wPQdxO2ZGzDuPYSX0E',
  'RC.PD.08': '1AxmDDanD0vRUp-fbi6DQYk6tAbKsS-AkVnDdvztRlZs',
  'RC.PD.09': '1M-LHo4FDBtIqMpiHRhjfjHY-spyo8iV5bp6SQ8x8OMc',
  'RC.PD.10': '170fJb9MQcaO4ukgaV-E0OBzsWYbytmK-m1aKH1Xjj2k',
  'RC.PD.11': '1ab92oE9pPxhYukQqN8rO7KqIg_Sl7kVT-hYs5Klpr5s',
  'RC.PD.11.1': '1eqSblamgGFhDz9o2Q9K3enjHrDtnLcVGjIirECCx6Y0',
  'RC.PD.12': '1MX9AlquCYMZVxLDajYopZ9oBtCaGGrl6kNordxlj7Uo',
  'RC.PD.13': '1FktKbcSzJgAaBoC7PFABRAcCivCaaSnLVjVlj9mDh-s',
  'RC.PD.15': '14MbQIZt7f68zgGrcNULH5riLW0s1PB_2jvh4O1nXF3A',
  'RC.CC.1.1': '1Z-DgejXI5w9i_tgGCCdYuLgD5UnjdIhG6ka5wh7DVtI',
  'RC.CC.14': '1a7PhFGAEd4eVlr8GhBCRXhQ6U3Ibt4q05SO52eHaP-0',
  'RC.CC.17': '1c5lq72y6R7k2LAXEi2uahjJ9Ep_hVAYG_vIrihW_rhg',
};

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
    const codigo = body.codigo_registro || 'RC.PD.01';
    const payload = {
      token: DRIVE_SECRET_TOKEN,
      action: body.action || 'upsert',
      codigo_registro: codigo,
      spreadsheet_id: body.spreadsheet_id || SHEET_IDS_2027[codigo] || null,
      tab_name: body.tab_name || '',
      datos: body.datos || {},
    };

    let lastErr = null;
    for (let attempt = 1; attempt <= 2; attempt++) {
      try {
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
          lastErr = { status: 502, body: { ok: false, error: 'Respuesta no JSON de Google Drive', raw: text.slice(0, 240) } };
          console.error(`[sync-drive] attempt ${attempt} non-JSON (${upstream.status}):`, text.slice(0, 200));
          if (attempt < 2) { await new Promise(r => setTimeout(r, 900)); continue; }
          return res.status(502).json(lastErr.body);
        }

        if (upstream.ok && parsed && parsed.ok) {
          return res.status(200).json(parsed);
        }
        lastErr = { status: upstream.ok ? 200 : 502, body: parsed };
        console.error(`[sync-drive] attempt ${attempt} failed:`, parsed);
        if (attempt < 2) { await new Promise(r => setTimeout(r, 900)); continue; }
        return res.status(lastErr.status).json(lastErr.body);
      } catch (e) {
        lastErr = { status: 500, body: { ok: false, error: e.message || String(e) } };
        console.error(`[sync-drive] attempt ${attempt} exception:`, e);
        if (attempt < 2) { await new Promise(r => setTimeout(r, 900)); continue; }
      }
    }
    return res.status(lastErr ? lastErr.status : 500).json(lastErr ? lastErr.body : { ok: false, error: 'Error desconocido en Drive' });
  } catch (err) {
    return res.status(500).json({ ok: false, error: err.message || String(err) });
  }
}
