const { spawn } = require('child_process');
const path = require('path');

const SCORER_PATH = path.join(__dirname, '..', '..', 'python', 'scorer.py');

/**
 * Spawns the Python TF-IDF scorer as a subprocess, feeding it the job
 * description and resume texts over stdin and reading the ranked JSON
 * result back over stdout.
 */
const scoreResumes = (jobDescription, resumes) =>
  new Promise((resolve, reject) => {
    const pythonBin = process.env.PYTHON_BIN || 'python3';
    const child = spawn(pythonBin, [SCORER_PATH]);

    let stdout = '';
    let stderr = '';

    child.stdout.on('data', (chunk) => {
      stdout += chunk;
    });
    child.stderr.on('data', (chunk) => {
      stderr += chunk;
    });

    child.on('error', (err) => reject(new Error(`Failed to start scorer: ${err.message}`)));

    child.on('close', (code) => {
      if (code !== 0) {
        return reject(new Error(`Scorer exited with code ${code}: ${stderr}`));
      }
      try {
        resolve(JSON.parse(stdout));
      } catch (err) {
        reject(new Error(`Failed to parse scorer output: ${err.message}`));
      }
    });

    child.stdin.write(JSON.stringify({ jobDescription, resumes }));
    child.stdin.end();
  });

module.exports = { scoreResumes };
