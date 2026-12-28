import { Link } from 'react-router-dom';

export function Navbar() {
  return (
    <header className="fixed top-0 left-0 right-0 h-16 bg-white border-b border-[var(--color-border)] z-50">
      <div className="max-w-7xl mx-auto flex items-center justify-between px-6">
        <Link to="/" className="font-semibold text-[var(--color-accent)] text-lg tracking-wider">
          Vantae Homes
        </Link>
        <nav>
          <ul className="flex gap-8">
            <li>
              <Link to="/buy" className="text-[var(--color-border)] hover:text-[var(--color-accent)] transition-colors">
                Buy
              </Link>
            </li>
            <li>
              <Link to="/rent" className="text-[var(--color-border)] hover:text-[var(--color-accent)] transition-colors">
                Rent
              </Link>
            </li>
            <li>
              <Link to="/dashboard" className="text-[var(--color-border)] hover:text-[var(--color-accent)] transition-colors">
                Insights
              </Link>
            </li>
          </ul>
        </nav>
      </div>
    </header>
  );
}
