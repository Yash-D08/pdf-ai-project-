import { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import Upload from './pages/Upload';
import Status from './pages/Status';
import './App.css';

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
        <header className="bg-white shadow-sm">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
            <h1 className="text-2xl font-bold text-gray-900">
              📚 PDF Study Automation
            </h1>
            <p className="text-sm text-gray-600 mt-1">
              Convert PDFs into study materials automatically
            </p>
          </div>
        </header>

        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <Routes>
            <Route path="/" element={<Upload />} />
            <Route path="/job/:jobId" element={<Status />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>

        <footer className="mt-12 py-6 text-center text-sm text-gray-600">
          <p>PDF Study Automation MVP © 2024</p>
        </footer>
      </div>
    </Router>
  );
}

export default App;

