import React, { useState } from 'react';
import { formatPrice } from './utils/format';
import { MapPanel } from './MapPanel';
import { Navbar } from './Navbar';
import { CompareModal } from './CompareModal';

/* ---------- HomePage ---------- */
export function HomePage() {
  const [city, setCity] = useState('');
  const [mode, setMode] = useState('buy'); // buy | rent
  const [bhk, setBhk] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [results, setResults] = useState([]);
  const [compareIds, setCompareIds] = useState([]);
  const [view, setView] = useState('grid'); // grid | map
  const [openCompareModal, setOpenCompareModal] = useState(false);

  async function handleSearch(e) {
    e.preventDefault();
    try {
      const res = await fetch('http://127.0.0.1:8000/api/ai/search/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          city,
          mode,
          bhk,
          query: searchQuery,
        }),
      });
      const data = await res.json();
      setResults(data.results || []);
    } catch (err) {
      alert('Search failed');
    }
  }

  function toggleCompare(id) {
    if (compareIds.includes(id)) {
      setCompareIds(compareIds.filter((i) => i !== id));
    } else {
      if (compareIds.length < 2) {
        setCompareIds([...compareIds, id]);
      } else {
        // replace oldest
        setCompareIds([compareIds[1], id]);
      }
    }
  }

  const filtered = results;

  return (
    <div className="min-h-screen bg-[var(--color-surface)]">
      <Navbar />

      {/* Search / Filter bar */}
      <section className="pt-16 pb-4 max-w-7xl mx-auto px-6">
        <form onSubmit={handleSearch} className="flex flex-col sm:flex-row gap-4 max-w-2xl">
          <select
            value={city}
            onChange={(e) => setCity(e.target.value)}
            className="border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm bg-white"
          >
            <option value="">City</option>
            <option value="mumbai">Mumbai</option>
            <option value="bangalore">Bangalore</option>
            <option value="delhi">Delhi</option>
          </select>

          <select
            value={mode}
            onChange={(e) => setMode(e.target.value)}
            className="border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm bg-white"
          >
            <option value="buy">Buy</option>
            <option value="rent">Rent</option>
          </select>

          <select
            value={bhk}
            onChange={(e) => setBhk(e.target.value)}
            className="border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm bg-white"
          >
            <option value="">BHK</option>
            <option value="1">1 BHK</option>
            <option value="2">2 BHK</option>
            <option value="3">3 BHK</option>
          </select>

          <input
            type="text"
            placeholder="Search properties..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="flex-1 border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm"
          />

          <button type="submit" className="bg-[var(--color-accent)] text-white rounded-lg px-4 py-2 text-sm font-medium hover:bg-[var(--color-accent-hover)]">
            Search
          </button>
        </form>

        {/* Filter chips + result count + segmented toggle */}
        <div className="flex flex-wrap gap-2 mt-4">
          {/* removable filter chips would go here */}
        </div>

        <div className="flex items-center justify-between mt-4">
          <span className="text-sm text-[var(--color-border)]">
            {filtered.length} results
          </span>

          <div className="flex gap-2">
            <button
              onClick={() => setView('grid')}
              className={`px-3 py-1.5 rounded-lg text-sm border ${view === 'grid' ? 'bg-[var(--color-accent)] text-white border-[var(--color-accent)]' : 'border-[var(--color-border)] text-[var(--color-border)]'}`}
            >
              Grid
            </button>
            <button
              onClick={() => setView('map')}
              className={`px-3 py-1.5 rounded-lg text-sm border ${view === 'map' ? 'bg-[var(--color-accent)] text-white border-[var(--color-accent)]' : 'border-[var(--color-border)] text-[var(--color-border)]'}`}
            >
              Map
            </button>
          </div>
        </div>
      </section>

      {/* Results section */}
      <section className="max-w-7xl mx-auto px-6">
        {view === 'grid' && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 py-6">
            {filtered.map((prop) => (
              <div
                key={prop.slug}
                className="aspect-[4/3] rounded-xl bg-white border border-[var(--color-border)] overflow-hidden hover:shadow-lg hover:transition-shadow"
              >
                <img
                  src={prop.coverImage}
                  alt={prop.title}
                  className="w-full h-48 object-cover"
                  onError={(e) => {
                    e.target.src = 'data:image/svg+xml;charset=UTF-8,%3Csvg%20width%3D%22200%22%20height%3D%22150%22%20viewBox%3D%220%200%20200%20150%22%20fill%3D%22none%22%20xmlns%3D%22http://www.w3.org/2000/svg%22%3E%3Crect%20width%3D%22200%22%20height%3D%22150%22%20fill%3D%22%23E5E7EB%22/%3E%3C/svg%3E';
                  }}
                />
                <div className="p-4">
                  <h3 className="font-medium text-sm line-clamp-2">{prop.title}</h3>
                  <p className="text-[var(--color-border)] text-xs mb-2">
                    {prop.city}, {prop.bhk} BHK
                  </p>
                  <p className="tabular font-medium text-[var(--color-accent)]">
                    {formatPrice(prop.price)}
                  </p>
                  <div className="flex items-center justify-between pt-2">
                    <label className="flex items-center gap-1.5 text-xs text-[var(--color-border)]">
                      <input
                        type="checkbox"
                        checked={compareIds.includes(prop.slug)}
                        onChange={() => toggleCompare(prop.slug)}
                        className="rounded border-[var(--color-border)]"
                      />
                      Compare
                    </label>
                    <span className="text-xs text-[var(--color-border)]">
                      {prop.tags?.slice(0, 2).map((t) => (
                        <span key={t} className="ml-1 bg-[var(--color-accent-tint)] text-[var(--color-accent)] rounded px-1.5 py-0.5 text-xs">
                          {t}
                        </span>
                      ))}
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {view === 'map' && (
          <div className="grid grid-cols-1 gap-6">
            {/* scrollable cards left */}
            <div className="space-y-6">
              {filtered.map((prop) => (
                <div
                  key={prop.slug}
                  className="aspect-[4/3] rounded-xl bg-white border border-[var(--color-border)] overflow-hidden hover:shadow-lg hover:transition-shadow"
                >
                  <img
                    src={prop.coverImage}
                    alt={prop.title}
                    className="w-full h-48 object-cover"
                    onError={(e) => {
                      e.target.src = 'data:image/svg+xml;charset=UTF-8,%3Csvg%20width%3D%22200%22%20height%3D%22150%22%20viewBox%3D%220%200%20200%20150%22%20fill%3D%22none%22%20xmlns%3D%22http://www.w3.org/2000/svg%22%3E%3Crect%20width%3D%22200%22%20height%3D%22150%22%20fill%3D%22%23E5E7EB%22/%3E%3C/svg%3E';
                    }}
                  />
                  <div className="p-3">
                    <h3 className="font-medium text-sm line-clamp-2">{prop.title}</h3>
                    <p className="text-[var(--color-border)] text-xs">{prop.city}, {prop.bhk} BHK</p>
                    <p className="tabular font-medium text-[var(--color-accent)]">{formatPrice(prop.price)}</p>
                    <div className="flex items-center justify-between pt-2">
                      <label className="flex items-center gap-1.5 text-xs text-[var(--color-border)]">
                        <input
                          type="checkbox"
                          checked={compareIds.includes(prop.slug)}
                          onChange={() => toggleCompare(prop.slug)}
                          className="rounded border-[var(--color-border)]"
                        />
                        Compare
                      </label>
                      <span className="text-xs text-[var(--color-border)]">
                        {prop.tags?.slice(0, 2).map((t) => (
                          <span key={t} className="ml-1 bg-[var(--color-accent-tint)] text-[var(--color-accent)] rounded px-1.5 py-0.5 text-xs">
                            {t}
                          </span>
                        ))}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {/* sticky MapPanel right */}
            <MapPanel
              locations={filtered.map((p) => ({
                lat: p.lat || 20.5937,
                lng: p.lng || 78.9629,
                price: formatPrice(p.price),
                slug: p.slug,
              }))}
            />
          </div>
        )}
      </section>

      {/* Floating compare tray & modal */}
      {compareIds.length >= 2 && compareIds.length <= 3 && (
        <div className="fixed bottom-1/2 -bottom-6 left-1/2 -left-6 flex items-center gap-3">
          {/* Mini thumbnails + title pills */}
          <div className="flex flex-col items-center gap-1 text-sm">
            {compareIds.map((id, i) => {
              const prop = filtered.find((p) => p.slug === id);
              if (!prop) return null;
              return (
                <div key={id} className="flex items-center gap-1 bg-[var(--color-surface)] rounded-lg px-2 py-1">
                  <img
                    src={prop.coverImage}
                    alt={prop.title}
                    className="w-4 h-4 rounded object-cover"
                    onError={(e) => {
                      e.target.src = 'data:image/svg+xml;charset=UTF-8,%3Csvg%20width%3D%228%22%20height%3D%228%22%20viewBox%3D%220%200%208%208%22%20fill%3D%22none%22%20xmlns%3D%22http://www.w3.org/2000/svg%22%3E%3Crect%20width%3D%228%22%20height%3D%228%22%20fill%3D%22%23E5E7EB%22/%3E%3C/svg%3E';
                    }}
                  />
                  <span className="tabular">{prop.title.split(' ')[0]}</span>
                </div>
              );
            })}
            {/* Clear button */}
            <button
              onClick={() => setCompareIds([])}
              className="bg-transparent text-[var(--color-border)] hover:text-red-600 px-2 py-0.5 rounded text-xs"
            >
              Clear
            </button>
          </div>
          {/* Solid #1D6FEB Compare button */}
          <button
            onClick={() => setOpenCompareModal(true)}
            className="bg-[var(--color-accent)] text-white rounded-full px-4 py-1.5 text-sm font-medium shadow-outline hover:bg-[var(--color-accent-hover)]"
          >
            Compare
          </button>
        </div>
      )}

      {/* Compare Modal */}
      {openCompareModal && (
        <CompareModal
          propertyIds={compareIds}
          onClose={() => setOpenCompareModal(false)}
        />
      )}
    </div>
  );
}
