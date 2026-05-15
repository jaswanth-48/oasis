const GovOption = ({ val, label, desc, selected, onSelect }) => (
  <label className={`flex items-start gap-3 p-4 rounded-xl border-2 cursor-pointer transition-all
    ${selected ? 'border-indigo-500 bg-indigo-50' : 'border-slate-200 bg-white hover:border-indigo-300'}`}>
    <input type="radio" name="gov_level" value={val} checked={selected} onChange={()=>onSelect(val)} className="mt-0.5 accent-indigo-600" />
    <div>
      <div className="font-semibold text-sm text-slate-800">{label}</div>
      <div className="text-xs text-slate-500 mt-0.5">{desc}</div>
    </div>
  </label>
);

export default function Gate3Form({ data, onChange }) {
  const set = (k, v) => onChange({ ...data, [k]: v });
  const field = (k, label, ph, rows) => (
    <div key={k} className={rows ? 'col-span-2' : ''}>
      <label className="text-xs text-slate-500 mb-1 block">{label}</label>
      {rows
        ? <textarea rows={rows} className="textarea-field" value={data[k]||''} onChange={e=>set(k,e.target.value)} placeholder={ph}/>
        : <input className="input-field" value={data[k]||''} onChange={e=>set(k,e.target.value)} placeholder={ph}/>
      }
    </div>
  );

  return (
    <div className="space-y-7">

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 1 – Governance Level</h3>
        <div className="grid grid-cols-1 gap-3">
          <GovOption val="level1" label="Level 1 – Assistive" desc="AI recommends only. Human always makes the final decision. Zero autonomous action." selected={data.governance_level==='level1'} onSelect={v=>set('governance_level',v)} />
          <GovOption val="level2" label="Level 2 – Conditional Execution" desc="AI acts autonomously within pre-defined Oracle business rules. Escalates all exceptions to human." selected={data.governance_level==='level2'} onSelect={v=>set('governance_level',v)} />
          <GovOption val="level3" label="Level 3 – Autonomous within Guardrails" desc="AI operates fully within established Oracle policy boundaries with continuous monitoring." selected={data.governance_level==='level3'} onSelect={v=>set('governance_level',v)} />
        </div>
      </div>

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 2 – Decision Boundaries</h3>
        <div className="grid grid-cols-2 gap-3">
          {field('max_transaction_value','Maximum Transaction Value AI Can Process','e.g. $25,000 – aligned with Oracle SOA (Schedule of Authority)')}
          {field('confidence_threshold','Confidence Threshold for Execution','e.g. 87% – below this triggers Oracle AME approval workflow')}
          {field('restricted_actions','Restricted Actions (AI Cannot Do These)','e.g. Cannot modify vendor master data, cannot post to GL without approval, cannot override SOA limits','2')}
          {field('mandatory_approval','Mandatory Approval Scenarios','e.g. New vendor onboarding, invoices >$25K, cross-currency transactions, budget overrides','2')}
        </div>
      </div>

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 3 – Risk Controls</h3>
        <div className="grid grid-cols-2 gap-3">
          {field('compliance_risks','Compliance Risks Identified','e.g. SOX Section 302/404 – financial reporting integrity, GDPR – vendor PII, Oracle Data Privacy controls')}
          {field('data_exposure_risks','Data Exposure Risks','e.g. Vendor bank details, invoice amounts, PO confidential pricing exposed in AI context window')}
          {field('override_mechanism','Override Mechanism','e.g. Finance Manager override via Oracle Fusion self-service portal with mandatory reason code and dual approval')}
          {field('rollback_process','Rollback Process','e.g. Oracle ERP reverse journal entry, automated alert to CFO, 48-hour correction window with full audit trail')}
        </div>
      </div>

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 4 – Audit & Monitoring</h3>
        <div className="grid grid-cols-2 gap-3">
          {field('log_retention','Log Retention Period','e.g. 7 years – aligned with SOX requirements and Oracle Fusion audit policy')}
          {field('monitoring_freq','Monitoring Frequency','e.g. Real-time dashboards in Oracle Analytics Cloud + daily exception report to Finance Controller')}
          {field('exception_reporting','Exception Reporting Mechanism','e.g. Oracle BI Publisher report + automated email to governance team + ODA chatbot alerts')}
          {field('governance_owner','Governance Owner','e.g. Chief Financial Officer + IT Risk & Compliance Manager + Oracle CoE Lead')}
        </div>
      </div>

    </div>
  );
}
