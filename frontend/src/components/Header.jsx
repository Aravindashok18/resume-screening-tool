import { Link } from 'react-router-dom';

export default function Header() {
  return (
    <header style={{ background: '#1a1a2e', color: '#fff', padding: '1rem 1.5rem' }}>
      <Link to="/" style={{ color: '#fff', textDecoration: 'none', fontWeight: 700, fontSize: '1.2rem' }}>
        Resume Screening
      </Link>
    </header>
  );
}
