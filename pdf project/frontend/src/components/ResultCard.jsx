import { useState } from 'react';
import { getAudioUrl, getJsonUrl } from '../api';

function ResultCard({ jobData, jobId, activeTab, setActiveTab }) {
  const [copied, setCopied] = useState(false);

  const tabs = [
    { id: 'summary', label: 'Summary' },
    { id: 'mcqs', label: 'MCQs' },
    { id: 'flashcards', label: 'Flashcards' },
    { id: 'questions', label: 'Questions' },
    { id: 'audio', label: 'Audio' },
  ];

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const exportToText = (content) => {
    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `study_materials_${jobId}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const renderSummary = () => {
    const { summary, key_points } = jobData;
    const content = `KEY POINTS:\n${key_points?.map((p, i) => `${i + 1}. ${p}`).join('\n') || 'N/A'}\n\nSUMMARY:\n${summary || 'N/A'}`;

    return (
      <div className="space-y-4">
        <div className="flex justify-end gap-2 mb-4">
          <button
            onClick={() => copyToClipboard(content)}
            className="px-4 py-2 bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200 text-sm"
          >
            {copied ? '✓ Copied' : 'Copy'}
          </button>
          <button
            onClick={() => exportToText(content)}
            className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 text-sm"
          >
            Export to TXT
          </button>
        </div>

        {key_points && key_points.length > 0 && (
          <div>
            <h3 className="text-lg font-semibold mb-2">Key Points</h3>
            <ul className="list-disc list-inside space-y-1 text-gray-700">
              {key_points.map((point, i) => (
                <li key={i}>{point}</li>
              ))}
            </ul>
          </div>
        )}

        {summary && (
          <div>
            <h3 className="text-lg font-semibold mb-2">Summary</h3>
            <p className="text-gray-700 whitespace-pre-wrap">{summary}</p>
          </div>
        )}
      </div>
    );
  };

  const renderMCQs = () => {
    const { mcqs } = jobData;
    if (!mcqs || mcqs.length === 0) {
      return <p className="text-gray-600">No MCQs generated.</p>;
    }

    const content = mcqs
      .map(
        (mcq, i) =>
          `${i + 1}. ${mcq.question}\n${mcq.options
            .map((opt, j) => `   ${String.fromCharCode(65 + j)}. ${opt.text}${opt.is_correct ? ' ✓' : ''}`)
            .join('\n')}\n   Explanation: ${mcq.explanation}\n`
      )
      .join('\n');

    return (
      <div className="space-y-6">
        <div className="flex justify-end gap-2 mb-4">
          <button
            onClick={() => copyToClipboard(content)}
            className="px-4 py-2 bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200 text-sm"
          >
            {copied ? '✓ Copied' : 'Copy All'}
          </button>
          <button
            onClick={() => exportToText(content)}
            className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 text-sm"
          >
            Export to TXT
          </button>
        </div>

        {mcqs.map((mcq, i) => (
          <div key={i} className="border border-gray-200 rounded-lg p-4">
            <h4 className="font-semibold mb-3">
              {i + 1}. {mcq.question}
            </h4>
            <ul className="space-y-2 mb-3">
              {mcq.options.map((option, j) => (
                <li
                  key={j}
                  className={`p-2 rounded ${
                    option.is_correct
                      ? 'bg-green-50 border border-green-200'
                      : 'bg-gray-50'
                  }`}
                >
                  <span className="font-medium">
                    {String.fromCharCode(65 + j)}.
                  </span>{' '}
                  {option.text}
                  {option.is_correct && (
                    <span className="ml-2 text-green-600 font-semibold">✓</span>
                  )}
                </li>
              ))}
            </ul>
            <div className="mt-3 p-3 bg-blue-50 rounded">
              <p className="text-sm text-gray-700">
                <strong>Explanation:</strong> {mcq.explanation}
              </p>
            </div>
          </div>
        ))}
      </div>
    );
  };

  const renderFlashcards = () => {
    const { flashcards } = jobData;
    if (!flashcards || flashcards.length === 0) {
      return <p className="text-gray-600">No flashcards generated.</p>;
    }

    const content = flashcards
      .map((fc, i) => `Card ${i + 1}:\nFront: ${fc.front}\nBack: ${fc.back}\n`)
      .join('\n');

    return (
      <div className="space-y-4">
        <div className="flex justify-end gap-2 mb-4">
          <button
            onClick={() => copyToClipboard(content)}
            className="px-4 py-2 bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200 text-sm"
          >
            {copied ? '✓ Copied' : 'Copy All'}
          </button>
          <button
            onClick={() => exportToText(content)}
            className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 text-sm"
          >
            Export to TXT
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {flashcards.map((fc, i) => (
            <div
              key={i}
              className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow"
            >
              <div className="mb-2">
                <span className="text-xs font-semibold text-gray-500">FRONT</span>
                <p className="mt-1 font-medium text-gray-900">{fc.front}</p>
              </div>
              <div className="pt-3 border-t border-gray-200">
                <span className="text-xs font-semibold text-gray-500">BACK</span>
                <p className="mt-1 text-gray-700">{fc.back}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  };

  const renderQuestions = () => {
    const { short_answer_questions } = jobData;
    if (!short_answer_questions || short_answer_questions.length === 0) {
      return <p className="text-gray-600">No questions generated.</p>;
    }

    const content = short_answer_questions
      .map(
        (q, i) =>
          `${i + 1}. ${q.question}\n   Answer: ${q.answer}\n`
      )
      .join('\n');

    return (
      <div className="space-y-4">
        <div className="flex justify-end gap-2 mb-4">
          <button
            onClick={() => copyToClipboard(content)}
            className="px-4 py-2 bg-gray-100 text-gray-700 rounded-md hover:bg-gray-200 text-sm"
          >
            {copied ? '✓ Copied' : 'Copy All'}
          </button>
          <button
            onClick={() => exportToText(content)}
            className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 text-sm"
          >
            Export to TXT
          </button>
        </div>

        {short_answer_questions.map((q, i) => (
          <div key={i} className="border border-gray-200 rounded-lg p-4">
            <h4 className="font-semibold mb-2">
              {i + 1}. {q.question}
            </h4>
            <div className="mt-3 p-3 bg-gray-50 rounded">
              <p className="text-sm text-gray-700">
                <strong>Answer:</strong> {q.answer}
              </p>
            </div>
          </div>
        ))}
      </div>
    );
  };

  const renderAudio = () => {
    const audioUrl = getAudioUrl(jobId);

    return (
      <div className="space-y-4">
        <div className="bg-white border border-gray-200 rounded-lg p-6 text-center">
          <h3 className="text-lg font-semibold mb-4">Audio Summary</h3>
          <audio controls className="w-full mb-4">
            <source src={audioUrl} type="audio/mpeg" />
            Your browser does not support the audio element.
          </audio>
          <div className="flex justify-center gap-2">
            <a
              href={audioUrl}
              download={`summary_${jobId}.mp3`}
              className="px-4 py-2 bg-indigo-600 text-white rounded-md hover:bg-indigo-700 text-sm"
            >
              Download Audio
            </a>
            <a
              href={getJsonUrl(jobId)}
              download={`results_${jobId}.json`}
              className="px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700 text-sm"
            >
              Download JSON
            </a>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="bg-white rounded-lg shadow-lg">
      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="flex space-x-1 px-4" aria-label="Tabs">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                activeTab === tab.id
                  ? 'border-indigo-500 text-indigo-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </nav>
      </div>

      {/* Tab Content */}
      <div className="p-6">
        {activeTab === 'summary' && renderSummary()}
        {activeTab === 'mcqs' && renderMCQs()}
        {activeTab === 'flashcards' && renderFlashcards()}
        {activeTab === 'questions' && renderQuestions()}
        {activeTab === 'audio' && renderAudio()}
      </div>
    </div>
  );
}

export default ResultCard;

