interface ExplainabilityPanelProps {
  rationale: string | null;
  vectorSimilarity: number | null;
  semanticScore: number | null;
}

export default function ExplainabilityPanel({
  rationale,
  vectorSimilarity,
  semanticScore,
}: ExplainabilityPanelProps) {
  if (!rationale && vectorSimilarity == null && semanticScore == null) return null;

  return (
    <div style={{ fontSize: '0.8rem', color: '#374151' }}>
      {rationale && <p style={{ margin: '0 0 0.25rem' }}>{rationale}</p>}
      <p style={{ margin: 0, color: '#6b7280' }}>
        {vectorSimilarity != null && <>Vector similarity: {Math.round(vectorSimilarity * 100)}%</>}
        {vectorSimilarity != null && semanticScore != null && ' · '}
        {semanticScore != null && <>Semantic score: {Math.round(semanticScore)}%</>}
      </p>
    </div>
  );
}
