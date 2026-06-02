import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';
import { getUseCase, getGate, saveGate, autofillGate } from '../api';
import GateProgress, { GATES } from '../components/GateProgress';
import AIAssistant from '../components/AIAssistant';
import Gate1 from '../components/gates/Gate1';
import Gate2 from '../components/gates/Gate2';
import Gate3 from '../components/gates/Gate3';
import Gate4 from '../components/gates/Gate4';
import Gate5 from '../components/gates/Gate5';
import Gate6 from '../components/gates/Gate6';

const GATE_COMPONENTS = { 1: Gate1, 2: Gate2, 3: Gate3, 4: Gate4, 5: Gate5, 6: Gate6 };

const GATE_INFO = {
  1: { title: 'Opportunity Qualification', desc: 'Evaluate if this process is a good candidate for Agentic AI', color: 'from-violet-500 to-indigo-600' },
  2: { title: 'Architecture Blueprint', desc: 'Design the system integration and agent structure', color: 'from-blue-500 to-cyan-600' },
  3: { title: 'Safety & Governance', desc: 'Define guardrails, decision boundaries and compliance controls', color: 'from-orange-500 to-red-600' },
  4: { title: 'Intelligence Design', desc: 'Map business rules, decision logic and learning loops', color: 'from-emerald-500 to-teal-600' },
  5: { title: 'Simulation & Stress Testing', desc: 'Validate agent behaviour before go-live', color: 'from-pink-500 to-rose-600' },
  6: { title: 'Continuous Optimization', desc: 'Monitor, measure and improve the agent over time', color: 'from-amber-500 to-orange-600' },
};

const GATE_REQUIRED_FIELDS = {
  1: [
    'business_fn','oracle_module','process_desc','decision_intensity','exception_freq','manual_dependency',
    'sla_delays','revenue_leakage','error_frequency','scalability_limit','business_impact_score',
    'business_impact_remarks','process_friction_score','process_friction_remarks','data_readiness_score',
    'data_readiness_remarks','governance_feasibility_score','governance_feasibility_remarks',
    'implementation_complexity_score','implementation_complexity_remarks','kpi_impacted','pct_improvement',
    'effort_reduction','financial_impact',
  ],
  2: [
    'oracle_module','integration_method','data_sources','processing_mode','agent_type','llm_layer',
    'rule_engine','memory_type','external_systems','policy_engine','human_loop_points',
    'escalation_trigger','logging_mechanism','data_classification','masking_required',
    'access_roles','hosting_model','architecture_notes',
  ],
  3: [
    'governance_level','max_transaction_value','confidence_threshold','restricted_actions',
    'mandatory_approval','compliance_risks','data_exposure_risks','override_mechanism',
    'rollback_process','log_retention','monitoring_freq','exception_reporting','governance_owner',
  ],
  4: [
    'oracle_objects','workflow_states','pricing_logic','exception_types','deterministic_rules',
    'ai_reasoning','hybrid_model','feedback_method','correction_loop','improvement_cycle',
    'performance_kpis','edge_cases','ambiguity_strategy','escalation_triggers',
  ],
  5: [
    'total_scenarios','normal_coverage','exception_coverage','high_risk_coverage',
    'decision_accuracy_target','decision_accuracy_achieved','false_positive_rate_target',
    'false_positive_rate_achieved','processing_time_target','processing_time_achieved',
    'human_override_rate_target','human_override_rate_achieved','prompt_injection_tested',
    'policy_breach_tested','data_integrity_validated','performance_validated',
    'stress_test_notes','go_live_status','approval_authority',
  ],
  6: [
    'action_accuracy','false_positive','override_frequency','roi_achieved','adoption_rate',
    'sla_adherence','policy_updates','prompt_tuning','model_updates','issues_detected',
    'corrective_actions','planned_improvements','next_review_date','improvement_cycle',
    'agent_health','reviewed_by',
  ],
};

const isGateDataComplete = (gateNum, data) => {
  const fields = GATE_REQUIRED_FIELDS[gateNum] || [];
  return fields.every(k => {
    const value = data?.[k];
    return value !== undefined && value !== null && `${value}`.trim().length > 0;
  });
};

