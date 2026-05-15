import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';
import axios from 'axios';

const api = axios.create({ baseURL: 'http://localhost:8000' });

export default function OracleSetup() {
  const navigate = useNavigate();
  const [status, setStatus] = useState(null);
  const [form, setForm] = useState({ org_name: '', base_url: '', username: '', password: '' });
  const [step, setStep] = useState('check'); // check | connect | syncing | done
  const [syncResult, setSyncResult] = useState(null);
  const [showPassword, setShowPassword] = useState(false);

  useEffect(() => {
    api.get('/oracle/status').then(r => {
      setStatus(r.data);
      if (r.data.connected) setStep('done');
      else setStep('connect');
    }).catch(() => setStep('connect'));
  }, []);

  const handleConnect = async () => {
    if (!form.org_name || !form.base_url || !form.username || !form.password) {
      return toast.error('Please fill in all fields');
    }
    setStep('syncing');
    const toastId = toast.loading('Testing Oracle connection...');
    try {
      await api.post('/oracle/connect', form);
      toast.dismiss(toastId);
      toast.loading('Connected! Now pulling Oracle data...', { id: 'sync' });
      const syncRes = await api.post('/oracle/sync');
      toast.dismiss('sync');
      setSyncResult(syncRes.data);
      setStatus({ ...syncRes.data, connected: true, org_name: form.org_name });
      setStep('done');
      toast.success('Oracle data synced successfully!');
    } catch (e) {
      toast.dismiss(toastId);
      toast.dismiss('sync');
      const msg = e.response?.data?.detail || 'Connection failed';
      toast.error(msg);
      setStep('connect');
    }
  };

  const handleSync = async () => {
    setStep('syncing');
    const toastId = toast.loading('Pulling latest Oracle data...');
    try {
      const res = await api.post('/oracle/sync');
      setSyncResult(res.data);
      toast.dismiss(toastId);
      toast.success('Oracle data refreshed!');
      setStep('done');
    } catch (e) {
      toast.dismiss(toastId);
      toast.error(e.response?.data?.detail || 'Sync failed');
      setStep('done');
    }
  };

  const handleDisconnect = async () => {
    if (!confirm('This will remove all Oracle credentials and org data. Continue?')) return;
    await api.delete('/oracle/disconnect');
    setStatus(null); setSyncResult(null);
    setForm({ org_name: '', base_url: '', username: '', password: '' });
    setStep('connect');
    toast.success('Disconnected from Oracle');
  };

  return (
    <div className="max-w-3xl mx-auto px-6 py-8">

      {/* Header */}
      <div className="flex items-center gap-2 text-xs text-slate-400 mb-6">
        <button onClick={() => navigate('/')} className="hover:text-indigo-600">Dashboard</button>
        <span>›</span>
        <span className="text-indigo-600 font-semibold">Oracle ERP Connection</span>
      </div>

      <div className="bg-gradient-to-r from-indigo-700 to-indigo-900 rounded-2xl p-6 text-white mb-6">
        <h1 className="text-2xl font-black">Connect Your Oracle ERP</h1>
        <p className="text-indigo-200 text-sm mt-2">
          OASIS will pull anonymized statistics from your Oracle system — no raw data, no confidential records are ever stored.
        </p>
      </div>

      {/* Security banner */}
      <div className="bg-green-50 border-2 border-green-300 rounded-2xl p-4 mb-6">
        <div className="flex items-start gap-3">
          <span className="text-2xl">🔒</span>
          <div>
            <div className="font-bold text-green-800 text-sm">What OASIS stores vs what it discards</div>
            <div className="grid grid-cols-2 gap-4 mt-2">
              <div>
                <div className="text-xs font-semibold text-red-600 mb-1">❌ Never stored</div>
                <div className="text-xs text-slate-600 space-y-0.5">
                  <div>• Vendor names or IDs</div>
                  <div>• Invoice amounts</div>
                  <div>• Bank account numbers</div>
                  <div>• Employee names or IDs</div>
                  <div>• Raw transaction records</div>
                </div>
              </div>
              <div>
                <div className="text-xs font-semibold text-green-600 mb-1">✅ Only stored</div>
                <div className="text-xs text-slate-600 space-y-0.5">
                  <div>• Volume bands (e.g. "400-600/week")</div>
                  <div>• Error rate % (e.g. "8.2%")</div>
                  <div>• Approval rate %</div>
                  <div>• Amount bands (e.g. "$10K-$50K")</div>
                  <div>• Headcount bands per dept</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* STEP: Connect form */}
      {(step === 'connect' || step === 'syncing') && (
        <div className="bg-white rounded-2xl border border-slate-200 p-6 mb-6">
          <h2 className="font-bold text-slate-800 mb-4">Oracle Connection Details</h2>
          <div className="space-y-4">
            <div>
              <label className="text-xs text-slate-500 mb-1 block">Organization Name</label>
              <input className="input-field" value={form.org_name}
                onChange={e => setForm({...form, org_name: e.target.value})}
                placeholder="e.g. Acme Corporation" />
            </div>
            <div>
              <label className="text-xs text-slate-500 mb-1 block">Oracle Fusion Base URL</label>
              <input className="input-field" value={form.base_url}
                onChange={e => setForm({...form, base_url: e.target.value})}
                placeholder="https://yourcompany.fa.us2.oraclecloud.com" />
              <p className="text-xs text-slate-400 mt-1">This is your Oracle Cloud URL — ask your Oracle admin if unsure</p>
            </div>
            <div>
              <label className="text-xs text-slate-500 mb-1 block">Username (read-only service account)</label>
              <input className="input-field" value={form.username}
                onChange={e => setForm({...form, username: e.target.value})}
                placeholder="oasis_readonly@yourcompany.com" />
              <p className="text-xs text-slate-400 mt-1">Use a dedicated read-only service account — not your personal login</p>
            </div>
            <div>
              <label className="text-xs text-slate-500 mb-1 block">Password</label>
              <div className="relative">
                <input
                  type={showPassword ? 'text' : 'password'}
                  className="input-field pr-16"
                  value={form.password}
                  onChange={e => setForm({...form, password: e.target.value})}
                  placeholder="••••••••••••" />
                <button
                  type="button"
                  onClick={() => setShowPassword(v => !v)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-slate-400 hover:text-slate-600">
                  {showPassword ? 'Hide' : 'Show'}
                </button>
              </div>
              <p className="text-xs text-slate-400 mt-1">Stored encrypted on your local machine — never sent to any cloud</p>
            </div>
          </div>

          <div className="mt-6 flex gap-3 justify-end">
            <button onClick={() => navigate('/')} className="btn-secondary">Cancel</button>
            <button
              onClick={handleConnect}
              disabled={step === 'syncing'}
              className="btn-primary disabled:opacity-50 flex items-center gap-2">
              {step === 'syncing'
                ? <><span className="animate-spin">⚙️</span> Connecting...</>
                : <><span>🔌</span> Connect & Sync Oracle Data</>}
            </button>
          </div>
        </div>
      )}

      {/* STEP: Done / Status */}
      {step === 'done' && status && (
        <div className="space-y-4">
          <div className="bg-white rounded-2xl border border-slate-200 p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center text-xl">✅</div>
                <div>
                  <div className="font-bold text-slate-800">{status.org_name || 'Oracle ERP'}</div>
                  <div className="text-xs text-slate-400">
                    {status.last_synced
                      ? `Last synced: ${new Date(status.last_synced).toLocaleString()}`
                      : 'Synced just now'}
                  </div>
                </div>
              </div>
              <div className="flex gap-2">
                <button onClick={handleSync} className="btn-secondary text-xs">🔄 Re-sync Oracle</button>
                <button onClick={handleDisconnect} className="text-xs text-red-500 hover:text-red-700 px-3 py-2 border border-red-200 rounded-lg">Disconnect</button>
              </div>
            </div>

            {/* Org stats panel */}
            {(syncResult?.summary || status?.summary) && (
              <div className="bg-indigo-50 rounded-xl p-4">
                <div className="text-xs font-bold text-indigo-700 mb-2 uppercase tracking-wide">
                  Anonymized Oracle Stats (used for AI recommendations)
                </div>
                <p className="text-sm text-indigo-800 leading-relaxed">
                  {syncResult?.summary || status?.summary}
                </p>
              </div>
            )}
          </div>

          <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 text-sm text-amber-800">
            <strong>What happens now:</strong> When you create a new use case, the AI will use these real Oracle statistics to fill all 6 gate forms with numbers specific to your organization — not generic examples.
          </div>

          <div className="flex justify-end">
            <button onClick={() => navigate('/')} className="btn-primary">
              → Go to Dashboard
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
