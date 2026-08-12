module.exports = async function handler(req, res) {
  // CORS configuration
  res.setHeader('Access-Control-Allow-Credentials', true);
  res.setHeader('Access-Control-Allow-Origin', '*'); // Allows all origins, but can be restricted to 'https://ingama.onrender.com'
  res.setHeader('Access-Control-Allow-Methods', 'GET,OPTIONS,PATCH,DELETE,POST,PUT');
  res.setHeader(
    'Access-Control-Allow-Headers',
    'X-CSRF-Token, X-Requested-With, Accept, Accept-Version, Content-Length, Content-MD5, Content-Type, Date, X-Api-Version'
  );

  // Handle OPTIONS request for CORS preflight
  if (req.method === 'OPTIONS') {
    return res.status(200).end();
  }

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
        'Authorization': `Bearer ${token}`,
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
