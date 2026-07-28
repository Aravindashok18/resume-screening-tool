interface SkillTagsProps {
  matched: string[] | null;
  missing: string[] | null;
}

function TagList({ label, skills, color, background }: { label: string; skills: string[]; color: string; background: string }) {
  if (skills.length === 0) return null;
  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.35rem', alignItems: 'center' }}>
      <span style={{ fontSize: '0.75rem', color: '#6b7280' }}>{label}:</span>
      {skills.map((skill) => (
        <span
          key={skill}
          style={{
            fontSize: '0.75rem',
            color,
            background,
            borderRadius: 999,
            padding: '0.15rem 0.55rem',
          }}
        >
          {skill}
        </span>
      ))}
    </div>
  );
}

export default function SkillTags({ matched, missing }: SkillTagsProps) {
  const matchedSkills = matched ?? [];
  const missingSkills = missing ?? [];

  if (matchedSkills.length === 0 && missingSkills.length === 0) return null;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
      <TagList label="Matched" skills={matchedSkills} color="#166534" background="#dcfce7" />
      <TagList label="Missing" skills={missingSkills} color="#991b1b" background="#fee2e2" />
    </div>
  );
}
