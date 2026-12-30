const express = require('express');
const multer = require('multer');
const pdf = require('pdf-parse');
const cors = require('cors');
const axios = require('axios');
const fs = require('fs');
const path = require('path');

const app = express();
const port = 5000;

app.use(cors());
app.use(express.json());

// Set up multer for file upload (memory storage to directly pass to pdf-parse)
const storage = multer.memoryStorage();
const upload = multer({ storage: storage });

// NLP Service URL
const NLP_SERVICE_URL = process.env.NLP_SERVICE_URL || 'http://127.0.0.1:8000';

app.post('/upload', upload.single('resume'), async (req, res) => {
    try {
        if (!req.file) {
            return res.status(400).json({ error: 'No file uploaded' });
        }

        // Extract text from PDF
        try {
            const data = await pdf(req.file.buffer);
            const extractedText = data.text;
            return res.json({ text: extractedText });
        } catch (pdfErr) {
            console.error("Error processing PDF:", pdfErr);
            // Fallback: try interpreting buffer as utf-8 text
            try {
                const fallbackText = req.file.buffer.toString('utf8').replace(/\0/g, '');
                if (fallbackText && fallbackText.length > 20) {
                    return res.json({ text: fallbackText, warning: 'Used fallback text extraction' });
                }
            } catch (e) {
                console.error('Fallback text extraction failed:', e);
            }
            return res.status(400).json({ error: 'Failed to process PDF file', details: pdfErr.message });
        }

    } catch (error) {
        console.error("Error processing PDF:", error);
        res.status(500).json({ error: 'Failed to process PDF file' });
    }
});

app.post('/analyze', async (req, res) => {
    try {
        const { text, jobRole, jobDescription, requiredSkills } = req.body;

        if (!text || !jobRole) {
            return res.status(400).json({ error: 'Missing text or jobRole' });
        }

        // Send to NLP service
        const response = await axios.post(`${NLP_SERVICE_URL}/analyze`, { text, jobRole, jobDescription, requiredSkills });
        res.json(response.data);

    } catch (error) {
        console.error("Error communicating with NLP service:", error);
        const msg = error.response && error.response.data ? error.response.data : error.message;
        res.status(500).json({ error: 'Failed to analyze resume in NLP service', details: msg });
    }
});

app.listen(port, () => {
    console.log(`Node.js Backend listening on port ${port}`);
});
