import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { RadarChart, PolarGrid, PolarAngleAxis, Radar, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Cell } from 'recharts';
import { getUseCase, getScore, getGate } from '../api';
import ScoreGauge from '../components/ScoreGauge';

const GATE_LABELS = ['', 'Opportunity', 'Architecture', 'Safety', 'Intelligence', 'Simulation', 'Optimization'];

export default function ScoreReport() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [useCase, setUseCase] = useState(null);
  const [score, setScore] = useState(null);
  const [gateStatuses, setGateStatuses] = useState([]);

  useEffect(() => {
    const load = async () => {
      const [ucRes, scoreRes] = await Promise.all([getUseCase(id), getScore(id)]);
      setUseCase(ucRes.data);
      setScore(scoreRes.data);

      const statuses = await Promise.all(
        [1,2,3,4,5,6].map(g => getGate(id, g).then(r => ({ gate: g, completed: r.data.completed })))
      );
      setGateStatuses(statuses);
    };
    load().catch(console.error);
  }, [id]);

  if (!useCase || !score) {
    return <div className="flex items-center justify-center h-64 text-slate-400 animate-pulse">Loading report...</div>;
  }

  const breakdown = score.breakdown || {};
  const radarData = Object.entries(breakdown).map(([k, v]) => ({
    subject: k.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase()),
    score: v,
    fullMark: 5,
  }));

  const barData = Object.entries(breakdown).map(([k, v]) => ({
    name: k.replace(/_/g, ' ').split(' ').map(w => w[0]?.toUpperCase() + w.slice(1)).join(' '),
    score: v,
  }));

  const scoreColor = score.total >= 70 ? '#16a34a' : score.total >= 50 ? '#d97706' : '#dc2626';
  const scoreBg = score.total >= 70 ? 'bg-green-50 border-green-200' : score.total >= 50 ? 'bg-amber-50 border-amber-200' : 'bg-red-50 border-red-200';

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="flex items-center gap-2 text-xs text-slate-400 mb-5">
        <button onClick={() => navigate('/')} className="hover:text-indigo-600">Dashboard</button>
        <span>›</span>
        <span className="text-slate-600 font-medium">{useCase.title}</span>
        <span>›</span>
        <span className="text-indigo-600 font-semibold">Score Report</span>
      </div>

      <div className="bg-gradient-to-r from-indigo-700 to-indigo-900 rounded-2xl p-6 text-white mb-6">
        <div className="text-xs font-semibold opacity-70 uppercase tracking-widest mb-1">OASIS Score Report</div>
        <h1 className="text-2xl font-black">{useCase.title}</h1>
        <p className="text-sm opacity-70 mt-1">{useCase.business_fn} · {useCase.oracle_module}</p>
      </div>

      {/* Score Card */}
      <div className={`rounded-2xl border-2 p-6 mb-6 ${scoreBg}`}>
        <div className="flex items-center gap-8">
          <ScoreGauge score={score.total} size={130} />
          <div className="flex-1">
            <div className="text-4xl font-black mb-1" style={{ color: scoreColor }}>{score.total} / 100</div>
            <div className="text-slate-700 font-semibold mb-2">{score.recommendation}</div>
            <div className="text-xs text-slate-500">Based on Gate 1 (Opportunity Qualification) weighted scoring</div>
          </div>
        </div>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-2 gap-4 mb-6">
        {/* Radar */}
        <div className="bg-white rounded-2xl border border-slate-200 p-5">
          <h3 className="text-sm font-bold text-slate-700 mb-4">AI Suitability Radar</h3>
          {radarData.length > 0 ? (
            <ResponsiveContainer width="100%" height={220}>
              <RadarChart data={radarData}>
                <PolarGrid />
                <PolarAngleAxis dataKey="subject" tick={{ fontSize: 10 }} />
                <Radar name="Score" dataKey="score" stroke="#4f46e5" fill="#4f46e5" fillOpacity={0.25} />
              </RadarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-48 flex items-center justify-center text-slate-300 text-sm">Complete Gate 1 to see radar</div>
          )}
        </div>

        {/* Bar Chart */}
        <div className="bg-white rounded-2xl border border-slate-200 p-5">
          <h3 className="text-sm font-bold text-slate-700 mb-4">Score Breakdown (1–5)</h3>
          {barData.length > 0 ? (
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={barData} layout="vertical" margin={{ left: 10 }}>
                <XAxis type="number" domain={[0, 5]} tick={{ fontSize: 10 }} />
                <YAxis type="category" dataKey="name" tick={{ fontSize: 9 }} width={110} />
                <Tooltip />
                <Bar dataKey="score" radius={[0, 4, 4, 0]}>
                  {barData.map((_, i) => (
                    <Cell key={i} fill={['#6366f1','#8b5cf6','#06b6d4','#10b981','#f59e0b'][i % 5]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-48 flex items-center justify-center text-slate-300 text-sm">Complete Gate 1 to see chart</div>
          )}
        </div>
      </div>

      {/* Gate Completion Status */}
      <div className="bg-white rounded-2xl border border-slate-200 p-5 mb-6">
        <h3 className="text-sm font-bold text-slate-700 mb-4">Gate Completion Status</h3>
        <div className="grid grid-cols-3 gap-3">
          {gateStatuses.map(({ gate, completed }) => (
            <div
              key={gate}
              className={`p-4 rounded-xl border-2 flex items-center gap-3 cursor-pointer transition-all hover:shadow-sm
                ${completed ? 'border-green-300 bg-green-50' : 'border-slate-200 bg-slate-50 hover:border-indigo-300'}`}
              onClick={() => navigate(`/usecase/${id}/gate/${gate}`)}
            >
              <div className={`w-9 h-9 rounded-full flex items-center justify-center font-bold text-sm
                ${completed ? 'bg-green-500 text-white' : 'bg-slate-200 text-slate-500'}`}>
                {completed ? '✓' : gate}
              </div>
              <div>
                <div className="text-xs font-semibold text-slate-700">Gate {gate}</div>
                <div className="text-xs text-slate-400">{GATE_LABELS[gate]}</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex gap-3 justify-end">
        {useCase.status !== 'completed' && (
          <button
            onClick={() => navigate(`/usecase/${id}/gate/1`)}
            className="btn-secondary">
            ← Continue Filling Gates
          </button>
        )}
        <button onClick={() => navigate('/')} className="btn-primary">
          💾 Back to Dashboard
        </button>
      </div>
    </div>
  );
}
