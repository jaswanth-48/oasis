export default function Gate6Form({ data, onChange }) {
  const set = (k, v) => onChange({ ...data, [k]: v });
  const field = (k, label, ph, rows, span2) => (
    <div key={k} className={span2 ? 'col-span-2' : ''}>
      <label className="text-xs text-slate-500 mb-1 block">{label}</label>
      {rows
        ? <textarea rows={rows} className="textarea-field" value={data[k]||''} onChange={e=>set(k,e.target.value)} placeholder={ph}/>
        : <input className="input-field" value={data[k]||''} onChange={e=>set(k,e.target.value)} placeholder={ph}/>
      }
    </div>
  );

  return (
    <div className="space-y-7">

      <div className="bg-amber-50 border border-amber-200 rounded-xl p-4">
        <p className="text-sm font-semibold text-amber-800">🔄 Agents must evolve, not stagnate.</p>
        <p className="text-xs text-amber-700 mt-1">Review this gate every quarter. Update KPIs, tune prompts, and track Oracle process improvements.</p>
      </div>

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Operational KPIs (Oracle Analytics Tracked)</h3>
        <div className="grid grid-cols-2 gap-3">
          {field('action_accuracy','Action Accuracy Rate','e.g. 94.2% — measured via Oracle OTBI report OAS_AI_ACCURACY_RPT')}
          {field('false_positive','False Positive Rate','e.g. 2.8% — invoices incorrectly auto-approved, tracked in custom Oracle table')}
          {field('override_frequency','Human Override Frequency','e.g. 9 overrides/week — Finance Manager corrections logged in Oracle AME audit')}
          {field('roi_achieved','ROI Achieved vs Projected','e.g. $310K saved vs $350K projected — Oracle Payables cost report')}
          {field('adoption_rate','User Adoption Rate','e.g. 88% of AP team using AI-assisted workflow — Oracle HCM training completion tracked')}
          {field('sla_adherence','SLA Adherence','e.g. 99.3% uptime — Oracle Cloud Infrastructure SLA dashboard')}
        </div>
      </div>

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Quarterly Review Actions</h3>
        <div className="space-y-3">
          {field('policy_updates','Policy Updates This Quarter','e.g. Updated SOA thresholds in Oracle AME from $25K to $30K. Added 3 new supplier categories to auto-approve rules.',3,false)}
          {field('prompt_tuning','Prompt Tuning Changes','e.g. Refined invoice classification prompt — reduced false positives by 1.2%. Added Oracle GL account code context to improve coding accuracy.',3,false)}
          {field('model_updates','Model Updates / Retraining','e.g. Upgraded from Llama3.2 to Llama3.2:3B. Incorporated Q3 correction data (147 human overrides) into fine-tune dataset.',3,false)}
        </div>
      </div>

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Issues & Corrective Actions</h3>
        <div className="grid grid-cols-2 gap-3">
          {field('issues_detected','Issues Detected This Quarter','e.g. AI misclassified 12 credit memos as invoices. 3 cases of wrong GL coding for cross-border transactions.','3',false)}
          {field('corrective_actions','Corrective Actions Taken','e.g. Added credit memo detection rule in Oracle AME. Updated GL coding logic with entity-specific chart of accounts context.','3',false)}
        </div>
      </div>

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Next Cycle Planning</h3>
        <div className="grid grid-cols-2 gap-3">
          {field('planned_improvements','Planned Improvements','e.g. Q2: Extend to Oracle SCM invoice matching. Q3: Add multilingual support for APAC. Q4: Oracle OCI GPU upgrade for faster inference.','2',true)}
          {field('next_review_date','Next Review Date','e.g. 2025-09-15 — Quarterly Oracle AI Governance Review')}
          {field('improvement_cycle','Review Cycle Frequency','e.g. Monthly KPI review + Quarterly full governance audit with Oracle CoE')}
          {field('agent_health','Overall Agent Health Assessment','e.g. Healthy — all KPIs within target range. Minor issue with credit memo detection being resolved.')}
          {field('reviewed_by','Reviewed By','e.g. AI Governance Lead, Oracle CoE Director, VP Finance, IT Risk Manager','',false)}
        </div>
      </div>

    </div>
  );
}
