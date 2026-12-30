# Smart Resume Analyzer

A full-stack application to analyze resumes (PDF) against target job roles, providing an ATS score, matched/missing skills, and improvement suggestions.

## Project Structure
- `frontend/`: React.js app with Tailwind CSS (Vite)
- `backend/`: Node.js Express server handling PDF uploads and communicating with NLP service
- `nlp-service/`: Python Flask service extracting keywords, scoring, and analyzing the resume

## Prerequisites
- Node.js (v18+ recommended)
- Python (3.8+)

---

## Setup & Running Instructions

### 1. NLP Service (Python)
Open a terminal and start the NLP backend:
```bash
cd d:\sravya\Smart-Resume-Analyzer\nlp-service
python -m venv venv
# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
# source venv/bin/activate
pip install -r requirements.txt
python app.py
```
*Runs on `http://127.0.0.1:8000`*

### 2. Backend (Node.js)
Open a new terminal session and start the Node Express server:
```bash
cd d:\sravya\Smart-Resume-Analyzer\backend
npm install
npm start
```
*Runs on `http://localhost:5000`*

### 3. Frontend (React)
Open a third terminal session and start the Vite development server:
```bash
cd d:\sravya\Smart-Resume-Analyzer\frontend
npm install
npm run dev
```
*Runs on `http://localhost:5173` (Check your terminal for the exact local URL)*

Open the local URL in your browser, select a job role, upload a PDF resume, and view your ATS compatibility!
