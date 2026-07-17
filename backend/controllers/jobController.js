const asyncHandler = require('express-async-handler');
const pool = require('../config/db');

// @route POST /api/jobs  { title, description }
const createJob = asyncHandler(async (req, res) => {
  const { title, description } = req.body;
  if (!title || !description) {
    res.status(400);
    throw new Error('title and description are required');
  }

  const [result] = await pool.query('INSERT INTO jobs (title, description) VALUES (?, ?)', [
    title,
    description,
  ]);

  res.status(201).json({ id: result.insertId, title, description });
});

// @route GET /api/jobs
const listJobs = asyncHandler(async (req, res) => {
  const [rows] = await pool.query(
    `SELECT j.id, j.title, j.created_at, COUNT(r.id) AS resume_count
     FROM jobs j
     LEFT JOIN resumes r ON r.job_id = j.id
     GROUP BY j.id
     ORDER BY j.created_at DESC`
  );
  res.json(rows);
});

// @route GET /api/jobs/:id
const getJob = asyncHandler(async (req, res) => {
  const [rows] = await pool.query('SELECT * FROM jobs WHERE id = ?', [req.params.id]);
  if (rows.length === 0) {
    res.status(404);
    throw new Error('Job not found');
  }
  res.json(rows[0]);
});

// @route DELETE /api/jobs/:id
const deleteJob = asyncHandler(async (req, res) => {
  await pool.query('DELETE FROM jobs WHERE id = ?', [req.params.id]);
  res.json({ message: 'Job deleted' });
});

module.exports = { createJob, listJobs, getJob, deleteJob };
