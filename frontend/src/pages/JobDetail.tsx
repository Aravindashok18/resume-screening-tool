import { useEffect, useState, FormEvent } from 'react';
import { useParams } from 'react-router-dom';
import api, { extractErrorMessage } from '../api/client';
import ScoreBar from '../components/ScoreBar';
import SkillTags from '../components/SkillTags';
import ExplainabilityPanel from '../components/ExplainabilityPanel';
import type { JobDetail as JobDetailType, ResumeSummary } from '../types';

export default function JobDetail() {
  const { id } = useParams<{ id: string }>();
  const [job, setJob] = useState<JobDetailType | null>(null);
  const [resumes, setResumes] = useState<ResumeSummary[]>([]);
  const [files, setFiles] = useState<FileList | null>(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');

  const loadResumes = () => {
    api.get<ResumeSummary[]>(`/jobs/${id}/resumes`).then((res) => setResumes(res.data)).catch(() => {});
  };

  useEffect(() => {
    api.get<JobDetailType>(`/jobs/${id}`).then((res) => setJob(res.data)).catch(() => {});
    loadResumes();
  }, [id]);

  const handleUpload = async (e: FormEvent) => {
    e.preventDefault();
    if (!files || files.length === 0) return;
    setError('');
    setUploading(true);
    try {
      const formData = new FormData();
      Array.from(files).forEach((f) => formData.append('resumes', f));
      await api.post(`/jobs/${id}/resumes`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setFiles(null);
      loadResumes();
    } catch (err) {
      setError(extractErrorMessage(err, 'Upload failed'));
    } finally {
      setUploading(false);
    }
  };

  if (!job) return <p style={{ padding: '2rem' }}>Loading...</p>;

  return (
    <div style={{ maxWidth: 800, margin: '2rem auto', padding: '0 1rem' }}>
      <h1>{job.title}</h1>
      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <p style={{ whiteSpace: 'pre-wrap', color: '#374151', fontSize: '0.9rem' }}>{job.description}</p>
      </div>

      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <h3 style={{ marginTop: 0 }}>Upload Resumes</h3>
        <form onSubmit={handleUpload} style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
          <input type="file" multiple accept=".txt,.pdf" onChange={(e) => setFiles(e.target.files)} />
          <button type="submit" className="btn" disabled={uploading || !files || files.length === 0}>
            {uploading ? 'Scoring...' : 'Upload & Score'}
          </button>
        </form>
        {error && <p style={{ color: '#dc2626' }}>{error}</p>}
      </div>

      <h3>Ranked Candidates ({resumes.length})</h3>
      {resumes.length === 0 ? (
        <p style={{ color: '#6b7280' }}>No resumes uploaded yet.</p>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
          {resumes.map((r) => (
            <div key={r.id} className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <strong>{r.candidate_name}</strong>
                <span style={{ fontSize: '0.8rem', color: '#6b7280' }}>{r.filename}</span>
              </div>
              <div style={{ margin: '0.5rem 0' }}>
                <ScoreBar score={r.match_score} />
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', marginTop: '0.5rem' }}>
                <ExplainabilityPanel
                  rationale={r.rationale}
                  vectorSimilarity={r.vector_similarity}
                  semanticScore={r.semantic_score}
                />
                <SkillTags matched={r.matched_skills} missing={r.missing_skills} />
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
