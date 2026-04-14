const API_URL = 'http://localhost:8000';

export async function chatWithRAG(question) {
  const response = await fetch(`${API_URL}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      question: question,
      k: 2
    })
  });

  if (!response.ok) {
    throw new Error(`Erreur API: ${response.statusText}`);
  }

  return await response.json();
}

export async function healthCheck() {
  const response = await fetch(`${API_URL}/health`);
  return await response.json();
}
