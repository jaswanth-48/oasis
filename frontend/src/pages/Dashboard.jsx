import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';
import { getUseCases, deleteUseCase } from '../api';
import axios from 'axios';

const api = axios.create({ baseURL: 'http://localhost:8000' });

const STATUS_COLORS = {
  draft:     'bg-slate-100 text-slate-600',
  active:    'bg-blue-100 text-blue-700',
  completed: 'bg-green-100 text-green-700',
};

const EXAMPLES = [
  "Our finance team manually reviews and approves 500+ vendor invoices every week in Oracle ERP. Each invoice takes 15 minutes to check PO matching, vendor details and amount limits. We have frequent delays and occasional duplicate payments.",
  "HR managers spend 3 hours daily screening job applications in Oracle HCM. We receive 200+ CVs per week and need to shortlist candidates based on skills, experience and role fit before scheduling interviews.",
  "Our supply chain team manually monitors stock levels across 12 warehouses in Oracle SCM and raises purchase orders when items fall below threshold. This takes 4 hours daily and often results in stockouts or overstock.",
];

function NewUseCaseModal({ onClose, onCreate }) {
  const [text, setText] = useState('');
  const [loading, setLoading] = useState(false);
  const [phase, setPhase] = useState('idle');
  const [showProgress, setShowProgress] = useState(false);
  const [progressCompleted, setProgressCompleted] = useState(0);
  const intervalRef = useRef(null);   // to store interval ID

  // Cleanup interval when modal unmounts
  useEffect(() => {
    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, []);

  const submit = async () => {
    if (!text.trim() || text.trim().length < 20) {
      return toast.error('Please describe your scenario in at least a few sentences');
    }
    setLoading(true);
    setPhase('reading');
    try {
      setTimeout(() => setPhase('creating'), 3000);
      const res = await api.post('/usecases/from-text', { text: text.trim() });
      setPhase('done');
      const newUc = res.data;

      // Show progress modal and start polling
      setShowProgress(true);
      setLoading(false);

      intervalRef.current = setInterval(async () => {
        try {
          const statusRes = await api.get(`/usecases/${newUc.id}/gates-status`);
          setProgressCompleted(statusRes.data.completed.length);
          if (statusRes.data.ready) {
            clearInterval(intervalRef.current);
            intervalRef.current = null;
            setShowProgress(false);
            onCreate(newUc);   // this will navigate to gate 1
            onClose();         // close the creation modal
          }
        } catch (err) {
          console.error("Progress check failed", err);
        }
      }, 2000);

    } catch (e) {
      toast.error('Could not create use case. Is the backend running?');
      setPhase('idle');
      setLoading(false);
    }
  };

  const phaseMsg = {
    idle:     null,
    reading:  '🤖 AI is reading your scenario...',
    creating: '✨ Extracting title, module and business function...',
    done:     '✅ Done!',
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-2xl">
        <div className="bg-gradient-to-r from-indigo-600 to-indigo-800 rounded-t-2xl p-6 text-white">
          <h2 className="text-xl font-black">Describe Your Business Scenario</h2>
          <p className="text-indigo-200 text-sm mt-1">
            Write in plain English — the AI will understand your scenario and create the use case. Then fill gates manually one by one.
          </p>
        </div>
        <div className="p-6">
          <textarea
            rows={7}
            value={text}
            onChange={e => setText(e.target.value)}
            disabled={loading}
            placeholder="Describe your business process or problem in plain English... (min 20 characters)"
            className="w-full border-2 border-slate-200 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-indigo-500 resize-none bg-white disabled:opacity-60 leading-relaxed"
          />
          <div className="flex justify-between items-center mt-1 mb-4">
            <span className="text-xs text-slate-400">{text.length} characters</span>
            {text.length < 20 && text.length > 0 && (
              <span className="text-xs text-amber-500">Please add more detail</span>
            )}
          </div>

          {phaseMsg[phase] && (
            <div className="bg-indigo-50 border border-indigo-200 rounded-xl p-3 mb-4 flex items-center gap-3">
              <div className="animate-spin text-lg">⚙️</div>
              <span className="text-sm text-indigo-700 font-medium">{phaseMsg[phase]}</span>
            </div>
          )}

          <div className="mb-4">
            <p className="text-xs text-slate-400 mb-2 font-medium uppercase tracking-wide">Quick examples — click to use:</p>
            <div className="space-y-2">
              {EXAMPLES.map((ex, i) => (
                <button
                  key={i}
                  onClick={() => setText(ex)}
                  disabled={loading}
                  className="w-full text-left text-xs bg-slate-50 hover:bg-indigo-50 border border-slate-200 hover:border-indigo-300 text-slate-600 hover:text-indigo-700 px-3 py-2 rounded-lg transition-all line-clamp-2 disabled:opacity-50"
                >
                  {ex}
                </button>
              ))}
            </div>
          </div>

          <div className="flex justify-end gap-3">
            <button onClick={onClose} disabled={loading} className="btn-secondary">Cancel</button>
            <button
              onClick={submit}
              disabled={loading || text.trim().length < 20}
              className="btn-primary disabled:opacity-50 flex items-center gap-2"
            >
              {loading ? (
                <><span className="animate-spin">⚙️</span> AI is thinking...</>
              ) : (
                <><span>🤖</span> Let AI Analyse &amp; Create</>
              )}
            </button>
          </div>
        </div>
      </div>

      {/* Progress overlay – appears while gates are being filled */}
      {showProgress && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-white rounded-2xl p-8 max-w-md w-full text-center">
            <div className="text-4xl mb-4 animate-spin">🤖</div>
            <h3 className="text-xl font-bold mb-2">AI is filling all 6 gates...</h3>
            <p className="text-sm text-slate-500 mb-4">This may take 1-2 minutes</p>
            <div className="w-full bg-slate-200 rounded-full h-2.5 mb-2">
              <div className="bg-indigo-600 h-2.5 rounded-full transition-all duration-300" style={{ width: `${(progressCompleted / 6) * 100}%` }}></div>
            </div>
            <p className="text-xs text-slate-400">{progressCompleted} of 6 gates completed</p>
          </div>
        </div>
      )}
    </div>
  );
}

