import React, { useState } from 'react';
import axios from 'axios';
import Markdown from 'markdown-to-jsx';
import { UploadCloud, FileText, BarChart2, Activity, ShieldAlert, Download, Loader2 } from 'lucide-react';
import './index.css';

function App() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [step, setStep] = useState('upload'); // upload, analyzing, generating, results
  const [analysisResult, setAnalysisResult] = useState(null);
  const [docsResult, setDocsResult] = useState(null);
  const [activeTab, setActiveTab] = useState('summary');

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
    }
  };

  const processDataset = async () => {
    if (!file) return;

    setLoading(true);
    setStep('analyzing');

    try {
      // Step 1: Analyze dataset (stats & schema)
      const formData = new FormData();
      formData.append('file', file);
      
      const analysisResponse = await axios.post('http://localhost:8000/api/analyze', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      
      setAnalysisResult(analysisResponse.data);
      setStep('generating');

      // Step 2: Generate AI Documentation
      const docsResponse = await axios.post('http://localhost:8000/api/generate-docs', analysisResponse.data);
      
      setDocsResult(docsResponse.data);
      setStep('results');

    } catch (error) {
      console.error('Error processing dataset:', error);
      alert('Failed to process dataset. Please check the backend logs.');
      setStep('upload');
    } finally {
      setLoading(false);
    }
  };

  const downloadReport = () => {
    if (!docsResult || !analysisResult) return;
    
    // Create markdown report content
    let reportContent = `# Dataset Documentation: ${analysisResult.filename}\n\n`;
    
    reportContent += `## 1. Summary\n${docsResult.summary}\n\n`;
    
    reportContent += `## 2. Dataset Metrics\n`;
    reportContent += `- Total Rows: **${analysisResult.metrics.rows}**\n`;
    reportContent += `- Total Columns: **${analysisResult.metrics.columns}**\n`;
    reportContent += `- Duplicate Rows: **${analysisResult.metrics.duplicates}**\n`;
    reportContent += `- Total Missing Values: **${analysisResult.metrics.total_missing}**\n\n`;
    
    reportContent += `## 3. Column Documentation\n`;
    docsResult.column_docs.forEach(col => {
      reportContent += `### ${col.name}\n`;
      reportContent += `- **Type**: ${col.type}\n`;
      reportContent += `- **Meaning**: ${col.meaning}\n`;
      reportContent += `- **Notes**: ${col.notes}\n\n`;
    });

    reportContent += `## 4. Bias and Quality Assessment\n${docsResult.bias_and_quality}\n\n`;
    reportContent += `## 5. Suggested Use Cases\n${docsResult.use_cases}\n\n`;

    const blob = new Blob([reportContent], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${analysisResult.filename}_documentation.md`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="app-container">
      <header className="header">
        <div className="logo-container">
          <Activity className="logo-icon" />
          <h1>AutoDatasetDoc</h1>
        </div>
        <p className="subtitle">Instant AI-driven documentation & analysis for any dataset.</p>
      </header>

      <main className="main-content">
        {step === 'upload' && (
          <div className="upload-section glass-panel fade-in">
            <div 
              className={`upload-zone ${file ? 'has-file' : ''}`}
              onDragOver={handleDragOver}
              onDrop={handleDrop}
            >
              <UploadCloud className="upload-icon" />
              <h3>{file ? file.name : "Drag & Drop your dataset here"}</h3>
              <p>Supports CSV, JSON, XLS, XLSX</p>
              
              <input 
                type="file" 
                id="file-upload" 
                className="file-input-hidden" 
                onChange={handleFileChange}
                accept=".csv,.json,.xlsx,.xls"
              />
              <label htmlFor="file-upload" className="btn-primary" style={{marginTop: '20px', display: 'inline-block'}}>
                {file ? "Change File" : "Browse Files"}
              </label>
            </div>

            {file && (
              <div className="action-row slide-up">
                <button className="btn-success" onClick={processDataset}>
                  Generate Documentation ✨
                </button>
              </div>
            )}
          </div>
        )}

        {(step === 'analyzing' || step === 'generating') && (
          <div className="loading-section glass-panel fade-in">
            <Loader2 className="spinner" size={64} />
            <h2>{step === 'analyzing' ? 'Analyzing Dataset Structure...' : 'AI is Generating Documentation...'}</h2>
            <div className="progress-bar-container">
              <div className={`progress-bar ${step === 'generating' ? 'w-80' : 'w-40'}`}></div>
            </div>
          </div>
        )}

        {step === 'results' && analysisResult && docsResult && (
          <div className="results-dashboard fade-in">
            <div className="dashboard-header glass-panel">
              <div className="dashboard-title">
                <h2>{analysisResult.filename}</h2>
                <div className="stats-badges">
                  <span className="badge">{analysisResult.metrics.rows} Rows</span>
                  <span className="badge">{analysisResult.metrics.columns} Cols</span>
                  <span className="badge warning">{analysisResult.metrics.duplicates} Duplicates</span>
                </div>
              </div>
              <button className="btn-outline outline-download" onClick={downloadReport}>
                <Download size={18} /> Download Markdown
              </button>
            </div>

            <div className="dashboard-body">
              <div className="tabs sidebar glass-panel">
                <button className={`tab-btn ${activeTab === 'summary' ? 'active' : ''}`} onClick={() => setActiveTab('summary')}>
                  <FileText size={18} /> Summary & Use Cases
                </button>
                <button className={`tab-btn ${activeTab === 'schema' ? 'active' : ''}`} onClick={() => setActiveTab('schema')}>
                  <Activity size={18} /> Column Schema
                </button>
                <button className={`tab-btn ${activeTab === 'quality' ? 'active' : ''}`} onClick={() => setActiveTab('quality')}>
                  <ShieldAlert size={18} /> Bias & Quality
                </button>
              </div>

              <div className="tab-content glass-panel">
                {activeTab === 'summary' && (
                  <div className="content-pane slide-up">
                    <div className="markdown-block highlight-box">
                      <h3>Dataset Summary</h3>
                      <Markdown>{docsResult.summary}</Markdown>
                    </div>
                    <div className="markdown-block mt-6">
                      <h3>Potential NLP/ML Use Cases</h3>
                      <Markdown>{docsResult.use_cases}</Markdown>
                    </div>
                  </div>
                )}

                {activeTab === 'schema' && (
                  <div className="content-pane slide-up">
                    <h3>Column Documentation</h3>
                    <div className="columns-grid">
                      {docsResult.column_docs.map((col, idx) => {
                        const schemaStats = analysisResult.schema[col.name];
                        return (
                          <div key={idx} className="column-card">
                            <div className="col-header">
                              <h4>{col.name}</h4>
                              <span className={`type-badge ${col.type.toLowerCase()}`}>{col.type}</span>
                            </div>
                            <p className="col-meaning">{col.meaning}</p>
                            
                            <div className="col-stats">
                              <div className="stat-item">
                                <span>Missing:</span>
                                <strong>{schemaStats?.missing_count} ({schemaStats?.missing_percentage}%)</strong>
                              </div>
                              <div className="stat-item">
                                <span>Unique:</span>
                                <strong>{schemaStats?.unique_count}</strong>
                              </div>
                            </div>
                            
                            {col.notes && <div className="col-notes">💡 {col.notes}</div>}
                          </div>
                        );
                      })}
                    </div>
                  </div>
                )}

                {activeTab === 'quality' && (
                  <div className="content-pane slide-up">
                    <div className="markdown-block warning-box">
                      <h3>Bias & Quality Assessment</h3>
                      <Markdown>{docsResult.bias_and_quality}</Markdown>
                    </div>
                    
                    <div className="data-quality-grid mt-6">
                      <div className="quality-card">
                        <h4>Total Missing Cells</h4>
                        <div className="big-number">{analysisResult.metrics.total_missing}</div>
                      </div>
                      <div className="quality-card">
                        <h4>Duplicate Rows</h4>
                        <div className="big-number">{analysisResult.metrics.duplicates}</div>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
