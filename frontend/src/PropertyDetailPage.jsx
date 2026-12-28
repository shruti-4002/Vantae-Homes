import React, { useState, useEffect, useCallback } from 'react';
import { useParams } from 'react-router-dom';
import { formatPrice } from './utils/format';

/* ---------- Mock data ---------- */
const mockProperty = {
  slug: 'demo-property',
  title: 'Vantae Homes – Premium 3 BHK in Koramangala',
  subtitle: 'Ready-to-move • Verified RERA • 2,100 sq ft',
  images: [
    'https://images.unsplash.com/photo-1600596542815-ffad4c1539a9?auto=format&fit=crop&w=800&q=80',
    'https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=800&q=80',
    'https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea?auto=format&fit=crop&w=800&q=80',
    'https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=800&q=80',
    'https://images.unsplash.com/photo-1600573472591-ee6b68d14c68?auto=format&fit=crop&w=800&q=80',
  ],
  amenities: [
    'Swimming Pool',
    'Gym',
    'Clubhouse',
    '24/7 Security',
    'Power Backup',
    'Parking',
  ],
  about:
    'A premium 3 BHK apartment located in the heart of Koramangala, featuring modern interiors and a vibrant community. The property is fully verified with RERA registration and ready for immediate occupancy.',
  units: [
    {
      id: 'unit-1',
      photo: 'https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=400&q=80',
      specs: '3 BHK • 2,100 sq ft • 2 Bath',
      price: 14500000,
    },
    {
      id: 'unit-2',
      photo: 'https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=400&q=80',
      specs: '3 BHK • 2,250 sq ft • 2 Bath',
      price: 15500000,
    },
  ],
};

