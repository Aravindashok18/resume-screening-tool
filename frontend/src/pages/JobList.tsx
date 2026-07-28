import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api/client';
import type { JobSummary } from '../types';

export default function JobList() {
  const [jobs, setJobs] = useState<JobSummary[]>([]);

  useEffect(() => {
    api.get<JobSummary[]>('/jobs').then((res) => setJobs(res.data)).catch(() => {});
  }, []);

  return (
    <div style={{ maxWidth: 720, margin: '2rem auto', padding: '0 1rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h1>Job Postings</h1>
        <Link to="/jobs/new" className="btn" style={{ textDecoration: 'none' }}>
          + New Job
        </Link>
      </div>

      {jobs.length === 0 ? (
        <p style={{ color: '#6b7280' }}>No job postings yet.</p>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          {jobs.map((job) => (
            <Link
              key={job.id}
              to={`/jobs/${job.id}`}
              className="card"
              style={{ textDecoration: 'none', color: 'inherit' }}
            >
              <h3 style={{ margin: 0 }}>{job.title}</h3>
              <p style={{ margin: '0.35rem 0 0', color: '#6b7280', fontSize: '0.85rem' }}>
                {job.resume_count} resume{job.resume_count === 1 ? '' : 's'} screened
              </p>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
