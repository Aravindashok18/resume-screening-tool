const express = require('express');
const { getResume } = require('../controllers/resumeController');

const router = express.Router();

router.get('/:id', getResume);

module.exports = router;
