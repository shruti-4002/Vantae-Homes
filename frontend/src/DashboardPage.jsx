import React, { useState, useEffect } from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend,
} from 'recharts';

/* ---------- Helpers ---------- */
const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api';

async function fetchJSON(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) {
    throw new Error(`HTTP ${res.status}`);
  }
  return res.json();
}

/* ---------- Login ---------- */
function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  const handleDemo = () => {
    const demoEmail = import.meta.env.VITE_DEMO_AGENT_EMAIL;
    const demoPass = import.meta.env.VITE_DEMO_AGENT_PASSWORD;
    if (demoPass) {
      setEmail(demoEmail);
      setPassword(demoPass);
    } else {
      // If env password is empty, focus password field
      setPassword('');
      document.querySelector('input[type="password"]')?.focus();
    }
  };

  const handleSignIn = async (e) => {
    e.preventDefault();
    try {
      // mock auth
      localStorage.setItem('token', 'fake-token');
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="min-h-screen bg-white flex items-center justify-center">
      <div className="w-full max-w-md bg-white border border-[var(--color-border)] rounded-xl p-8 shadow-sm">
        <h2 className="text-2xl font-bold text-center mb-2">Sign in</h2>
        <form onSubmit={handleSignIn} className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-1">Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-1">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm"
            />
          </div>
          <button
            type="submit"
            className="w-full bg-[var(--color-accent)] text-white rounded-lg py-2 text-sm font-medium hover:bg-[var(--color-accent-hover)]"
          >
            Sign in
          </button>
          <button
            type="button"
            onClick={handleDemo}
            className="w-full border border-[var(--color-border)] rounded-lg py-2 text-sm text-[var(--color-border)] hover:bg-[var(--color-surface)]"
          >
            Use demo account
          </button>
        </form>
      </div>
    </div>
  );
}

/* ---------- Main Dashboard ---------- */
export function DashboardPage() {
  const token = localStorage.getItem('token');
  if (!token) {
    return <Login />;
  }

  return <Dashboard />;
}

