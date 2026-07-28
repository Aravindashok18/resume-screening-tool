interface ScoreBarProps {
  score: number | null | undefined;
}

export default function ScoreBar({ score }: ScoreBarProps) {
  const pct = Math.round((score || 0) * 100);
  const color = pct >= 60 ? '#16a34a' : pct >= 30 ? '#d97706' : '#dc2626';

  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
      <div style={{ flex: 1, height: 8, background: '#e5e7eb', borderRadius: 4, overflow: 'hidden' }}>
        <div style={{ width: `${pct}%`, height: '100%', background: color }} />
      </div>
      <span style={{ fontSize: '0.85rem', fontWeight: 600, width: 40 }}>{pct}%</span>
    </div>
  );
}
