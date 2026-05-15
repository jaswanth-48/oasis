import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { Component } from 'react';
import Dashboard from './pages/Dashboard';
import GateWizard from './pages/GateWizard';
import ScoreReport from './pages/ScoreReport';
import Navbar from './components/Navbar';

class ErrorBoundary extends Component {
  constructor(props) { super(props); this.state = { error: null }; }
  static getDerivedStateFromError(error) { return { error: error.message }; }
  render() {
    if (this.state.error) {
      return (
        <div style={{ padding: '40px', fontFamily: 'monospace' }}>
          <h2 style={{ color: '#dc2626' }}>⚠️ OASIS crashed — error:</h2>
          <pre style={{ background: '#fef2f2', padding: '20px', borderRadius: '8px',
            color: '#991b1b', fontSize: '13px', marginTop: '16px', whiteSpace: 'pre-wrap' }}>
            {this.state.error}
          </pre>
          <button onClick={() => window.location.reload()}
            style={{ marginTop: '16px', padding: '8px 20px', background: '#4f46e5',
              color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer' }}>
            Reload
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}

export default function App() {
  return (
    <ErrorBoundary>
      <BrowserRouter>
        <Toaster position="top-right" />
        <Navbar />
        <div className="min-h-screen bg-slate-50">
          <Routes>
            <Route path="/"                       element={<Dashboard />} />
            <Route path="/usecase/:id/gate/:gate" element={<GateWizard />} />
            <Route path="/usecase/:id/report"     element={<ScoreReport />} />
          </Routes>
        </div>
      </BrowserRouter>
    </ErrorBoundary>
  );
}