export default function Dashboard() {
  const [useCases, setUseCases] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    getUseCases()
      .then(r => setUseCases(r.data))
      .catch(() => toast.error('Cannot reach backend — is it running?'))
      .finally(() => setLoading(false));
  }, []);

  const handleDelete = async (e, id) => {
    e.stopPropagation();
    if (!confirm('Delete this use case?')) return;
    await deleteUseCase(id);
    setUseCases(prev => prev.filter(u => u.id !== id));
    toast.success('Deleted');
  };

  const stats = {
    total:     useCases.length,
    active:    useCases.filter(u => u.status === 'active').length,
    completed: useCases.filter(u => u.status === 'completed').length,
    draft:     useCases.filter(u => u.status === 'draft').length,
  };

  return (
    <div className="max-w-6xl mx-auto px-6 py-8">

      {/* Header */}
      <div className="flex items-start justify-between mb-8">
        <div>
          <h1 className="text-3xl font-black text-slate-800 tracking-tight">OASIS Dashboard</h1>
          <p className="text-slate-500 text-sm mt-1">
            Oracle Agentic AI Governance · Describe your scenario — AI does the rest
          </p>
        </div>
        <button
          onClick={() => setShowModal(true)}
          className="btn-primary flex items-center gap-2 text-base px-5 py-2.5"
        >
          <span className="text-lg">+</span> New Use Case
        </button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-4 gap-4 mb-8">
        {[
          { label: 'Total', val: stats.total, color: 'bg-indigo-50 text-indigo-700' },
          { label: 'Active', val: stats.active, color: 'bg-blue-50 text-blue-700' },
          { label: 'Completed', val: stats.completed, color: 'bg-green-50 text-green-700' },
          { label: 'Draft', val: stats.draft, color: 'bg-slate-100 text-slate-600' },
        ].map(s => (
          <div key={s.label} className={`rounded-2xl p-5 ${s.color}`}>
            <div className="text-3xl font-black">{s.val}</div>
            <div className="text-xs font-medium mt-1 opacity-80">{s.label} Use Cases</div>
          </div>
        ))}
      </div>

      {/* Oracle Status Banner */}


      {/* Gate Banner */}
      <div className="bg-gradient-to-r from-indigo-700 to-indigo-900 rounded-2xl p-5 mb-8 text-white">
        <div className="text-xs font-semibold opacity-60 mb-2 uppercase tracking-widest">OASIS — 6 Non-Negotiable Gates</div>
        <div className="flex gap-2 flex-wrap">
          {['O – Opportunity','A – Architecture','S – Safety','I – Intelligence','S – Simulation','C – Continuous'].map((g, i) => (
            <div key={i} className="bg-white/10 rounded-lg px-3 py-1.5 text-xs font-semibold">{g}</div>
          ))}
        </div>
        <p className="text-indigo-200 text-xs mt-3">
          Click "+ New Use Case" → type your scenario → AI fills all 6 gates automatically
        </p>
      </div>

      {/* Use Case Cards */}
      {loading ? (
        <div className="text-center py-20 text-slate-400 animate-pulse">Loading...</div>
      ) : useCases.length === 0 ? (
        <div className="text-center py-20 bg-white rounded-2xl border-2 border-dashed border-slate-200">
          <div className="text-5xl mb-4">🤖</div>
          <h3 className="text-slate-700 font-bold text-lg">No use cases yet</h3>
          <p className="text-slate-400 text-sm mt-2 mb-6 max-w-sm mx-auto">
            Click the button below and describe your business scenario — AI does the rest!
          </p>
          <button onClick={() => setShowModal(true)} className="btn-primary px-6 py-2.5">
            🤖 Create First Use Case
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {useCases.map(uc => (
            <div
              key={uc.id}
              onClick={() => navigate(uc.status === 'completed' ? `/usecase/${uc.id}/report` : `/usecase/${uc.id}/gate/1`)}
              className="bg-white rounded-2xl border border-slate-200 p-5 cursor-pointer hover:shadow-md hover:border-indigo-300 transition-all group"
            >
              <div className="flex items-start justify-between mb-2">
                <h3 className="font-bold text-slate-800 text-sm group-hover:text-indigo-700 transition-colors flex-1 pr-2">
                  {uc.title}
                </h3>
                <button
                  onClick={e => handleDelete(e, uc.id)}
                  className="text-slate-300 hover:text-red-400 text-xl leading-none transition-colors"
                >×</button>
              </div>

              {(uc.business_fn || uc.oracle_module) && (
                <p className="text-xs text-indigo-600 font-medium mb-2">
                  {uc.business_fn}{uc.business_fn && uc.oracle_module ? ' · ' : ''}{uc.oracle_module}
                </p>
              )}

              <p className="text-xs text-slate-500 mb-4 line-clamp-2 leading-relaxed">
                {uc.raw_input || uc.description || 'No description'}
              </p>

              {/* Gate progress bar */}
              <div className="flex gap-1 mb-3">
                {[1,2,3,4,5,6].map(g => (
                  <div key={g} className={`flex-1 h-1.5 rounded-full transition-all ${
                    g < uc.current_gate ? 'bg-indigo-500' :
                    g === uc.current_gate ? 'bg-indigo-200' : 'bg-slate-100'
                  }`} />
                ))}
              </div>

              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-400">Gate {Math.min(uc.current_gate, 6)} of 6</span>
                <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${STATUS_COLORS[uc.status] || STATUS_COLORS.active}`}>
                  {uc.status}
                </span>
              </div>
            </div>
          ))}
        </div>
      )}

      {showModal && (
        <NewUseCaseModal
          onClose={() => setShowModal(false)}
          onCreate={uc => {
            setUseCases(prev => [uc, ...prev]);
            navigate(`/usecase/${uc.id}/gate/1`);
          }}
        />
      )}
    </div>
  );
}
