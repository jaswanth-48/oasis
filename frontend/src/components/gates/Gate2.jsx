export default function Gate2Form({ data, onChange }) {
  const set = (k, v) => onChange({ ...data, [k]: v });
  const field = (k, label, ph, rows) => (
    <div key={k} className={rows ? 'col-span-2' : ''}>
      <label className="text-xs text-slate-500 mb-1 block">{label}</label>
      {rows
        ? <textarea rows={rows} className="textarea-field" value={data[k]||''} onChange={e=>set(k,e.target.value)} placeholder={ph} />
        : <input className="input-field" value={data[k]||''} onChange={e=>set(k,e.target.value)} placeholder={ph} />
      }
    </div>
  );

  return (
    <div className="space-y-7">

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 1 – System Integration</h3>
        <div className="grid grid-cols-2 gap-3">
          {field('oracle_module','Oracle Module','e.g. Oracle ERP Cloud – Accounts Payable module')}
          {field('integration_method','Integration Method','e.g. Oracle Integration Cloud (OIC) REST APIs with ORDS endpoints')}
          {field('data_sources','Data Sources Accessed','e.g. AP_INVOICES_ALL, PO_HEADERS_ALL, AP_SUPPLIERS, GL_CODE_COMBINATIONS')}
          {field('processing_mode','Processing Mode','e.g. Real-time event-driven processing via Oracle Event Hub')}
        </div>
      </div>

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 2 – Agent Design</h3>
        <div className="grid grid-cols-2 gap-3">
          {field('agent_type','Agent Type','e.g. Conditional – AI acts within defined Oracle business rules, escalates exceptions')}
          {field('llm_layer','LLM Layer','e.g. Llama3.2 via Ollama (local), Oracle AI Services for document understanding')}
          {field('rule_engine','Business Rule Engine','e.g. Oracle Business Rules (OBR) integrated with ERP approval workflows')}
          {field('memory_type','Context Memory Type','e.g. In-session memory storing invoice context, vendor history from Oracle')}
          {field('external_systems','External Systems Connected','e.g. Oracle ERP, Oracle Analytics Cloud, Email (SMTP), Oracle Digital Assistant','2')}
        </div>
      </div>

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 3 – Control Layer</h3>
        <div className="grid grid-cols-2 gap-3">
          {field('policy_engine','Policy Engine','e.g. Oracle Fusion Approval Management Engine (AME) with custom rule sets')}
          {field('human_loop_points','Human-in-Loop Points','e.g. All invoices >$25K, new vendors, 3-way match failures, duplicate flags')}
          {field('escalation_trigger','Escalation Trigger','e.g. AI confidence <80%, invoice amount exceeds SOA threshold, restricted vendor')}
          {field('logging_mechanism','Logging & Audit Mechanism','e.g. Oracle Fusion Audit Trail, OIC activity log, custom audit table in ERP schema')}
        </div>
      </div>

      <div>
        <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Section 4 – Security & Hosting</h3>
        <div className="grid grid-cols-2 gap-3">
          {field('data_classification','Data Classification','e.g. Confidential – contains financial PII, vendor banking details')}
          {field('masking_required','Masking Required','e.g. Yes – bank account numbers, vendor TIN masked in non-prod environments')}
          {field('access_roles','Access Role Restrictions','e.g. AP Manager, Finance Controller – via Oracle RBAC and Data Security Policies')}
          {field('hosting_model','Hosting Model','e.g. Oracle Cloud Infrastructure (OCI) – same tenancy as Oracle ERP for data residency')}
          {field('architecture_notes','Architecture Diagram Notes','Describe data flow: Oracle ERP → OIC middleware → AI Agent → Decision Engine → ERP writeback → Audit Log','3')}
        </div>
      </div>

    </div>
  );
}
