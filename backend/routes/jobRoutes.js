const express = require('express');
const multer = require('multer');
const { createJob, listJobs, getJob, deleteJob } = require('../controllers/jobController');
const { uploadResumes, listResumesForJob } = require('../controllers/resumeController');

const upload = multer({ storage: multer.memoryStorage(), limits: { fileSize: 5 * 1024 * 1024 } });
const router = express.Router();

router.post('/', createJob);
router.get('/', listJobs);
router.get('/:id', getJob);
router.delete('/:id', deleteJob);

router.post('/:jobId/resumes', upload.array('resumes', 25), uploadResumes);
router.get('/:jobId/resumes', listResumesForJob);

module.exports = router;
