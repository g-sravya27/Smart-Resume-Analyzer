import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import axios from 'axios';
import { UploadCloud, CheckCircle, XCircle, AlertCircle, FileText, Loader2 } from 'lucide-react';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000';
console.log('VITE_API_URL=', import.meta.env.VITE_API_URL, '=> using', API_URL);

function App() {
    const [file, setFile] = useState(null);
    const [jobRole, setJobRole] = useState('');
    const [jobDescription, setJobDescription] = useState('');
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState('');

    const jobRoles = [
        "Software Engineer",
        "Data Scientist",
        "Web Developer"
    ];

    const analyzeResume = useCallback(async (selectedFile, selectedRole, selectedJobDescription) => {
        if (!selectedFile) {
            setError("Please upload a resume (PDF).");
            return;
        }
        const finalRole = (selectedRole || '').trim();
        if (!finalRole) {
            setError("Please select a job role.");
            return;
        }
        if (!selectedJobDescription || !selectedJobDescription.trim()) {
            setError("Please paste the job description.");
            return;
        }

        setLoading(true);
        setError('');
        setResult(null);

        const formData = new FormData();
        formData.append('resume', selectedFile);

        try {
            const uploadRes = await axios.post(`${API_URL}/upload`, formData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });

            const extractedText = uploadRes.data.text;

            const analyzeRes = await axios.post(`${API_URL}/analyze`, {
                text: extractedText,
                jobRole: finalRole,
                jobDescription: selectedJobDescription
            });

            setResult(analyzeRes.data);
        } catch (err) {
            console.error(err);
            const serverMsg = err?.response?.data?.error || err?.message || "An error occurred during analysis. Please ensure backend services are running.";
            const details = err?.response?.data?.details ? ` — ${err.response.data.details}` : '';
            setError(serverMsg + details);
        } finally {
            setLoading(false);
        }
    }, []);

    const onDrop = useCallback((acceptedFiles) => {
        if (acceptedFiles.length > 0) {
            const droppedFile = acceptedFiles[0];
            setFile(droppedFile);
            setError('');

            const finalRole = (jobRole || '').trim();
            if (!finalRole) {
                setError('Please select a job role before analyzing.');
            } else if (!jobDescription.trim()) {
                setError('Please paste the job description before analyzing.');
            } else {
                analyzeResume(droppedFile, finalRole, jobDescription);
            }
        }
    }, [jobRole, jobDescription, analyzeResume]);

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: {
            'application/pdf': ['.pdf']
        },
        maxFiles: 1
    });

    const handleAnalyze = () => {
        const finalRole = (jobRole || '').trim();
        analyzeResume(file, finalRole, jobDescription);
    };

    return (
        <div className="min-h-screen bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
            <div className="max-w-4xl mx-auto space-y-8">
                <div className="text-center">
                    <h1 className="text-4xl font-extrabold text-gray-900 tracking-tight sm:text-5xl">
                        Smart Resume Analyzer
                    </h1>
                    <p className="mt-3 text-lg text-gray-500">
                        Select a role, paste the job description, upload your resume, and generate an ATS compatibility report.
                    </p>
                    <p className="mt-2 text-xs text-gray-400">API: {API_URL}</p>
                </div>

                <div className="bg-white p-8 rounded-2xl shadow-sm border border-gray-100">
                    <div className="space-y-6">

                        {/* Job Role Selection */}
                        <div>
                            <label htmlFor="role" className="block text-sm font-medium text-gray-700 mb-2">
                                Target Job Role
                            </label>
                            <select
                                id="role"
                                value={jobRole}
                                onChange={(e) => setJobRole(e.target.value)}
                                className="block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm p-3 border outline-none"
                            >
                                <option value="">-- Select a Role --</option>
                                {jobRoles.map((role) => (
                                    <option key={role} value={role}>{role}</option>
                                ))}
                            </select>
                        </div>

                        {/* Job Description */}
                        <div>
                            <label htmlFor="jobDescription" className="block text-sm font-medium text-gray-700 mb-2">
                                Job Description
                            </label>
                            <textarea
                                id="jobDescription"
                                rows="6"
                                value={jobDescription}
                                onChange={(e) => setJobDescription(e.target.value)}
                                placeholder="Paste the job description here, including required skills, tools, and responsibilities..."
                                className="block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500 sm:text-sm p-3 border outline-none"
                            />
                        </div>

                        {/* Drag and drop zone */}
                        <div>
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Upload Resume (PDF)
                            </label>
                            <div
                                {...getRootProps()}
                                className={`mt-1 flex justify-center px-6 pt-5 pb-6 border-2 border-dashed rounded-lg cursor-pointer transition-colors ${isDragActive ? 'border-indigo-500 bg-indigo-50' : 'border-gray-300 hover:border-indigo-400'
                                    }`}
                            >
                                <div className="space-y-1 text-center">
                                    <input {...getInputProps()} />
                                    <UploadCloud className="mx-auto h-12 w-12 text-gray-400" />
                                    <div className="flex text-sm text-gray-600 justify-center mt-2">
                                        <span className="relative rounded-md font-medium text-indigo-600 hover:text-indigo-500 focus-within:outline-none focus-within:ring-2 focus-within:ring-offset-2 focus-within:ring-indigo-500">
                                            Upload a file
                                        </span>
                                        <p className="pl-1">or drag and drop</p>
                                    </div>
                                    <p className="text-xs text-gray-500 mt-2">PDF up to 10MB</p>
                                </div>
                            </div>
                            {file && (
                                <div className="mt-3 flex items-center text-sm text-gray-700 bg-gray-50 p-3 rounded border border-gray-200">
                                    <FileText className="h-5 w-5 text-indigo-500 mr-2" />
                                    {file.name}
                                </div>
                            )}
                        </div>

                        {error && (
                            <div className="bg-red-50 text-red-600 p-4 rounded-md text-sm border border-red-200">
                                {error}
                            </div>
                        )}

                        <button
                            onClick={handleAnalyze}
                            disabled={loading}
                            className="w-full flex justify-center items-center py-3 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-70 disabled:cursor-not-allowed transition-colors"
                        >
                            {loading ? (
                                <>
                                    <Loader2 className="animate-spin -ml-1 mr-2 h-5 w-5 text-white" />
                                    Analyzing...
                                </>
                            ) : (
                                'Generate ATS Report'
                            )}
                        </button>
                    </div>
                </div>

                {/* Results Section */}
                {result && (
                    <div className="bg-white p-8 rounded-2xl shadow-sm border border-gray-100 animate-fade-in-up space-y-8">
                        <div className="text-center">
                            <h2 className="text-2xl font-bold text-gray-900 mb-2">Analysis Results</h2>

                            <div className="mt-6 flex flex-col items-center">
                                <div className="relative pt-1 w-full max-w-md">
                                    <div className="flex mb-2 items-center justify-between">
                                        <div>
                                            <span className="text-xs font-semibold inline-block py-1 px-3 uppercase rounded-full text-indigo-600 bg-indigo-100">
                                                ATS Score
                                            </span>
                                        </div>
                                        <div className="text-right">
                                            <span className="text-sm font-bold inline-block text-indigo-600">
                                                {result.score}%
                                            </span>
                                        </div>
                                    </div>
                                    <div className="overflow-hidden h-4 mb-4 text-xs flex rounded-full bg-indigo-100 w-full">
                                        <div
                                            style={{ width: `${result.score}%` }}
                                            className={`shadow-none flex flex-col text-center whitespace-nowrap text-white justify-center transition-all duration-1000 ${result.score >= 80 ? 'bg-green-500' : result.score >= 50 ? 'bg-yellow-500' : 'bg-red-500'
                                                }`}
                                        ></div>
                                    </div>
                                </div>
                            </div>

                            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 w-full max-w-4xl">
                                <div className="bg-indigo-50 p-4 rounded-xl border border-indigo-100 shadow-sm">
                                    <p className="text-xs uppercase font-semibold tracking-wide text-indigo-700">Skills Score</p>
                                    <p className="mt-2 text-3xl font-bold text-slate-900">{result.skillScore ?? 0}%</p>
                                </div>
                                <div className="bg-indigo-50 p-4 rounded-xl border border-indigo-100 shadow-sm">
                                    <p className="text-xs uppercase font-semibold tracking-wide text-indigo-700">Projects Score</p>
                                    <p className="mt-2 text-3xl font-bold text-slate-900">{result.projectsScore ?? 0}%</p>
                                </div>
                                <div className="bg-indigo-50 p-4 rounded-xl border border-indigo-100 shadow-sm">
                                    <p className="text-xs uppercase font-semibold tracking-wide text-indigo-700">Experience Score</p>
                                    <p className="mt-2 text-3xl font-bold text-slate-900">{result.experienceScore ?? 0}%</p>
                                </div>
                                <div className="bg-indigo-50 p-4 rounded-xl border border-indigo-100 shadow-sm">
                                    <p className="text-xs uppercase font-semibold tracking-wide text-indigo-700">Sections Score</p>
                                    <p className="mt-2 text-3xl font-bold text-slate-900">{result.resumeSectionsScore ?? 0}%</p>
                                </div>
                                <div className="bg-indigo-50 p-4 rounded-xl border border-indigo-100 shadow-sm">
                                    <p className="text-xs uppercase font-semibold tracking-wide text-indigo-700">Formatting Score</p>
                                    <p className="mt-2 text-3xl font-bold text-slate-900">{result.formattingScore ?? 0}%</p>
                                </div>
                                <div className="bg-indigo-50 p-4 rounded-xl border border-indigo-100 shadow-sm">
                                    <p className="text-xs uppercase font-semibold tracking-wide text-indigo-700">Education Score</p>
                                    <p className="mt-2 text-3xl font-bold text-slate-900">{result.educationScore ?? 0}%</p>
                                </div>
                                <div className="bg-indigo-50 p-4 rounded-xl border border-indigo-100 shadow-sm">
                                    <p className="text-xs uppercase font-semibold tracking-wide text-indigo-700">Quality Score</p>
                                    <p className="mt-2 text-3xl font-bold text-slate-900">{result.qualityScore ?? 0}%</p>
                                </div>
                            </div>
                        </div>

                        <div className="bg-slate-50 p-6 rounded-2xl border border-slate-100 shadow-sm">
                            <h3 className="text-lg font-semibold text-slate-900 mb-4">Resume Section Analysis</h3>
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                {result.sectionSummary?.map((section, idx) => (
                                    <div key={idx} className={`p-4 rounded-xl border ${section.present ? 'border-green-200 bg-white' : 'border-red-200 bg-red-50'}`}>
                                        <div className="flex items-center justify-between">
                                            <h4 className="font-semibold text-slate-900">{section.name}</h4>
                                            <span className={`px-2.5 py-1 text-xs font-semibold rounded-full ${section.present ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                                                {section.present ? 'Present' : 'Missing'}
                                            </span>
                                        </div>
                                        <p className="mt-3 text-sm leading-6 text-slate-600">{section.impact}</p>
                                    </div>
                                ))}
                            </div>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                            {/* Matched Skills */}
                            <div className="bg-green-50 p-6 rounded-xl border border-green-100">
                                <h3 className="text-lg font-semibold text-green-800 flex items-center mb-4">
                                    <CheckCircle className="mr-2 h-5 w-5" /> Matched Skills
                                </h3>
                                <div className="flex flex-wrap gap-2">
                                    {result.matchedSkills?.length > 0 ? (
                                        result.matchedSkills.map(skill => (
                                            <span key={skill} className="px-3 py-1.5 bg-green-200 text-green-800 rounded-lg text-sm font-medium capitalize shadow-sm">
                                                {skill}
                                            </span>
                                        ))
                                    ) : (
                                        <p className="text-sm text-green-700">No core skills matched.</p>
                                    )}
                                </div>
                            </div>

                            {/* Weak Skills */}
                            <div className="bg-amber-50 p-6 rounded-xl border border-amber-100">
                                <h3 className="text-lg font-semibold text-amber-800 flex items-center mb-4">
                                    <AlertCircle className="mr-2 h-5 w-5" /> Weak Skill Matches
                                </h3>
                                <div className="flex flex-wrap gap-2">
                                    {result.weakSkills?.length > 0 ? (
                                        result.weakSkills.map(skill => (
                                            <span key={skill} className="px-3 py-1.5 bg-amber-200 text-amber-800 rounded-lg text-sm font-medium capitalize shadow-sm">
                                                {skill}
                                            </span>
                                        ))
                                    ) : (
                                        <p className="text-sm text-amber-700">No weak matches detected.</p>
                                    )}
                                </div>
                            </div>
                        </div>

                        <div className="grid grid-cols-1 gap-6">
                            <div className="bg-slate-50 p-6 rounded-xl border border-slate-100">
                                <h3 className="text-lg font-semibold text-slate-900 mb-4">Keyword Heatmap</h3>
                                <div className="grid gap-4">
                                    <div>
                                        <p className="text-sm font-semibold text-slate-800">Matched Keywords</p>
                                        <div className="mt-2 flex flex-wrap gap-2">
                                            {result.keywordHeatmap?.matchedKeywords?.length > 0 ? (
                                                result.keywordHeatmap.matchedKeywords.map((keyword) => (
                                                    <span key={`matched-${keyword}`} className="px-3 py-1 rounded-full bg-green-100 text-green-800 text-xs">
                                                        {keyword}
                                                    </span>
                                                ))
                                            ) : (
                                                <p className="text-sm text-slate-600">No matched keywords found.</p>
                                            )}
                                        </div>
                                    </div>
                                    <div>
                                        <p className="text-sm font-semibold text-slate-800">Weak Keywords</p>
                                        <div className="mt-2 flex flex-wrap gap-2">
                                            {result.keywordHeatmap?.weakKeywords?.length > 0 ? (
                                                result.keywordHeatmap.weakKeywords.map((keyword) => (
                                                    <span key={`weak-${keyword}`} className="px-3 py-1 rounded-full bg-amber-100 text-amber-800 text-xs">
                                                        {keyword}
                                                    </span>
                                                ))
                                            ) : (
                                                <p className="text-sm text-slate-600">No weak keywords found.</p>
                                            )}
                                        </div>
                                    </div>
                                    <div>
                                        <p className="text-sm font-semibold text-slate-800">Missing Keywords</p>
                                        <div className="mt-2 flex flex-wrap gap-2">
                                            {result.keywordHeatmap?.missingKeywords?.length > 0 ? (
                                                result.keywordHeatmap.missingKeywords.map((keyword) => (
                                                    <span key={`missing-${keyword}`} className="px-3 py-1 rounded-full bg-red-100 text-red-800 text-xs">
                                                        {keyword}
                                                    </span>
                                                ))
                                            ) : (
                                                <p className="text-sm text-slate-600">No missing keywords found.</p>
                                            )}
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>

                        {/* Suggestions */}
                        <div className="bg-blue-50 p-6 rounded-xl border border-blue-100">
                            <h3 className="text-lg font-semibold text-blue-800 flex items-center mb-4">
                                <AlertCircle className="mr-2 h-6 w-6" /> Improvement Suggestions
                            </h3>
                            <ul className="list-disc pl-5 space-y-3 text-blue-800 text-sm">
                                {result.suggestions?.map((suggestion, idx) => (
                                    <li key={idx} className="leading-relaxed">{suggestion}</li>
                                ))}
                            </ul>
                        </div>

                    </div>
                )}
            </div>
        </div >
    );
}

export default App;
