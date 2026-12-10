import { useEffect, useState } from 'react';
async function request(path, options) {
  const response = await fetch(`/api${path}`, options);
  if (!response.ok) throw new Error(`Request failed (${response.status})`);
  return response.status === 204 ? null : response.json();
}
export default function App() {
  const [items, setItems] = useState([]);
  const [name, setName] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    const controller = new AbortController();
    request('/items', { signal: controller.signal }).then(setItems).catch(e => {
      if (e.name !== 'AbortError') setError(e.message);
    });
    return () => controller.abort();
  }, []);
  async function add(event) {
    event.preventDefault(); setBusy(true); setError('');
    try {
      const item = await request('/items', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name }) });
      setItems(current => [item, ...current]); setName('');
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  }
  async function remove(id) {
    setBusy(true); setError('');
    try { await request(`/items/${id}`, { method: 'DELETE' }); setItems(current => current.filter(i => i.id !== id)); }
    catch (e) { setError(e.message); } finally { setBusy(false); }
  }
  return <main className="container py-5" style={{ maxWidth: 760 }}>
    <span className="badge text-bg-primary mb-3">FastAPI + React</span>
    <h1>Build your next app.</h1><p className="lead text-secondary">A PostgreSQL-backed starter with Bootstrap and a clear MVC structure.</p>
    {error && <div className="alert alert-danger" role="alert">{error}</div>}
    <section className="card mt-4"><div className="card-body">
      <h2 className="h5">Example items</h2><form onSubmit={add} className="d-flex gap-2 mb-3">
        <label htmlFor="name" className="visually-hidden">Item name</label>
        <input id="name" className="form-control" value={name} onChange={e => setName(e.target.value)} maxLength={200} placeholder="Add an item" required />
        <button className="btn btn-primary" disabled={busy || !name.trim()}>Add</button>
      </form><ul className="list-group">{items.map(item => <li key={item.id} className="list-group-item d-flex justify-content-between align-items-center">
        {item.name}<button className="btn btn-sm btn-outline-danger" disabled={busy} aria-label={`Delete ${item.name}`} onClick={() => remove(item.id)}>Delete</button>
      </li>)}</ul>{!items.length && <p className="text-secondary mb-0">No items yet.</p>}
    </div></section>
  </main>;
}
