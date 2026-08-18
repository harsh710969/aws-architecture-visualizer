import React, { useState } from 'react';

const API_ENDPOINT = "https://x8m1ogh73d.execute-api.us-east-1.amazonaws.com/prod/health";

export default function App() {
  const [active, setActive] = useState<string | null>(null);
  const [response, setResponse] = useState<string>("");

  const checkHealth = async (service: string) => {
    setActive(service);
    setResponse("Sending request packet... User Browser -> API Gateway -> Lambda -> " + service.toUpperCase());
    try {
      const res = await fetch(API_ENDPOINT, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ service })
      });
      const data = await res.json();
      setResponse(JSON.stringify(data, null, 2));
    } catch (err: any) {
      setResponse("Error matching path configuration context: " + err.message);
    }
  };

  return (
    <div style={{ padding: '2rem', background: '#0f172a', color: '#f8fafc', minHeight: '100vh', fontFamily: 'sans-serif' }}>
      <h1 style={{ color: '#f59e0b' }}>AWS SAA-C03 Interactive Minimal Dashboard</h1>
      <p style={{ color: '#94a3b8' }}>Active Request Flow Trace: {active ? `User -> API Gateway -> Lambda -> ${active.toUpperCase()}` : 'None'}</p>
      
      <div style={{ display: 'flex', gap: '1rem', margin: '2rem 0' }}>
        <button onClick={() => checkHealth('ec2')} style={{ padding: '1rem', background: '#1e3a8a', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' }}>Inspect EC2 Status</button>
        <button onClick={() => checkHealth('rds')} style={{ padding: '1rem', background: '#581c87', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' }}>Probe RDS Status</button>
        <button onClick={() => checkHealth('lambda')} style={{ padding: '1rem', background: '#7c2d12', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' }}>Audit Lambda Status</button>
      </div>

      <h2>Live JSON Payload Inspector</h2>
      <pre style={{ background: '#020617', padding: '1.5rem', borderRadius: '8px', color: '#34d399', overflowX: 'auto', border: '1px solid #334155' }}>
        {response || "// Click a diagnostic trigger button above to capture live cloud metrics..."}
      </pre>
    </div>
  );
}
