export default function Gate4Form({ data, onChange }) {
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

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 1 – Business Context Mapping</h3>
        <div className="grid grid-cols-2 gap-3">
          {field('oracle_objects','Oracle Business Objects Used','e.g. AP_INVOICES_ALL, AP_INVOICE_LINES_ALL, PO_HEADERS_ALL, AP_SUPPLIERS, IBY_EXT_BANK_ACCOUNTS')}
          {field('workflow_states','Oracle Workflow States Interpreted','e.g. NEVER VALIDATED → VALIDATED → APPROVED → PAID → CANCELLED (Oracle AP Invoice lifecycle)')}
          {field('pricing_logic','Embedded Pricing & Calculation Logic','e.g. Oracle Price Lists, contract pricing rules, early payment discount calculation (2/10 net 30)','2',true)}
          {field('exception_types','Exception Types Recognized','e.g. Duplicate invoice (same vendor+amount+date), PO mismatch >5%, missing GSTIN, blocked supplier hold','2',true)}
        </div>
      </div>

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 2 – Decision Logic Structure</h3>
        <div className="space-y-3">
          <div>
            <label className="text-xs text-slate-500 mb-1 block">Deterministic Rules (always enforced, no AI judgment)</label>
            <textarea rows={4} className="textarea-field" value={data.deterministic_rules||''} onChange={e=>set('deterministic_rules',e.target.value)}
              placeholder="Rule 1: IF invoice amount > SOA threshold THEN escalate to Finance Manager via Oracle AME&#10;Rule 2: IF supplier.hold_flag = 'Y' in Oracle THEN auto-reject and notify procurement&#10;Rule 3: IF duplicate_check returns match THEN flag and suspend for review&#10;Rule 4: IF 3-way match variance > 5% THEN route to PO owner for approval" />
          </div>
          <div>
            <label className="text-xs text-slate-500 mb-1 block">AI Reasoning Component (probabilistic, context-aware)</label>
            <textarea rows={4} className="textarea-field" value={data.ai_reasoning||''} onChange={e=>set('ai_reasoning',e.target.value)}
              placeholder="1. Anomaly detection: identify unusual invoice patterns vs. vendor historical data in Oracle ERP&#10;2. Risk scoring: calculate payment risk based on vendor payment history, dispute frequency&#10;3. Fraud detection: cross-reference invoice metadata with Oracle supplier master for inconsistencies&#10;4. Priority classification: determine urgency based on payment terms, discount windows, SLA rules" />
          </div>
          <div>
            <label className="text-xs text-slate-500 mb-1 block">Hybrid Decision Model</label>
            <input className="input-field" value={data.hybrid_model||''} onChange={e=>set('hybrid_model',e.target.value)}
              placeholder="e.g. Yes – Deterministic Oracle business rules run first (hard gates), then AI probabilistic scoring for risk assessment" />
          </div>
        </div>
      </div>

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 3 – Learning & Feedback</h3>
        <div className="grid grid-cols-2 gap-3">
          {field('feedback_method','Feedback Capture Method','e.g. Oracle Fusion approval decisions logged → weekly OTBI report → retraining dataset')}
          {field('correction_loop','Human Correction Loop','e.g. Finance reviewer flags wrong AI decisions in Oracle → logged in custom correction table → monthly model update')}
          {field('improvement_cycle','Improvement Cycle Frequency','e.g. Monthly prompt tuning + Quarterly model evaluation via Oracle Analytics KPI dashboard')}
          {field('performance_kpis','Performance KPIs Tracked','e.g. Decision accuracy %, false positive rate, avg processing time (Oracle OTBI), override frequency, $ value auto-approved')}
        </div>
      </div>

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 4 – Edge Case Handling</h3>
        <div className="grid grid-cols-2 gap-3">
          {field('edge_cases','Known Edge Cases','e.g. New vendor not in Oracle supplier master, multi-currency invoices, retroactive PO amendments, credit memos','2',true)}
          {field('ambiguity_strategy','Ambiguity Resolution Strategy','e.g. Route to Oracle AME with full context package: invoice image, vendor history, PO details, AI confidence score')}
          {field('escalation_triggers','Escalation Triggers','e.g. Confidence <75%, new vendor, amount >SOA limit, currency mismatch, supplier on watchlist')}
        </div>
      </div>

    </div>
  );
}
