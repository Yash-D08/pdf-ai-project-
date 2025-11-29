import { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { getJobStatus, getAudioUrl, getJsonUrl } from '../api';
import ResultCard from '../components/ResultCard';

function Status() {
  const { jobId } = useParams();
  const [jobData, setJobData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('summary');

  useEffect(() => {
    if (!jobId) return;

    const pollStatus = async () => {
      try {
        const data = await getJobStatus(jobId);
        setJobData(data);
        setError(null);

        // Continue polling if job is not done or error
        if (data.status !== 'done' && data.status !== 'error') {
          setTimeout(pollStatus, 2000); // Poll every 2 seconds
        } else {
          setLoading(false);
        }
      } catch (err) {
        setError(err.message || 'Failed to fetch job status');
        setLoading(false);
      }
    };

    pollStatus();
  }, [jobId]);

  if (error) {
    return (
      <div className="max-w-4xl mx-auto">
        <div className="bg-red-50 border border-red-200 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-red-800 mb-2">Error</h3>
          <p className="text-red-600">{error}</p>
        </div>
      </div>
    );
  }

  if (!jobData) {
    return (
      <div className="max-w-4xl mx-auto">
        <div className="bg-white rounded-lg shadow-lg p-8 text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading job status...</p>
        </div>
      </div>
    );
  }

  const { status, progress, error: jobError } = jobData;
  const isProcessing = status !== 'done' && status !== 'error';

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Job Status Card */}
      <div className="bg-white rounded-lg shadow-lg p-6">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="text-xl font-bold text-gray-900">Job Status</h2>
            <p className="text-sm text-gray-600 mt-1">Job ID: {jobId}</p>
          </div>
          <span
            className={`px-3 py-1 rounded-full text-sm font-medium ${
              status === 'done'
                ? 'bg-green-100 text-green-800'
                : status === 'error'
                ? 'bg-red-100 text-red-800'
                : 'bg-blue-100 text-blue-800'
            }`}
          >
            {status.toUpperCase()}
          </span>
        </div>

        {/* Progress Bar */}
        {isProcessing && (
          <div className="space-y-2">
            <div className="flex justify-between text-sm text-gray-600">
              <span>
                {status === 'queued' && 'Queued for processing...'}
                {status === 'extracting' && 'Extracting text from PDF...'}
                {status === 'chunking' && 'Splitting into chunks...'}
                {status === 'generating' && 'Generating study materials...'}
              </span>
              <span>{Math.round(progress || 0)}%</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className="bg-indigo-600 h-2 rounded-full transition-all duration-300"
                style={{ width: `${progress || 0}%` }}
              ></div>
            </div>
          </div>
        )}

        {jobError && (
          <div className="mt-4 bg-red-50 border border-red-200 rounded-md p-4">
            <p className="text-sm text-red-800">{jobError}</p>
          </div>
        )}
      </div>

      {/* Results */}
      {status === 'done' && jobData.summary && (
        <ResultCard
          jobData={jobData}
          jobId={jobId}
          activeTab={activeTab}
          setActiveTab={setActiveTab}
        />
      )}
    </div>
  );
}

export default Status;

