const CheckItem = ({ label, checked, onChange }) => (
  <label className={`flex items-center gap-3 p-3 rounded-xl border-2 cursor-pointer transition-all
    ${checked ? 'border-green-400 bg-green-50' : 'border-slate-200 bg-white hover:border-slate-300'}`}>
    <input type="checkbox" checked={checked} onChange={e=>onChange(e.target.checked)} className="accent-green-600 w-4 h-4"/>
    <span className="text-sm font-medium text-slate-700">{label}</span>
  </label>
);

const GoLive = ({ val, label, desc, selected, onSelect }) => (
  <label className={`flex items-start gap-3 p-4 rounded-xl border-2 cursor-pointer transition-all
    ${selected ? 'border-indigo-500 bg-indigo-50' : 'border-slate-200 bg-white hover:border-indigo-300'}`}>
    <input type="radio" name="golive" value={val} checked={selected} onChange={()=>onSelect(val)} className="mt-0.5 accent-indigo-600"/>
    <div><div className="font-semibold text-sm text-slate-800">{label}</div><div className="text-xs text-slate-500 mt-0.5">{desc}</div></div>
  </label>
);

export default function Gate5Form({ data, onChange }) {
  const set = (k, v) => onChange({ ...data, [k]: v });
  const field = (k, label, ph) => (
    <div key={k}>
      <label className="text-xs text-slate-500 mb-1 block">{label}</label>
      <input className="input-field" value={data[k]||''} onChange={e=>set(k,e.target.value)} placeholder={ph}/>
    </div>
  );

  const metrics = [
    {key:'decision_accuracy', label:'Decision Accuracy'},
    {key:'false_positive_rate', label:'False Positive Rate'},
    {key:'processing_time', label:'Processing Time'},
    {key:'human_override_rate', label:'Human Override Rate'},
  ];

  return (
    <div className="space-y-7">

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 1 – Test Coverage</h3>
        <div className="grid grid-cols-2 gap-3">
          {field('total_scenarios','Total Test Scenarios Executed','e.g. 80 scenarios across 3 Oracle AP transaction categories')}
          {field('normal_coverage','Normal Case Coverage','e.g. 48 standard Oracle AP invoice scenarios – straight-through processing')}
          {field('exception_coverage','Exception Case Coverage','e.g. 22 exception scenarios – duplicate, PO mismatch, blocked supplier, missing tax')}
          {field('high_risk_coverage','High-Risk Scenario Coverage','e.g. 10 high-value scenarios – invoices >$100K, foreign currency, new vendors')}
        </div>
      </div>

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 2 – Performance Results</h3>
        <div className="space-y-2">
          <div className="grid grid-cols-3 gap-2">
            <span className="text-xs font-bold text-slate-500">Metric</span>
            <span className="text-xs font-bold text-slate-500">Target</span>
            <span className="text-xs font-bold text-slate-500">Achieved</span>
          </div>
          {metrics.map(m=>(
            <div key={m.key} className="grid grid-cols-3 gap-2 items-center">
              <span className="text-xs text-slate-600 font-medium">{m.label}</span>
              <input className="input-field text-xs" value={data[`${m.key}_target`]||''} onChange={e=>set(`${m.key}_target`,e.target.value)} placeholder="Target" />
              <input className="input-field text-xs" value={data[`${m.key}_achieved`]||''} onChange={e=>set(`${m.key}_achieved`,e.target.value)} placeholder="Achieved" />
            </div>
          ))}
        </div>
      </div>

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 3 – Stress & Risk Testing</h3>
        <div className="grid grid-cols-2 gap-3 mb-3">
          {[
            ['prompt_injection_tested','Prompt Injection Tested'],
            ['policy_breach_tested','Oracle Policy Breach Tested'],
            ['data_integrity_validated','Oracle Data Integrity Validated'],
            ['performance_validated','System Performance Validated'],
          ].map(([k,label])=>(
            <CheckItem key={k} label={label} checked={data[k]==='yes'} onChange={v=>set(k,v?'yes':'no')} />
          ))}
        </div>
        <div>
          <label className="text-xs text-slate-500 mb-1 block">Stress Test Notes & Findings</label>
          <textarea rows={3} className="textarea-field" value={data.stress_test_notes||''} onChange={e=>set('stress_test_notes',e.target.value)}
            placeholder="e.g. Tested 500 concurrent Oracle AP transactions — system maintained <2s response. Prompt injection attempts blocked by Oracle AME guardrails. 3 edge cases found and resolved..." />
        </div>
      </div>

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 4 – Go-Live Readiness</h3>
        <div className="grid grid-cols-1 gap-3 mb-3">
          <GoLive val="pilot" label="✅ Approved for Pilot" desc="Ready for controlled production test with limited Oracle transaction volume" selected={data.go_live_status==='pilot'} onSelect={v=>set('go_live_status',v)} />
          <GoLive val="production" label="✅ Approved for Full Production" desc="Ready for full Oracle production deployment across all transactions" selected={data.go_live_status==='production'} onSelect={v=>set('go_live_status',v)} />
          <GoLive val="refinement" label="⚠️ Requires Refinement" desc="Issues found — needs further testing before Oracle production go-live" selected={data.go_live_status==='refinement'} onSelect={v=>set('go_live_status',v)} />
        </div>
        <div>
          <label className="text-xs text-slate-500 mb-1 block">Approval Authority</label>
          <input className="input-field" value={data.approval_authority||''} onChange={e=>set('approval_authority',e.target.value)} placeholder="e.g. VP Finance, IT Director, Oracle CoE Lead, Risk & Compliance Officer" />
        </div>
      </div>

    </div>
  );
}
