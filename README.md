# Smart Resume Analyzer

An AI-powered, full-stack application that analyzes PDF resumes against selected job roles and evaluates their compatibility using Natural Language Processing (NLP).

The application helps candidates understand how well their resumes align with job requirements by generating an ATS compatibility score, identifying matched and missing skills, and providing suggestions for improvement.

## Key Features

- **PDF Resume Upload:** Upload resumes in PDF format for automated analysis.
- **Job Role Selection:** Select from three predefined job roles.
- **ATS Compatibility Score:** Evaluate resume alignment with the selected job role.
- **Skill Matching:** Identify relevant skills present in the resume.
- **Missing Skills Identification:** Highlight important skills missing from the resume.
- **Improvement Suggestions:** Provide recommendations to improve resume-job compatibility.
- **NLP-Based Analysis:** Use text processing and semantic similarity to improve skill matching.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, Vite, Tailwind CSS |
| Backend | Node.js, Express.js |
| NLP Service | Python, Flask, spaCy |
| Resume Processing | PDF Parsing |
| Containerization | Docker, Docker Compose |
| Orchestration | Kubernetes, Minikube |
| Version Control | Git, GitHub |

## Project Architecture

The application follows a modular, three-service architecture.

1. **Frontend:** React application that accepts resume uploads and job role selection and displays analysis results.
2. **Backend:** Express.js server that handles PDF uploads, extracts resume text and communicates with the NLP service.
3. **NLP Service:** Flask-based service that processes resume text, performs skill matching and calculates compatibility scores.

### Workflow

```text
             User
               |
               v
       React Frontend
               |
        Upload PDF Resume
        Select Job Role
               |
               v
       Node.js / Express
               |
        Extract Resume Text
               |
               v
          Flask NLP
               |
       Text Preprocessing
               |
        Skill Extraction
               |
       Keyword & Semantic
          Matching
               |
        Score Calculation
               |
               v
        Analysis Results
               |
               v
        React Frontend
```

## NLP Implementation

The NLP service performs multiple processing steps:

1. **Text Extraction:** Extract text from uploaded PDF resumes.
2. **Text Preprocessing:** Clean extracted text and remove stop words and unnecessary connector words.
3. **Skill Identification:** Identify relevant technical skills using keyword matching and a predefined skill alias dictionary.
4. **Semantic Similarity:** Use spaCy word and document similarity to identify related skills and improve matching.
5. **Compatibility Scoring:** Calculate an ATS compatibility score based on matched skills and the implemented scoring logic.
6. **Result Generation:** Return matched skills, missing skills and improvement suggestions.

## Project Structure

```text
Smart-Resume-Analyzer/
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── backend/
│   ├── server.js
│   ├── routes/
│   └── package.json
│
├── nlp-service/
│   ├── app.py
│   └── requirements.txt
│
├── k8s/
│   ├── deployment.yaml
│   └── service.yaml
│
├── docker-compose.yml
├── .gitignore
└── README.md
```

## Prerequisites

- Node.js (v18 or later)
- npm
- Python 3.8 or later
- Docker Desktop
- Git

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/Smart-Resume-Analyzer.git

cd Smart-Resume-Analyzer
```

### 2. Start the NLP Service

Open a terminal:

```bash
cd nlp-service

python -m venv venv
```

Activate the virtual environment on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the Flask application:

```bash
python app.py
```

The NLP service runs at:

`http://127.0.0.1:8000`

### 3. Start the Node.js Backend

Open another terminal:

```bash
cd backend

npm install

npm start
```

The backend runs at:

`http://localhost:5000`

### 4. Start the React Frontend

Open another terminal:

```bash
cd frontend

npm install

npm run dev
```

The frontend runs at:

`http://localhost:5173`

Open the frontend URL in your browser to use the application.

## Docker Deployment

The application includes Docker and Docker Compose configurations to containerize and run its services.

From the project root directory:

```bash
docker compose up --build
```

To stop the containers:

```bash
docker compose down
```

## Kubernetes Deployment

The project also includes Kubernetes configuration files for deploying and managing the application services.

Using Minikube:

```bash
minikube start

kubectl apply -f k8s/
```

Check the deployment status:

```bash
kubectl get pods

kubectl get services

kubectl get deployments
```

## Future Enhancements

- Support for additional resume formats.
- Expanded skill database for different job domains.
- More detailed resume improvement recommendations.
- Enhanced semantic matching techniques.
- Integration with additional job descriptions and role categories.

## Author

**Gudlanara Sai Sri Sravya**

B.Tech – Computer Science and Engineering (IoT)

VNR VJIET, Hyderabad

GitHub: https://github.com/YOUR_USERNAME
