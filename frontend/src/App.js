import React, { useState } from 'react';
import './App.css';

function App() {
  const [jobTitle, setJobTitle] = useState('Backend Developer');
  const [location, setLocation] = useState('Texas, United States');
  const [minScore, setMinScore] = useState(60);
  const [maxJobs, setMaxJobs] = useState(5);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedJob, setSelectedJob] = useState(null);
  const [resumeUploaded, setResumeUploaded] = useState(false);
  const [uploadMessage, setUploadMessage] = useState('');

  const searchJobs = async () => {
    setLoading(true);
    setResults([]);
    
    try {
      const response = await fetch('http://localhost:8000/pipeline', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          job_title: jobTitle,
          location: location,
          max_jobs: maxJobs,
          min_score: minScore
        })
      });
      
      const data = await response.json();
      setResults(data.jobs || []);
    } catch (error) {
      console.error('Error:', error);
      alert('Error connecting to backend. Make sure it is running.');
    }
    
    setLoading(false);
  };

  const handleFileUpload = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    if (!file.name.endsWith('.pdf')) {
      setUploadMessage('❌ Please upload a PDF file');
      return;
    }

    setUploadMessage('⏳ Uploading and parsing resume...');

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://localhost:8000/upload-resume', {
        method: 'POST',
        body: formData
      });

      const data = await response.json();

      if (data.success) {
        setResumeUploaded(true);
        setUploadMessage(`✅ Resume uploaded! Name: ${data.data.name}`);
      } else {
        setUploadMessage(`❌ Error: ${data.error}`);
      }
    } catch (error) {
      setUploadMessage('❌ Error uploading file');
      console.error('Upload error:', error);
    }
  };

  return (
    <div className="app">
      <header className="header">
        <h1>🚀 AI Job Application Agent</h1>
        <p>Find jobs, score matches, and get tailored resumes automatically</p>
      </header>

      {/* Resume Upload Section */}
      <div className="upload-section">
        <h3>📄 Your Resume</h3>
        <div className="upload-box">
          <input
            type="file"
            accept=".pdf"
            onChange={handleFileUpload}
            id="resume-upload"
            className="file-input"
          />
          <label htmlFor="resume-upload" className="upload-label">
            {resumeUploaded ? '✅ Resume Uploaded - Click to Change' : '📤 Upload Resume (PDF)'}
          </label>
        </div>
        {uploadMessage && <p className="upload-message">{uploadMessage}</p>}
      </div>

      <div className="search-section">
        <div className="input-group">
          <label>Job Title</label>
          <input
            type="text"
            value={jobTitle}
            onChange={(e) => setJobTitle(e.target.value)}
            placeholder="e.g. Backend Developer"
          />
        </div>

        <div className="input-group">
          <label>Location</label>
          <input
            type="text"
            value={location}
            onChange={(e) => setLocation(e.target.value)}
            placeholder="e.g. Texas, United States"
          />
        </div>

        <div className="input-row">
          <div className="input-group">
            <label>Min Score: {minScore}</label>
            <input
              type="range"
              min="0"
              max="100"
              value={minScore}
              onChange={(e) => setMinScore(Number(e.target.value))}
            />
          </div>

          <div className="input-group">
            <label>Max Jobs: {maxJobs}</label>
            <input
              type="range"
              min="1"
              max="10"
              value={maxJobs}
              onChange={(e) => setMaxJobs(Number(e.target.value))}
            />
          </div>
        </div>

        <button onClick={searchJobs} disabled={loading} className="search-btn">
          {loading ? '🔄 Searching...' : '🔍 Search & Analyze Jobs'}
        </button>
      </div>

      {results.length > 0 && (
        <div className="results-section">
          <h2>Results ({results.length} jobs analyzed)</h2>
          
          <div className="jobs-list">
            {results.map((job, index) => (
              <div 
                key={index} 
                className={`job-card ${job.score >= minScore ? 'matched' : 'skipped'}`}
                onClick={() => setSelectedJob(job)}
              >
                <div className="job-header">
                  <span className="job-title">{job.title}</span>
                  <span className={`score ${job.score >= minScore ? 'good' : 'low'}`}>
                    {job.score}/100
                  </span>
                </div>
                <div className="job-company">{job.company}</div>
                <div className="job-location">📍 {job.location}</div>
                {job.tailored_resume ? (
                  <span className="badge success">✅ Resume Tailored</span>
                ) : (
                  <span className="badge skipped">⏭️ Skipped</span>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {selectedJob && (
        <div className="modal-overlay" onClick={() => setSelectedJob(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <button className="close-btn" onClick={() => setSelectedJob(null)}>×</button>
            <h2>{selectedJob.title}</h2>
            <p className="company">{selectedJob.company} • {selectedJob.location}</p>
            <p className="score-big">Match Score: {selectedJob.score}/100</p>
            
            {selectedJob.tailored_resume ? (
              <>
                <h3>📝 Tailored Resume</h3>
                <pre className="resume-content">{selectedJob.tailored_resume}</pre>
              </>
            ) : (
              <p className="no-resume">Resume not tailored (score below threshold)</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default App;