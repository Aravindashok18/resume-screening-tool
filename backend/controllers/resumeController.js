const asyncHandler = require('express-async-handler');
const pool = require('../config/db');
const { extractText } = require('../services/textExtractor');
const { scoreResumes } = require('../services/pythonScorer');

// @route POST /api/jobs/:jobId/resumes  (multipart form, field "resumes", multiple files)
const uploadResumes = asyncHandler(async (req, res) => {
  const { jobId } = req.params;

  const [jobRows] = await pool.query('SELECT * FROM jobs WHERE id = ?', [jobId]);
  if (jobRows.length === 0) {
    res.status(404);
    throw new Error('Job not found');
  }
  const job = jobRows[0];

  if (!req.files || req.files.length === 0) {
    res.status(400);
    throw new Error('At least one resume file is required');
  }

  const parsed = await Promise.all(
    req.files.map(async (file) => ({
      candidateName: file.originalname.replace(/\.[^/.]+$/, ''),
      filename: file.originalname,
      text: await extractText(file),
    }))
  );

  const insertedIds = [];
  for (const resume of parsed) {
    const [result] = await pool.query(
      'INSERT INTO resumes (job_id, candidate_name, filename, resume_text) VALUES (?, ?, ?, ?)',
      [jobId, resume.candidateName, resume.filename, resume.text]
    );
    insertedIds.push(result.insertId);
  }

  const scoringInput = parsed.map((resume, i) => ({ id: insertedIds[i], text: resume.text }));
  const scored = await scoreResumes(job.description, scoringInput);

  for (const result of scored) {
    await pool.query('UPDATE resumes SET match_score = ?, top_terms = ? WHERE id = ?', [
      result.score,
      JSON.stringify(result.topTerms),
      result.id,
    ]);
  }

  res.status(201).json({ uploaded: insertedIds.length, scored });
});

// @route GET /api/jobs/:jobId/resumes  (ranked results)
const listResumesForJob = asyncHandler(async (req, res) => {
  const [rows] = await pool.query(
    `SELECT id, candidate_name, filename, match_score, top_terms, created_at
     FROM resumes
     WHERE job_id = ?
     ORDER BY match_score DESC`,
    [req.params.jobId]
  );
  res.json(rows);
});

// @route GET /api/resumes/:id
const getResume = asyncHandler(async (req, res) => {
  const [rows] = await pool.query('SELECT * FROM resumes WHERE id = ?', [req.params.id]);
  if (rows.length === 0) {
    res.status(404);
    throw new Error('Resume not found');
  }
  res.json(rows[0]);
});

module.exports = { uploadResumes, listResumesForJob, getResume };
