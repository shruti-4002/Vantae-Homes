import React, { useState, useEffect } from 'react';
import { formatPrice } from './utils/format';

export function CompareModal({ propertyIds, onClose, onCompareResult }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [data, setData] = useState(null);

  useEffect(() => {
    async function fetchCompare() {
      setLoading(true);
      setError(null);
      try {
        const res = await fetch('http://127.0.0.1:8000/api/ai/compare/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ property_ids: propertyIds }),
        });
        if (!res.ok) {
          const errData = await res.json();
          throw new Error(errData.detail || 'Comparison failed');
        }
        const result = await res.json();
        setData(result);
      } catch (e) {
        setError(e.message);
      } finally {
        setLoading(false);
      }
    }
    fetchCompare();
  }, [propertyIds]);

  if (loading) {
    return (
      <div className="fixed inset-0 bg-black/40 flex items-center justify-center">
        <div className="bg-white rounded-xl p-8 flex flex-col items-center gap-4">
          <div className="w-12 h-12 rounded-full bg-[var(--color-surface)] flex items-center justify-center"/>
          <p className="text-sm text-[var(--color-border)]">Loading comparison…</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="fixed inset-0 bg-black/40 flex items-center justify-center">
        <div className="bg-white rounded-xl p-8 flex flex-col items-center gap-4">
          <p className="text-red-600 text-sm">{error}</p>
          <button
            onClick={() => setError(null)}
            className="mt-2 bg-[var(--color-accent)] text-white rounded-lg px-4 py-2"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  if (!data) return null;

  // Build comparison table rows
  const rows = data.properties.map((prop) => ({
    price: formatPrice(prop.price),
    price_per_sqft: prop.price_per_sqft ? formatPrice(prop.price_per_sqft) : '—',
    bhk: prop.bhk,
    carpet_area: prop.carpet_area ? `${prop.carpet_area} sq ft` : '—',
    amenities: prop.amenities?.join(', ') || '—',
    locality: prop.locality || '—',
    ready_to_move: prop.ready_to_move ? 'Yes' : 'No',
  }));

  const summary = data.summary || {};

  return (
    <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
      <div className="bg-white rounded-2xl w-full max-w-2xl shadow-2xl overflow-hidden">
        {/* Close button */}
        <button
          onClick={() => {
            onClose();
          }}
          className="absolute top-3 right-3 text-[var(--color-border)] hover:text-[var(--color-accent)] rounded-full p-1"
        >
          ✕
        </button>

        {/* Side-by-side comparison table */}
        <div className="grid grid-cols-2 gap-6 p-6">
          {rows.map((row, i) => (
            <div key={i} className="bg-[var(--color-surface)] rounded-lg p-4">
              <h3 className="font-medium text-sm text-[var(--color-accent)] mb-2">
                Property {i + 1}
              </h3>
              <p className="tabular font-medium">{row.price}</p>
              <p className="text-[var(--color-border)] text-xs mb-2">Price/sqft: {row.price_per_sqft}</p>
              <p className="text-[var(--color-border)] text-xs">BHK: {row.bhk}</p>
              <p className="text-[var(--color-border)] text-xs">Carpet: {row.carpet_area}</p>
              <p className="text-[var(--color-border)] text-xs">Amenities: {row.amenities}</p>
              <p className="text-[var(--color-border)] text-xs">Locality: {row.locality}</p>
              <p className="text-[var(--color-border)] text-xs">Ready: {row.ready_to_move}</p>
            </div>
          ))}
        </div>

        {/* Summary card */}
        <div className="mt-6 p-6 bg-[var(--color-accent-tint)] rounded-xl">
          <h3 className="font-semibold text-[var(--color-accent)] mb-3">Summary</h3>
          <p className="text-[var(--color-border)] leading-relaxed">
            <span className="font-medium">Best for budget:</span> {summary.best_for_budget || '—'}{' '}
          </p>
          <p className="text-[var(--color-border)] leading-relaxed">
            <span className="font-medium">Best for space / living:</span> {summary.best_for_space_or_living || '—'}{' '}
          </p>
          <p className="text-[var(--color-border)] leading-relaxed">
            <span className="font-medium">Headline:</span> {summary.headline || '—'}
          </p>
          <p className="text-[var(--color-border)] leading-relaxed">
            <span className="font-medium">Summary:</span> {summary.summary || '—'}
          </p>
        </div>
      </div>
    </div>
  );
}
