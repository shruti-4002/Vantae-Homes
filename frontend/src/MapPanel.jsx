import React, { useRef, useEffect } from 'react';
import L from 'leaflet';

/**
 * MapPanel - standalone Leaflet map component.
 * Props:
 *   locations: [{ lat, lng, price, slug }]
 */
export function MapPanel({ locations = [] }) {
  const mapRef = useRef(null);

  useEffect(() => {
    if (!mapRef.current) return;

    const map = L.map(mapRef.current).setView([20.5937, 78.9629], 5); // India center

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution:
        '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
      maxZoom: 19,
    }).addTo(map);

    // Add markers for each location
    locations.forEach((loc) => {
      const div = document.createElement('div');
      div.className = `
        rounded-xl bg-white p-2 shadow-sm border border-[var(--color-border)]
        transition-colors hover:bg-[var(--color-accent-tint)]
      `;
      div.innerHTML = `<span class="tabular text-sm font-medium text-[var(--color-accent)]">${loc.price}</span>`;
      const marker = L.marker([loc.lat, loc.lng], { icon: L.divIcon({ className: '', html: div, iconSize: [0, 0] }) })
        .bindPopup(
          `<a href="/properties/${loc.slug}" class="text-[var(--color-accent)] hover:underline">View property</a>`
        )
        .addTo(map);
      // highlight on hover
      marker.on('mouseover', () => {
        marker.openPopup();
        div.classList.add('hover:bg-[var(--color-accent-tint)]');
      });
      marker.on('mouseout', () => {
        div.classList.remove('hover:bg-[var(--color-accent-tint)]');
      });
    });

    // cleanup: remove map when component unmounts
    return () => {
      map.remove();
    };
  }, [locations]);

  return <div ref={mapRef} className="w-full h-[400px] rounded-xl" />;
}
