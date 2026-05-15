const ScoreButton = ({ value, selected, onClick }) => (
  <button
    onClick={() => onClick(value)}
    className={`w-9 h-9 rounded-full text-sm font-bold transition-all border
      ${selected ? 'bg-indigo-600 text-white border-indigo-600 shadow-md scale-110' : 'bg-white border-slate-200 text-slate-500 hover:border-indigo-300 hover:text-indigo-600'}`}
  >{value}</button>
);

const DIMS = [
  { key: 'business_impact',          label: 'Business Impact (30%)',           guide: '1=Minimal · 2=Small improvement · 3=Moderate savings · 4=High ROI >$250K · 5=Strategic >$1M+' },
  { key: 'process_friction',         label: 'Process Friction (20%)',           guide: '1=Fully automated · 2=Low manual effort · 3=Moderate manual · 4=High decision density · 5=Very high repetitive manual' },
  { key: 'data_readiness',           label: 'Data Readiness (20%)',             guide: '1=Fragmented/unreliable · 2=Limited access · 3=Needs cleansing · 4=Structured & accessible · 5=Clean, rule-based Oracle data' },
  { key: 'governance_feasibility',   label: 'Governance Feasibility (15%)',     guide: '1=High compliance risk · 2=Complex legal risk · 3=Moderate risk · 4=Clear rule-based control · 5=Fully guardrail-enforceable' },
  { key: 'implementation_complexity',label: 'Implementation Complexity (15%)',  guide: '1=Heavy multi-module custom · 2=Complex integration · 3=Moderate custom · 4=Limited integration · 5=Single module clean API' },
];

export default function Gate1Form({ data, onChange }) {
  const set = (k, v) => onChange({ ...data, [k]: v });

  return (
    <div className="space-y-7">

      {/* Section 1 */}
      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 1 – Process Overview</h3>
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="text-xs text-slate-500 mb-1 block">Business Function</label>
            <input className="input-field" value={data.business_fn||''} onChange={e=>set('business_fn',e.target.value)} placeholder="e.g. Finance, Procurement, HR, Supply Chain" />
          </div>
          <div>
            <label className="text-xs text-slate-500 mb-1 block">Oracle Module</label>
            <input className="input-field" value={data.oracle_module||''} onChange={e=>set('oracle_module',e.target.value)} placeholder="e.g. ERP Cloud, HCM, SCM, EPM, CX" />
          </div>
          <div className="col-span-2">
            <label className="text-xs text-slate-500 mb-1 block">Current Process Description</label>
            <textarea rows={3} className="textarea-field" value={data.process_desc||''} onChange={e=>set('process_desc',e.target.value)} placeholder="Describe the current process step by step..." />
          </div>
          <div>
            <label className="text-xs text-slate-500 mb-1 block">Decision Intensity</label>
            <input className="input-field" value={data.decision_intensity||''} onChange={e=>set('decision_intensity',e.target.value)} placeholder="e.g. High – 200+ decisions per day requiring human judgment" />
          </div>
          <div>
            <label className="text-xs text-slate-500 mb-1 block">Exception Frequency</label>
            <input className="input-field" value={data.exception_freq||''} onChange={e=>set('exception_freq',e.target.value)} placeholder="e.g. Frequent – 15% of transactions require exception handling" />
          </div>
        </div>
      </div>

      {/* Section 2 */}
      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 2 – Pain Points Identified</h3>
        <div className="grid grid-cols-2 gap-3">
          {[
            ['manual_dependency','Manual decision dependency','e.g. 3 staff spend 20 hrs/week manually reviewing invoices'],
            ['sla_delays','SLA delays','e.g. Average 4-day delay causing vendor penalty of $30K/month'],
            ['revenue_leakage','Revenue leakage risk','e.g. Duplicate payments averaging $150K/year due to manual errors'],
            ['error_frequency','Error frequency','e.g. 8% error rate in PO matching causing rework'],
            ['scalability_limit','Scalability limitation','e.g. Cannot handle >500 transactions/day without adding headcount'],
          ].map(([k,label,ph])=>(
            <div key={k}>
              <label className="text-xs text-slate-500 mb-1 block">{label}</label>
              <input className="input-field" value={data[k]||''} onChange={e=>set(k,e.target.value)} placeholder={ph} />
            </div>
          ))}
        </div>
      </div>

      {/* Section 3 – Scorecard */}
      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 3 – AI Suitability Scorecard (1–5)</h3>
        <div className="space-y-4">
          {DIMS.map(dim => (
            <div key={dim.key} className="bg-slate-50 rounded-xl p-4">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-semibold text-slate-700">{dim.label}</span>
                <span className="text-2xl font-black text-indigo-600">{data[`${dim.key}_score`] || '—'}</span>
              </div>
              <div className="flex gap-2 mb-2">
                {[1,2,3,4,5].map(s=>(
                  <ScoreButton key={s} value={s} selected={data[`${dim.key}_score`]===s} onClick={v=>set(`${dim.key}_score`,v)} />
                ))}
              </div>
              <p className="text-xs text-slate-400 mb-2">{dim.guide}</p>
              <input className="input-field text-xs" value={data[`${dim.key}_remarks`]||''} onChange={e=>set(`${dim.key}_remarks`,e.target.value)} placeholder="Remarks / justification for this score..." />
            </div>
          ))}
        </div>
      </div>

      {/* Section 4 */}
      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 4 – Expected Business Impact</h3>
        <div className="grid grid-cols-2 gap-3">
          {[
            ['kpi_impacted','KPI Impacted','e.g. Invoice processing time, cost per invoice, error rate'],
            ['pct_improvement','Estimated % Improvement','e.g. 70% reduction in processing time'],
            ['effort_reduction','Estimated Effort Reduction','e.g. 60 hrs/month saved across finance team'],
            ['financial_impact','Estimated Financial Impact','e.g. $350,000/year in cost savings'],
          ].map(([k,label,ph])=>(
            <div key={k}>
              <label className="text-xs text-slate-500 mb-1 block">{label}</label>
              <input className="input-field" value={data[k]||''} onChange={e=>set(k,e.target.value)} placeholder={ph} />
            </div>
          ))}
        </div>
      </div>

    </div>
  );
}