function Dashboard() {
  const [overview, setOverview] = useState(null);
  const [leads, setLeads] = useState([]);
  const [visits, setVisits] = useState([]);
  const [tab, setTab] = useState('leads'); // leads | visits | brochures | add

  useEffect(() => {
    async function load() {
      try {
        const [ov, ld, v] = await Promise.all([
          fetchJSON(`${API_BASE}/dashboard/overview/`),
          fetchJSON(`${API_BASE}/dashboard/leads/`),
          fetchJSON(`${API_BASE}/dashboard/visits/`),
        ]);
        setOverview(ov);
        setLeads(ld);
        setVisits(v);
      } catch (e) {
        console.error(e);
      }
    }
    load();
  }, []);

  // KPI cards
  const kpis = overview ? overview.kpis : null;

  // Listings by city for BarChart
  const listingsByCity = overview?.listings_by_city || [];

  // Leads by priority for PieChart
  const leadsByPriority = leads.reduce((acc, l) => {
    const p = l.priority || 'Warm';
    acc[p] = (acc[p] || 0) + 1;
    return acc;
  }, {});

  // Helper to update lead status
  const updateLeadStatus = async (id, status) => {
    try {
      await fetch(`${API_BASE}/dashboard/leads/${id}/`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status }),
      });
      setLeads((prev) =>
        prev.map((l) => (l.id === id ? { ...l, status } : l))
      );
    } catch (e) {
      console.error(e);
    }
  };

  // Confirm / Cancel visit
  const updateVisitStatus = async (id, status) => {
    try {
      await fetch(`${API_BASE}/dashboard/visits/${id}/`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status }),
      });
      setVisits((prev) =>
        prev.map((v) => (v.id === id ? { ...v, status } : v))
      );
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div className="min-h-screen bg-white">
      {/* Header */}
      <header className="border-b border-[var(--color-border)] bg-white sticky top-0 z-10">
        <div className="max-w-[1200px] mx-auto px-6 py-4 flex items-center justify-between">
          <h1 className="text-2xl font-semibold">Insights & Operations</h1>
          <button
            className="px-4 py-2 border border-[var(--color-border)] rounded-lg text-sm hover:bg-[var(--color-surface)]"
            onClick={() => localStorage.removeItem('token')}
          >
            Sign out
          </button>
        </div>
      </header>

      <div className="max-w-[1200px] mx-auto px-6 py-8 space-y-8">
        {/* KPI cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {kpis && (
            <>
              <div className="bg-white border border-[var(--color-border)] rounded-lg p-4">
                <p className="text-sm text-[var(--color-border)]">Total Listings</p>
                <p className="tabular text-2xl font-semibold">{kpis.total_listings}</p>
              </div>
              <div className="bg-white border border-[var(--color-border)] rounded-lg p-4">
                <p className="text-sm text-[var(--color-border)]">Active Leads</p>
                <p className="tabular text-2xl font-semibold">{kpis.active_leads}</p>
              </div>
              <div className="bg-white border border-[var(--color-border)] rounded-lg p-4">
                <p className="text-sm text-[var(--color-border)]">Hot Leads</p>
                <p className="tabular text-2xl font-semibold">{kpis.hot_leads}</p>
              </div>
              <div className="bg-white border border-[var(--color-border)] rounded-lg p-4">
                <p className="text-sm text-[var(--color-border)]">Upcoming Visits</p>
                <p className="tabular text-2xl font-semibold">{kpis.upcoming_visits}</p>
              </div>
            </>
          )}
        </div>

        {/* Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-white border border-[var(--color-border)] rounded-lg p-4">
            <h3 className="font-medium mb-4">Listings by City</h3>
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={listingsByCity}>
                <XAxis dataKey="city" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#1D6FEB" />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="bg-white border border-[var(--color-border)] rounded-lg p-4">
            <h3 className="font-medium mb-4">Leads by Priority</h3>
            <ResponsiveContainer width="100%" height={250}>
              <PieChart>
                <Pie data={Object.entries(leadsByPriority).map(([name, value]) => ({ name, value }))} dataKey="value" nameKey="name" innerRadius={50} outerRadius={80}>
                  {(Object.entries(leadsByPriority).map(([_, value]) => (
                    <Cell key={value} fill="#1D6FEB" />
                  )))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Tabs & tables */}
        <div className="bg-white border border-[var(--color-border)] rounded-lg p-4">
          <div className="flex gap-4 border-b border-[var(--color-border)] mb-4">
            {['leads', 'visits', 'brochures', 'add'].map((t) => (
              <button
                key={t}
                className={`px-3 py-2 text-sm font-medium ${
                  tab === t ? 'border-b-2 border-[var(--color-accent)] text-[var(--color-accent)]' : 'text-[var(--color-border)]'
                }`}
                onClick={() => setTab(t)}
              >
                {t.charAt(0).toUpperCase() + t.slice(1)}
              </button>
            ))}
          </div>

          {tab === 'leads' && (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left border-b border-[var(--color-border)]">
                    <th className="py-2">Name</th>
                    <th className="py-2">Property</th>
                    <th className="py-2">Score</th>
                    <th className="py-2">Reason</th>
                    <th className="py-2">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {leads.map((l) => (
                    <tr key={l.id} className="border-b border-[var(--color-border)]">
                      <td className="py-2">{l.name}</td>
                      <td className="py-2">{l.property}</td>
                      <td className="py-2">
                        <span className={`rounded-full px-2 py-0.5 text-xs ${
                          l.priority === 'Hot'
                            ? 'bg-[var(--color-accent-tint)] text-[var(--color-accent)]'
                            : l.priority === 'Warm'
                              ? 'bg-[var(--color-surface)] text-[var(--color-border)]'
                              : 'bg-[var(--color-surface)] text-[var(--color-border)]'
                        }`}>
                          {l.priority || 'Cold'}
                        </span>
                      </td>
                      <td className="py-2">{l.score_reason || '—'}</td>
                      <td className="py-2">
                        <select
                          value={l.status || 'New'}
                          onChange={(e) => updateLeadStatus(l.id, e.target.value)}
                          className="border border-[var(--color-border)] rounded-lg px-2 py-1 text-sm"
                        >
                          <option>New</option>
                          <option>Contacted</option>
                          <option>Converted</option>
                          <option>Rejected</option>
                        </select>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {tab === 'visits' && (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left border-b border-[var(--color-border)]">
                    <th className="py-2">Date</th>
                    <th className="py-2">Slot</th>
                    <th className="py-2">Visitor</th>
                    <th className="py-2">Property</th>
                    <th className="py-2">Status</th>
                    <th className="py-2">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {visits.map((v) => (
                    <tr key={v.id} className="border-b border-[var(--color-border)]">
                      <td className="py-2">{v.date}</td>
                      <td className="py-2">{v.slot}</td>
                      <td className="py-2">{v.visitor}</td>
                      <td className="py-2">{v.property}</td>
                      <td className="py-2">
                        <span className={`rounded-full px-2 py-0.5 text-xs ${
                          v.status === 'Confirmed'
                            ? 'bg-[var(--color-accent-tint)] text-[var(--color-accent)]'
                            : v.status === 'Cancelled'
                              ? 'bg-red-100 text-red-700'
                              : 'bg-[var(--color-surface)] text-[var(--color-border)]'
                        }`}>
                          {v.status}
                        </span>
                      </td>
                      <td className="py-2">
                        {v.status !== 'Confirmed' && v.status !== 'Cancelled' && (
                          <span className="flex gap-2">
                            <button
                              onClick={() => updateVisitStatus(v.id, 'Confirmed')}
                              className="bg-[var(--color-accent)] text-white rounded-lg px-2 py-1 text-xs hover:bg-[var(--color-accent-hover)]"
                            >
                              Confirm
                            </button>
                            <button
                              onClick={() => updateVisitStatus(v.id, 'Cancelled')}
                              className="border border-[var(--color-border)] text-[var(--color-border)] rounded-lg px-2 py-1 text-xs"
                            >
                              Cancel
                            </button>
                          </span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {tab === 'brochures' && (
            <div>
              <p className="text-sm text-[var(--color-border)] mb-2">
                Select a property and upload a PDF brochure.
              </p>
              <select
                defaultValue=""
                className="border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm mb-2"
              >
                <option value="">Select property</option>
                {overview?.properties?.map((p) => (
                  <option key={p.slug || p.id} value={p.slug || p.id}>
                    {p.title || p.name}
                  </option>
                ))}
              </select>
              <input
                type="file"
                accept="application/pdf"
                className="hidden"
                id="brochureFile"
              />
              <label
                htmlFor="brochureFile"
                className="inline-block border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm cursor-pointer hover:bg-[var(--color-surface)]"
              >
                Choose PDF
              </label>
              <button
                className="ml-2 bg-[var(--color-accent)] text-white rounded-lg px-4 py-2 text-sm hover:bg-[var(--color-accent-hover)]"
                onClick={async () => {
                  const fileInput = document.getElementById('brochureFile');
                  const file = fileInput?.files?.[0];
                  if (!file) return;
                  const propertySlug = document.querySelector('select')?.value;
                  if (!propertySlug) {
                    alert('Select a property');
                    return;
                  }
                  const form = new FormData();
                  form.append('file', file);
                  try {
                    await fetch(`${API_BASE}/dashboard/properties/${propertySlug}/documents/`, {
                      method: 'POST',
                      body: form,
                    });
                    alert('Brochure uploaded');
                  } catch (e) {
                    console.error(e);
                  }
                }}
              >
                Upload
              </button>
            </div>
          )}

          {tab === 'add' && <AddPropertyModal />}
        </div>
      </div>
    </div>
  );
}

/* ---------- Add Property Modal ---------- */
function AddPropertyModal() {
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({
    title: '',
    city: '',
    price: '',
    bhk: '',
  });

  return (
    <div>
      <button
        onClick={() => setOpen(true)}
        className="bg-[var(--color-accent)] text-white rounded-lg px-4 py-2 text-sm hover:bg-[var(--color-accent-hover)]"
      >
        Add Property
      </button>
      {open && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 w-full max-w-md">
            <h3 className="font-semibold mb-4">Add Property</h3>
            <form
              onSubmit={async (e) => {
                e.preventDefault();
                try {
                  await fetch(`${API_BASE}/dashboard/properties/`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(form),
                  });
                  alert('Property added');
                  setOpen(false);
                } catch (err) {
                  console.error(err);
                }
              }}
            >
              <input
                type="text"
                placeholder="Title"
                value={form.title}
                onChange={(e) => setForm({ ...form, title: e.target.value })}
                className="w-full border border-[var(--color-border)] rounded-lg px-3 py-2 mb-2 text-sm"
              />
              <input
                type="text"
                placeholder="City"
                value={form.city}
                onChange={(e) => setForm({ ...form, city: e.target.value })}
                className="w-full border border-[var(--color-border)] rounded-lg px-3 py-2 mb-2 text-sm"
              />
              <input
                type="number"
                placeholder="Price"
                value={form.price}
                onChange={(e) => setForm({ ...form, price: e.target.value })}
                className="w-full border border-[var(--color-border)] rounded-lg px-3 py-2 mb-2 text-sm"
              />
              <input
                type="text"
                placeholder="BHK"
                value={form.bhk}
                onChange={(e) => setForm({ ...form, bhk: e.target.value })}
                className="w-full border border-[var(--color-border)] rounded-lg px-3 py-2 mb-2 text-sm"
              />
              <button
                type="submit"
                className="w-full bg-[var(--color-accent)] text-white rounded-lg py-2 text-sm hover:bg-[var(--color-accent-hover)]"
              >
                Save
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