export default function GateWizard() {
  const { id, gate } = useParams();
  const gateNum = parseInt(gate);
  const navigate = useNavigate();

  const [useCase, setUseCase] = useState(null);
  const [gateData, setGateData] = useState({});
  const [completedGates, setCompletedGates] = useState([]);
  const [saving, setSaving] = useState(false);
  const [showAI, setShowAI] = useState(false);
  const [autoFilling, setAutoFilling] = useState(false);
  const [autoFillDone, setAutoFillDone] = useState(false);

  useEffect(() => {
    const load = async () => {
      try {
        const [ucRes, gRes] = await Promise.all([
          getUseCase(id),
          getGate(id, gateNum),
        ]);
        setUseCase(ucRes.data);
        // Parse gate data — SQLite JSON column can return a string instead of object
        let existingData = gRes.data.data || {};
        if (typeof existingData === 'string') {
          try { existingData = JSON.parse(existingData); } catch { existingData = {}; }
        }
        const hasData = Object.keys(existingData).length > 0;
        const completeData = hasData && isGateDataComplete(gateNum, existingData);
        setGateData(existingData);
        setAutoFillDone(completeData);

        const completed = [];
        for (let g = 1; g <= 6; g++) {
          if (g < ucRes.data.current_gate) completed.push(g);
        }
        setCompletedGates(completed);
      } catch {
        toast.error('Failed to load gate data');
      }
    };
    load();
  }, [id, gateNum]);

  const handleAutoFill = async (uc) => {
  const ucData = uc || useCase;
  if (!ucData) return;
  setAutoFilling(true);
  const toastId = toast.loading(`🤖 AI is thinking and filling Gate ${gateNum}...`, { duration: 60000 });
  try {
    const res = await autofillGate(id, gateNum);
    // Parse data — ensure we always get an object not a string
    let filled = res.data.data || {};
    if (typeof filled === 'string') {
      try { filled = JSON.parse(filled); } catch { filled = {}; }
    }

    // 👇 NEW CHECK: verify we actually got data
    if (!filled || Object.keys(filled).length === 0) {
      toast.dismiss(toastId);
      toast.error('AI returned no data. Please try again or fill manually.', { duration: 5000 });
      setAutoFilling(false);
      return;
    }

    // Optional: warn if some required fields are missing
    const requiredFields = GATE_REQUIRED_FIELDS[gateNum] || [];
    const missing = requiredFields.filter(f => !filled[f] || filled[f] === '');
    if (missing.length > 0) {
      toast.warning(`AI filled partially. Missing: ${missing.slice(0,3).join(', ')}${missing.length>3 ? '...' : ''}`, { duration: 5000 });
    }

    setGateData(filled);
    setAutoFillDone(true);
    toast.dismiss(toastId);
    toast.success('✨ AI has filled all fields! Review and edit if needed.', { duration: 4000 });
  } catch (e) {
    toast.dismiss(toastId);
    if (e.response?.status === 503) {
      toast.error('⚠️ Ollama AI is not running. Please start it with: ollama serve', { duration: 6000 });
    } else {
      toast.error('AI auto-fill failed. You can fill manually or try again.', { duration: 4000 });
    }
  } finally {
    setAutoFilling(false);
  }
};

  const handleSave = async (markComplete = false) => {
    setSaving(true);
    try {
      await saveGate(id, gateNum, { data: gateData, completed: markComplete });
      if (markComplete) {
        toast.success(`Gate ${gateNum} completed! ✅`);
        if (gateNum < 6) {
          setTimeout(() => navigate(`/usecase/${id}/gate/${gateNum + 1}`), 800);
        } else {
          setTimeout(() => navigate(`/usecase/${id}/report`), 800);
        }
      } else {
        toast.success('Progress saved');
      }
    } catch {
      toast.error('Save failed');
    } finally {
      setSaving(false);
    }
  };

  if (!useCase) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-slate-400 animate-pulse">Loading gate...</div>
      </div>
    );
  }

  const info = GATE_INFO[gateNum];
  const GateForm = GATE_COMPONENTS[gateNum];

  return (
    <div className="max-w-5xl mx-auto px-4 py-6">
      {/* Breadcrumb */}
      <div className="flex items-center gap-2 text-xs text-slate-400 mb-4">
        <button onClick={() => navigate('/')} className="hover:text-indigo-600 transition-colors">Dashboard</button>
        <span>›</span>
        <span className="text-slate-600 font-medium">{useCase.title}</span>
        <span>›</span>
        <span className="text-indigo-600 font-semibold">Gate {gateNum}</span>
      </div>

      {/* Use Case Header */}
      <div className="bg-white rounded-2xl border border-slate-200 p-5 mb-5">
        <div className="flex items-start justify-between mb-4">
          <div>
            <h1 className="text-xl font-black text-slate-800">{useCase.title}</h1>
            <p className="text-sm text-slate-400 mt-0.5">{useCase.business_fn} · {useCase.oracle_module}</p>
          </div>
          <button
            onClick={() => navigate(`/usecase/${id}/report`)}
            className="text-xs bg-slate-100 hover:bg-slate-200 text-slate-600 px-3 py-1.5 rounded-lg transition-colors"
          >
            📊 View Score Report
          </button>
        </div>
        <GateProgress ucId={id} currentGate={gateNum} completedGates={completedGates} />
      </div>

      {/* Gate Header */}
      <div className={`bg-gradient-to-r ${info.color} rounded-2xl p-5 mb-5 text-white`}>
        <div className="text-xs font-semibold opacity-70 uppercase tracking-widest mb-1">Gate {gateNum} of 6</div>
        <h2 className="text-2xl font-black">{info.title}</h2>
        <p className="text-sm opacity-80 mt-1">{info.desc}</p>
      </div>

      {/* AI Auto-Fill Banner */}
      {autoFilling ? (
        <div className="bg-indigo-50 border-2 border-indigo-300 rounded-2xl p-5 mb-5 flex items-center gap-4">
          <div className="text-3xl animate-spin">🤖</div>
          <div>
            <div className="font-bold text-indigo-800">AI is thinking and filling your form...</div>
            <div className="text-sm text-indigo-600 mt-0.5">Analysing your use case and generating all fields. Please wait 20-30 seconds.</div>
          </div>
        </div>
      ) : autoFillDone ? (
        <div className="bg-green-50 border-2 border-green-300 rounded-2xl p-4 mb-5 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="text-2xl">✨</span>
            <div>
              <div className="font-bold text-green-800">AI has filled all fields for you!</div>
              <div className="text-sm text-green-600">Review the content below. Edit anything that needs changing, then click Complete.</div>
            </div>
          </div>
          <button
            onClick={() => handleAutoFill()}
            disabled={autoFilling}
            className="text-xs bg-white border border-green-300 text-green-700 px-3 py-2 rounded-lg hover:bg-green-50 transition-colors whitespace-nowrap"
          >
            🔄 Re-generate
          </button>
        </div>
      ) : (
        <div className="bg-slate-50 border-2 border-slate-200 rounded-2xl p-4 mb-5 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="text-2xl">💡</span>
            <div>
              <div className="font-bold text-slate-800">Click to auto-fill this gate with AI</div>
              <div className="text-sm text-slate-600">Use Ollama to generate Gate {gateNum} content from your use case.</div>
            </div>
          </div>
          <button
            onClick={() => handleAutoFill()}
            disabled={autoFilling}
            className="text-xs bg-slate-900 text-white px-3 py-2 rounded-lg hover:bg-slate-800 transition-colors whitespace-nowrap"
          >
            🤖 Auto-Fill Gate {gateNum}
          </button>
        </div>
      )}

      {/* AI Chat Toggle */}
      <div className="flex justify-end mb-4">
        <button
          onClick={() => setShowAI(v => !v)}
          className={`text-xs flex items-center gap-2 px-3 py-2 rounded-lg border transition-all
            ${showAI ? 'bg-indigo-600 text-white border-indigo-600' : 'bg-white text-indigo-700 border-indigo-300 hover:bg-indigo-50'}`}
        >
          <span>💬</span> {showAI ? 'Hide AI Chat' : 'Ask AI a Question'}
        </button>
      </div>

      {showAI && (
        <div className="mb-5">
          <AIAssistant
            gateLabel={`Gate ${gateNum}: ${info.title}`}
            context={`Use Case: ${useCase.title}. Business Function: ${useCase.business_fn}. Oracle Module: ${useCase.oracle_module}.`}
          />
        </div>
      )}

      {/* Gate Form */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 mb-5">
        {GateForm && <GateForm data={gateData} onChange={setGateData} />}
      </div>

      {/* Action Buttons */}
      <div className="flex items-center justify-between">
        <div className="flex gap-2">
          {gateNum > 1 && (
            <button onClick={() => navigate(`/usecase/${id}/gate/${gateNum - 1}`)} className="btn-secondary">
              ← Previous Gate
            </button>
          )}
          <button onClick={() => navigate('/')} className="btn-secondary">← Dashboard</button>
        </div>
        <div className="flex gap-2">
          {gateNum === 6 ? (
            <>
              <button onClick={() => navigate(`/usecase/${id}/report`)} className="btn-secondary">
                📊 View Report
              </button>
              <button
                onClick={async () => { await handleSave(true); navigate('/'); }}
                disabled={saving} className="btn-primary disabled:opacity-50">
                {saving ? 'Saving...' : '💾 Save & Back to Dashboard'}
              </button>
            </>
          ) : (
            <>
              <button onClick={() => handleSave(false)} disabled={saving} className="btn-secondary disabled:opacity-50">
                {saving ? 'Saving...' : '💾 Save Draft'}
              </button>
              <button onClick={() => handleSave(true)} disabled={saving} className="btn-primary disabled:opacity-50">
                {saving ? 'Saving...' : `✅ Complete & Go to Gate ${gateNum + 1} →`}
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
