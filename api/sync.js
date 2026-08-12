export default async function handler(req, res) {
  if (req.method !== 'POST') {
    return res.status(405).json({ message: 'Method Not Allowed' });
  }

  const token = process.env.GITHUB_PAT;
  if (!token) {
    return res.status(500).json({ message: 'GITHUB_PAT not configured on Vercel' });
  }

  const { target } = req.body;
  if (!target) {
    return res.status(400).json({ message: 'Missing target parameter' });
  }

  try {
    const response = await fetch('https://api.github.com/repos/moronever21-dot/INGAMA/dispatches', {
      method: 'POST',
      headers: {
        'Accept': 'application/vnd.github.v3+json',
        'Authorization': \Bearer \\,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        event_type: 'sync_data',
        client_payload: {
          target: target
        }
      })
    });

    if (!response.ok) {
      const text = await response.text();
      return res.status(response.status).json({ message: 'GitHub API error', error: text });
    }

    return res.status(200).json({ message: 'Sync triggered successfully', target: target });
  } catch (error) {
    return res.status(500).json({ message: 'Internal Server Error', error: error.toString() });
  }
}