/* ---------- PropertyDetailPage ---------- */
export function PropertyDetailPage() {
  const { slug } = useParams();
  const [property] = useState(mockProperty);
  const [currentImageIndex, setCurrentImageIndex] = useState(0);
  const [lightboxOpen, setLightboxOpen] = useState(false);
  const [activeTab, setActiveTab] = useState('lease'); // lease | emi
  const [bookingUnit, setBookingUnit] = useState(null);
  const [bookingDate, setBookingDate] = useState('');
  const [bookingName, setBookingName] = useState('');
  const [bookingPhone, setBookingPhone] = useState('');
  const [bookingStatus, setBookingStatus] = useState(null); // success | conflict
  const [emiPrincipal, setEmiPrincipal] = useState(property.units[0].price);
  const [emiRate, setEmiRate] = useState(8.5);
  const [emiTenure, setEmiTenure] = useState(240);
  const [availableSlots, setAvailableSlots] = useState([]);
  const [selectedSlot, setSelectedSlot] = useState(null);

  // Fetch availability
  useEffect(() => {
    // Mock fetch
    setAvailableSlots(['10:00 AM', '11:00 AM', '02:00 PM', '04:00 PM']);
  }, [slug]);

  // Keyboard navigation for lightbox
  const handleKeyDown = useCallback(
    (e) => {
      if (!lightboxOpen) return;
      if (e.key === 'ArrowLeft') {
        setCurrentImageIndex((i) => (i === 0 ? property.images.length - 1 : i - 1));
      } else if (e.key === 'ArrowRight') {
        setCurrentImageIndex((i) => (i === property.images.length - 1 ? 0 : i + 1));
      } else if (e.key === 'Escape') {
        setLightboxOpen(false);
      }
    },
    [lightboxOpen, property.images.length]
  );

  useEffect(() => {
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [handleKeyDown]);

  // EMI calculation
  const emi = calculateEMI(emiPrincipal, emiRate, emiTenure);
  const totalCost = emi * emiTenure;
  const totalInterest = totalCost - emiPrincipal;

  // booking handler
  async function handleBook(e) {
    e.preventDefault();
    // Mock booking: simulate success or conflict
    if (bookingName && bookingPhone && bookingDate && bookingUnit) {
      setBookingStatus('success');
    } else {
      setBookingStatus('conflict');
    }
  }

  // doc-qa handler
  async function handleDocQA(question) {
    // Mock: call API
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/properties/${slug}/doc-qa/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question }),
      });
      const data = await res.json();
      alert(JSON.stringify(data));
    } catch (err) {
      alert('Doc QA failed');
    }
  }

  return (
    <div className="min-h-screen bg-white">
      <div className="max-w-[1120px] mx-auto px-6 py-8">
        {/* Title + subtitle + pills */}
        <header className="text-center mb-8">
          <h1 className="text-3xl font-bold mb-2">{property.title}</h1>
          <p className="text-[var(--color-border)] mb-4">{property.subtitle}</p>
          <div className="flex justify-center gap-2">
            <span className="px-3 py-1 bg-[var(--color-accent-tint)] text-[var(--color-accent)] rounded-full text-xs font-medium">
              Verified
            </span>
            <span className="px-3 py-1 bg-[var(--color-surface)] text-[var(--color-border)] rounded-full text-xs font-medium">
              Demo RERA
            </span>
          </div>
        </header>

        {/* Photo mosaic */}
        <section className="mb-8">
          <div className="relative h-[380px] rounded-xl overflow-hidden grid grid-cols-12">
            {/* Large left */}
            <div className="col-span-6 row-span-2 relative">
              <img
                src={property.images[currentImageIndex]}
                alt={property.title}
                className="w-full h-full object-cover"
                onClick={() => setLightboxOpen(true)}
                onError={(e) => {
                  e.target.src = 'data:image/svg+xml;charset=UTF-8,%3Csvg%20width%3D%22400%22%20height%3D%22380%22%20viewBox%3D%220%200%20400%20380%22%20fill%3D%22none%22%20xmlns%3D%22http://www.w3.org/2000/svg%22%3E%3Crect%20width%3D%22400%22%20height%3D%22380%22%20fill%3D%22%23E5E7EB%22/%3E%3C/svg%3E';
                }}
              />
              <button
                className="absolute left-2 top-1/2 -translate-y-1/2 bg-white/80 rounded-full p-2 shadow"
                onClick={() => setCurrentImageIndex((i) => (i === 0 ? property.images.length - 1 : i - 1))}
              >
                ‹
              </button>
              <button
                className="absolute right-2 top-1/2 -translate-y-1/2 bg-white/80 rounded-full p-2 shadow"
                onClick={() => setCurrentImageIndex((i) => (i === property.images.length - 1 ? 0 : i + 1))}
              >
                ›
              </button>
            </div>
            {/* 2x2 right */}
            <div className="col-span-6 grid grid-cols-2 gap-1">
              {property.images.slice(1, 5).map((img, idx) => (
                <div key={idx} className="relative">
                  <img
                    src={img}
                    alt={property.title}
                    className="w-full h-[190px] object-cover cursor-pointer"
                    onClick={() => {
                      setCurrentImageIndex(idx + 1);
                      setLightboxOpen(true);
                    }}
                    onError={(e) => {
                      e.target.src = 'data:image/svg+xml;charset=UTF-8,%3Csvg%20width%3D%22200%22%20height%3D%22190%22%20viewBox%3D%220%200%20200%20190%22%20fill%3D%22none%22%20xmlns%3D%22http://www.w3.org/2000/svg%22%3E%3Crect%20width%3D%22200%22%20height%3D%22190%22%20fill%3D%22%23E5E7EB%22/%3E%3C/svg%3E';
                    }}
                  />
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Two-column section */}
        <section className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-12">
          {/* Left column (2/3) */}
          <div className="lg:col-span-2 space-y-8">
            {/* Amenities 2x3 grid */}
            <div>
              <h2 className="text-xl font-semibold mb-4">Amenities</h2>
              <div className="grid grid-cols-2 gap-4">
                {property.amenities.map((a) => (
                  <div
                    key={a}
                    className="flex items-center gap-2 p-3 bg-[var(--color-surface)] rounded-lg"
                  >
                    <span className="w-2 h-2 bg-[var(--color-accent)] rounded-full" />
                    <span className="text-sm">{a}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* About prose */}
            <div>
              <h2 className="text-xl font-semibold mb-4">About</h2>
              <p className="text-[var(--color-border)] leading-relaxed">
                {property.about}
              </p>
            </div>

            {/* Tabbed card */}
            <div className="border border-[var(--color-border)] rounded-xl overflow-hidden">
              <div className="flex border-b border-[var(--color-border)]">
                <button
                  className={`flex-1 py-3 text-center text-sm font-medium ${
                    activeTab === 'lease'
                      ? 'bg-[var(--color-accent-tint)] text-[var(--color-accent)]'
                      : 'text-[var(--color-border)]'
                  }`}
                  onClick={() => setActiveTab('lease')}
                >
                  Ask about lease & rules
                </button>
                <button
                  className={`flex-1 py-3 text-center text-sm font-medium ${
                    activeTab === 'emi'
                      ? 'bg-[var(--color-accent-tint)] text-[var(--color-accent)]'
                      : 'text-[var(--color-border)]'
                  }`}
                  onClick={() => setActiveTab('emi')}
                >
                  EMI & Move-in Estimator
                </button>
              </div>

              <div className="p-6">
                {activeTab === 'lease' && (
                  <div>
                    <div className="flex flex-wrap gap-2 mb-4">
                      <button
                        className="px-3 py-1.5 bg-[var(--color-accent-tint)] text-[var(--color-accent)] rounded-full text-xs"
                        onClick={() => handleDocQA('What are the lease terms?')}
                      >
                        Lease terms
                      </button>
                      <button
                        className="px-3 py-1.5 bg-[var(--color-accent-tint)] text-[var(--color-accent)] rounded-full text-xs"
                        onClick={() => handleDocQA('What are the house rules?')}
                      >
                        House rules
                      </button>
                      <button
                        className="px-3 py-1.5 bg-[var(--color-accent-tint)] text-[var(--color-accent)] rounded-full text-xs"
                        onClick={() => handleDocQA('What is the deposit amount?')}
                      >
                        Deposit
                      </button>
                    </div>
                    <p className="text-sm text-[var(--color-border)]">
                      Ask a question about the lease or rules and we’ll fetch the relevant
                      quoted source snippets.
                    </p>
                  </div>
                )}

                {activeTab === 'emi' && (
                  <div>
                    <div className="space-y-4">
                      <div>
                        <label className="block text-sm font-medium mb-2">
                          Loan amount
                        </label>
                        <input
                          type="range"
                          min={1000000}
                          max={30000000}
                          step={100000}
                          value={emiPrincipal}
                          onChange={(e) => setEmiPrincipal(Number(e.target.value))}
                          className="w-full"
                        />
                        <span className="tabular text-sm">
                          {formatPrice(emiPrincipal)}
                        </span>
                      </div>
                      <div>
                        <label className="block text-sm font-medium mb-2">
                          Interest rate (% p.a.)
                        </label>
                        <input
                          type="range"
                          min={6}
                          max={15}
                          step={0.1}
                          value={emiRate}
                          onChange={(e) => setEmiRate(Number(e.target.value))}
                          className="w-full"
                        />
                        <span className="tabular text-sm">{emiRate}%</span>
                      </div>
                      <div>
                        <label className="block text-sm font-medium mb-2">
                          Tenure (months)
                        </label>
                        <input
                          type="range"
                          min={12}
                          max={360}
                          step={12}
                          value={emiTenure}
                          onChange={(e) => setEmiTenure(Number(e.target.value))}
                          className="w-full"
                        />
                        <span className="tabular text-sm">{emiTenure} months</span>
                      </div>
                    </div>

                    <div className="mt-6 space-y-2">
                      <div className="flex justify-between">
                        <span className="text-sm text-[var(--color-border)]">EMI</span>
                        <span className="tabular font-semibold">
                          {formatPrice(emi)}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-sm text-[var(--color-border)]">Total cost</span>
                        <span className="tabular font-semibold">
                          {formatPrice(totalCost)}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-sm text-[var(--color-border)]">Total interest</span>
                        <span className="tabular font-semibold">
                          {formatPrice(totalInterest)}
                        </span>
                      </div>
                      {/* live breakdown bar */}
                      <div className="mt-4 h-2 rounded-full bg-[var(--color-surface)] overflow-hidden">
                        <div
                          className="h-full bg-[var(--color-accent)]"
                          style={{ width: `${(emiPrincipal / totalCost) * 100}%` }}
                        />
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Right column (1/3) sticky booking card */}
          <div className="lg:col-span-1">
            <div className="sticky top-24 border border-[var(--color-booking-border)] rounded-xl p-6 bg-white shadow-sm">
              <h3 className="text-lg font-semibold mb-4">Book a site visit</h3>
              <form onSubmit={handleBook} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium mb-1">Date</label>
                  <input
                    type="date"
                    value={bookingDate}
                    onChange={(e) => setBookingDate(e.target.value)}
                    className="w-full border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Unit</label>
                  <select
                    value={bookingUnit || ''}
                    onChange={(e) => setBookingUnit(e.target.value)}
                    className="w-full border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm"
                  >
                    <option value="">Select unit</option>
                    {property.units.map((u) => (
                      <option key={u.id} value={u.id}>
                        {u.specs}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Slot</label>
                  <div className="flex flex-wrap gap-2">
                    {availableSlots.map((slot) => (
                      <button
                        key={slot}
                        type="button"
                        className={`px-3 py-1.5 rounded-full text-xs border ${
                          selectedSlot === slot
                            ? 'bg-[var(--color-accent)] text-white border-[var(--color-accent)]'
                            : 'border-[var(--color-border)] text-[var(--color-border)]'
                        }`}
                        onClick={() => setSelectedSlot(slot)}
                      >
                        {slot}
                      </button>
                    ))}
                  </div>
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Name</label>
                  <input
                    type="text"
                    value={bookingName}
                    onChange={(e) => setBookingName(e.target.value)}
                    className="w-full border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm"
                    placeholder="Your name"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium mb-1">Phone</label>
                  <input
                    type="tel"
                    value={bookingPhone}
                    onChange={(e) => setBookingPhone(e.target.value)}
                    className="w-full border border-[var(--color-border)] rounded-lg px-3 py-2 text-sm"
                    placeholder="Phone number"
                  />
                </div>

                {bookingStatus === 'success' && (
                  <div className="text-sm text-green-600">
                    Booking confirmed! We’ll reach out shortly.
                  </div>
                )}
                {bookingStatus === 'conflict' && (
                  <div className="text-sm text-red-600">
                    HTTP 409 – Conflict. Please choose another slot.
                  </div>
                )}

                <button
                  type="submit"
                  className="w-full bg-[var(--color-accent)] hover:bg-[var(--color-accent-hover)] text-white font-medium py-2.5 rounded-lg transition-colors"
                >
                  Book site visit
                </button>
              </form>
            </div>
          </div>
        </section>

        {/* Available units */}
        <section>
          <h2 className="text-xl font-semibold mb-4">Available units</h2>
          <div className="flex gap-4 overflow-x-auto pb-4">
            {property.units.map((unit) => (
              <div
                key={unit.id}
                className="min-w-[280px] bg-white border border-[var(--color-border)] rounded-xl overflow-hidden shadow-sm"
              >
                <img
                  src={unit.photo}
                  alt={unit.specs}
                  className="w-full h-40 object-cover"
                  onError={(e) => {
                    e.target.src = 'data:image/svg+xml;charset=UTF-8,%3Csvg%20width%3D%22280%22%20height%3D%22160%22%20viewBox%3D%220%200%20280%20160%22%20fill%3D%22none%22%20xmlns%3D%22http://www.w3.org/2000/svg%22%3E%3Crect%20width%3D%22280%22%20height%3D%22160%22%20fill%3D%22%23E5E7EB%22/%3E%3C/svg%3E';
                  }}
                />
                <div className="p-4">
                  <p className="text-sm font-medium mb-1">{unit.specs}</p>
                  <p className="tabular text-[var(--color-accent)] font-semibold mb-3">
                    {formatPrice(unit.price)}
                  </p>
                  <button
                    className="w-full bg-[var(--color-accent-tint)] text-[var(--color-accent)] text-sm font-medium py-2 rounded-lg hover:bg-[var(--color-accent)] hover:text-white transition-colors"
                    onClick={() => {
                      setBookingUnit(unit.id);
                      // auto-scroll to booking card (simplified)
                      document.querySelector('.sticky')?.scrollIntoView({ behavior: 'smooth' });
                    }}
                  >
                    Select for visit
                  </button>
                </div>
              </div>
            ))}
          </div>
        </section>
      </div>

      {/* Lightbox */}
      {lightboxOpen && (
        <div
          className="fixed inset-0 bg-black/80 z-50 flex items-center justify-center"
          onClick={() => setLightboxOpen(false)}
        >
          <button
            className="absolute left-4 top-1/2 -translate-y-1/2 text-white text-4xl"
            onClick={(e) => {
              e.stopPropagation();
              setCurrentImageIndex((i) => (i === 0 ? property.images.length - 1 : i - 1));
            }}
          >
            ‹
          </button>
          <img
            src={property.images[currentImageIndex]}
            alt={property.title}
            className="max-w-[90vw] max-h-[90vh] object-contain"
            onClick={(e) => e.stopPropagation()}
          />
          <button
            className="absolute right-4 top-1/2 -translate-y-1/2 text-white text-4xl"
            onClick={(e) => {
              e.stopPropagation();
              setCurrentImageIndex((i) => (i === property.images.length - 1 ? 0 : i + 1));
            }}
          >
            ›
          </button>
        </div>
      )}
    </div>
  );
}

/* ---------- Helper: EMI calculator (duplicate from utils) ---------- */
function calculateEMI(principal, annualRate, months) {
  const r = (annualRate / 100) / 12;
  if (r === 0) return principal / months;
  const emi = principal * (r * Math.pow(1 + r, months)) / (Math.pow(1 + r, months) - 1);
  return emi;
}
