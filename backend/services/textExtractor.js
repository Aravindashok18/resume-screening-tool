const pdfParse = require('pdf-parse');

const extractText = async (file) => {
  if (file.mimetype === 'application/pdf') {
    const data = await pdfParse(file.buffer);
    return data.text;
  }
  return file.buffer.toString('utf8');
};

module.exports = { extractText };
