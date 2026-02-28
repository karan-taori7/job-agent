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

  // Tab state
  const [activeTab, setActiveTab] = useState('search'); // 'search' | 'tracker'
  const [trackedJobs, setTrackedJobs] = useState([]);
  const [trackerLoading, setTrackerLoading] = useState(false);

  // Cold email state
  const [hiringManager, setHiringManager] = useState('');
  const [generatedEmail, setGeneratedEmail] = useState('');
  const [emailLoading, setEmailLoading] = useState(false);
  const [emailCopied, setEmailCopied] = useState(false);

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
      setUploadMessage('Please upload a PDF file');
      return;
    }

    setUploadMessage('Uploading and parsing resume...');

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
        setUploadMessage(`Resume uploaded! Name: ${data.data.name}`);
      } else {
        setUploadMessage(`Error: ${data.error}`);
      }
    } catch (error) {
      setUploadMessage('Error uploading file');
      console.error('Upload error:', error);
    }
  };

  const fetchTrackedJobs = async () => {
    setTrackerLoading(true);
    try {
      const response = await fetch('http://localhost:8000/tracker');
      const data = await response.json();
      setTrackedJobs(data.jobs || []);
    } catch (error) {
      console.error('Error fetching tracked jobs:', error);
    }
    setTrackerLoading(false);
  };

  const handleTabChange = (tab) => {
    setActiveTab(tab);
    if (tab === 'tracker') {
      fetchTrackedJobs();
    }
  };

  const saveToTracker = async (job) => {
    try {
      const response = await fetch('http://localhost:8000/tracker', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title: job.title,
          company: job.company,
          location: job.location,
          description: job.description,
          score: job.score,
          tailored_resume: job.tailored_resume || '',
          job_url: '',
          notes: ''
        })
      });

      if (response.ok) {
        alert(`"${job.title}" saved to tracker!`);
      } else {
        alert('Failed to save job.');
      }
    } catch (error) {
      console.error('Error saving job:', error);
      alert('Error connecting to backend.');
    }
  };

  const updateJobStatus = async (jobId, newStatus) => {
    try {
      await fetch(`http://localhost:8000/tracker/${jobId}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: newStatus })
      });
      setTrackedJobs(prev =>
        prev.map(j => j.id === jobId ? { ...j, status: newStatus } : j)
      );
    } catch (error) {
      console.error('Error updating status:', error);
    }
  };

  const removeTrackedJob = async (jobId) => {
    try {
      const response = await fetch(`http://localhost:8000/tracker/${jobId}`, {
        method: 'DELETE'
      });
      if (response.ok) {
        setTrackedJobs(prev => prev.filter(j => j.id !== jobId));
      }
    } catch (error) {
      console.error('Error deleting job:', error);
    }
  };

  const generateEmail = async () => {
    if (!selectedJob) return;
    setEmailLoading(true);
    setGeneratedEmail('');
    try {
      const response = await fetch('http://localhost:8000/cold-email', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          job_description: selectedJob.description,
          tailored_resume: selectedJob.tailored_resume || '',
          hiring_manager_name: hiringManager,
          company_name: selectedJob.company
        })
      });
      const data = await response.json();
      setGeneratedEmail(data.email || '');
    } catch (error) {
      console.error('Error generating email:', error);
      alert('Error generating email.');
    }
    setEmailLoading(false);
  };

  const copyEmail = () => {
    navigator.clipboard.writeText(generatedEmail).then(() => {
      setEmailCopied(true);
      setTimeout(() => setEmailCopied(false), 2000);
    });
  };

  const closeModal = () => {
    setSelectedJob(null);
    setHiringManager('');
    setGeneratedEmail('');
    setEmailCopied(false);
  };

  const statusColors = {
    Saved: 'status-saved',
    Applied: 'status-applied',
    Interview: 'status-interview',
    Rejected: 'status-rejected'
  };

  return (
    <div className="app">
      <header className="header">
        <h1>AI Job Application Agent</h1>
        <p>Find jobs, score matches, and get tailored resumes automatically</p>
      </header>

      {/* Tab bar */}
      <div className="tab-bar">
        <button
          className={`tab-btn ${activeTab === 'search' ? 'active' : ''}`}
          onClick={() => handleTabChange('search')}
        >
          Search Jobs
        </button>
        <button
          className={`tab-btn ${activeTab === 'tracker' ? 'active' : ''}`}
          onClick={() => handleTabChange('tracker')}
        >
          Job Tracker
        </button>
      </div>

      {activeTab === 'search' && (
        <>
          {/* Resume Upload Section */}
          <div className="upload-section">
            <h3>Your Resume</h3>
            <div className="upload-box">
              <input
                type="file"
                accept=".pdf"
                onChange={handleFileUpload}
                id="resume-upload"
                className="file-input"
              />
              <label htmlFor="resume-upload" className="upload-label">
                {resumeUploaded ? 'Resume Uploaded - Click to Change' : 'Upload Resume (PDF)'}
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
              {loading ? 'Searching...' : 'Search & Analyze Jobs'}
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
                    <div className="job-location">{job.location}</div>
                    {job.tailored_resume ? (
                      <span className="badge success">Resume Tailored</span>
                    ) : (
                      <span className="badge skipped">Skipped</span>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}

      {activeTab === 'tracker' && (
        <div className="tracker-section">
          <h2>Tracked Jobs</h2>
          {trackerLoading ? (
            <p className="empty-state">Loading...</p>
          ) : trackedJobs.length === 0 ? (
            <p className="empty-state">No jobs saved yet. Search for jobs and save them to track your applications.</p>
          ) : (
            <table className="tracker-table">
              <thead>
                <tr>
                  <th>Role</th>
                  <th>Company</th>
                  <th>Score</th>
                  <th>Status</th>
                  <th>Added</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {trackedJobs.map((job) => (
                  <tr key={job.id}>
                    <td>{job.title}</td>
                    <td>{job.company}</td>
                    <td>{job.score}/100</td>
                    <td>
                      <select
                        className={`status-select ${statusColors[job.status] || ''}`}
                        value={job.status}
                        onChange={(e) => updateJobStatus(job.id, e.target.value)}
                      >
                        <option value="Saved">Saved</option>
                        <option value="Applied">Applied</option>
                        <option value="Interview">Interview</option>
                        <option value="Rejected">Rejected</option>
                      </select>
                    </td>
                    <td>{job.date_added ? job.date_added.slice(0, 10) : ''}</td>
                    <td>
                      <button
                        className="delete-btn"
                        onClick={() => removeTrackedJob(job.id)}
                      >
                        Remove
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}

      {selectedJob && (
        <div className="modal-overlay" onClick={closeModal}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <button className="close-btn" onClick={closeModal}>x</button>
            <h2>{selectedJob.title}</h2>
            <p className="company">{selectedJob.company} • {selectedJob.location}</p>
            <p className="score-big">Match Score: {selectedJob.score}/100</p>

            <button className="save-btn" onClick={() => saveToTracker(selectedJob)}>
              Save to Tracker
            </button>

            {selectedJob.tailored_resume ? (
              <>
                <h3>Tailored Resume</h3>
                <pre className="resume-content">{selectedJob.tailored_resume}</pre>

                {/* Cold email section */}
                <div className="email-section">
                  <h3>Generate Cold Email</h3>
                  <div className="input-group">
                    <label>Hiring Manager Name (optional)</label>
                    <input
                      type="text"
                      value={hiringManager}
                      onChange={(e) => setHiringManager(e.target.value)}
                      placeholder="e.g. Jane Smith (leave blank if unknown)"
                    />
                  </div>
                  <button
                    className="email-btn"
                    onClick={generateEmail}
                    disabled={emailLoading}
                  >
                    {emailLoading ? 'Generating...' : 'Generate Cold Email'}
                  </button>

                  {generatedEmail && (
                    <>
                      <pre className="email-output">{generatedEmail}</pre>
                      <button className="copy-btn" onClick={copyEmail}>
                        {emailCopied ? 'Copied!' : 'Copy Email'}
                      </button>
                    </>
                  )}
                </div>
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
