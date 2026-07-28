import { useState, FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import api, { extractErrorMessage } from '../api/client';
import type { JobDetail } from '../types';

export default function NewJob() {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [error, setError] = useState('');
  const navigate = useNavigate();

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      const { data } = await api.post<JobDetail>('/jobs', { title, description });
      navigate(`/jobs/${data.id}`);
    } catch (err) {
      setError(extractErrorMessage(err, 'Failed to create job'));
    }
  };

  return (
    <div style={{ maxWidth: 640, margin: '2rem auto', padding: '0 1rem' }}>
      <h1>New Job Posting</h1>
      <form onSubmit={handleSubmit} className="card" style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
        <label>
          Title
          <input type="text" required value={title} onChange={(e) => setTitle(e.target.value)} />
        </label>
        <label>
          Job description
          <textarea
            required
            rows={10}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Paste the full job description here..."
          />
        </label>
        {error && <p style={{ color: '#dc2626' }}>{error}</p>}
        <button type="submit" className="btn">
          Create Job
        </button>
      </form>
    </div>
  );
}
