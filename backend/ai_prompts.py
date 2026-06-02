"""
ai_prompts.py — OASIS v11 (compact, few-shot)
"""

ORACLE_CORE = "You are a senior Oracle Cloud ERP consultant and AI governance expert."

def inject_org_context(org_summary: str) -> str:
    if not org_summary:
        return ""
    return f"\nReal org data: {org_summary}\n"

def gate1_prompt(title, description, business_fn, oracle_module, org_summary="", **kwargs):
    org = inject_org_context(org_summary)
    return f"""{ORACLE_CORE}{org}
Use case: {title} - {description}
Module: {oracle_module}, Function: {business_fn}

Generate Gate 1 JSON with these fields (scores 1-5, all others strings):
business_fn, oracle_module, process_desc, decision_intensity, exception_freq,
manual_dependency, sla_delays, revenue_leakage, error_frequency, scalability_limit,
business_impact_score, business_impact_remarks,
process_friction_score, process_friction_remarks,
data_readiness_score, data_readiness_remarks,
governance_feasibility_score, governance_feasibility_remarks,
implementation_complexity_score, implementation_complexity_remarks,
kpi_impacted, pct_improvement, effort_reduction, financial_impact.

Example for invoice processing:
{{"business_fn":"Finance","oracle_module":"Accounts Payable","process_desc":"Manual matching of 500 invoices/week in Oracle AP","decision_intensity":"200/day","business_impact_score":4,...}}

Return ONLY valid JSON. No markdown. No explanation.
"""

def gate2_prompt(title, description, business_fn, oracle_module, org_summary="", **kwargs):
    org = inject_org_context(org_summary)
    return f"""{ORACLE_CORE}{org}
Use case: {title} - {description}
Module: {oracle_module}

Generate Gate 2 JSON: oracle_module, integration_method, data_sources, processing_mode,
agent_type, llm_layer, rule_engine, memory_type, external_systems, policy_engine,
human_loop_points, escalation_trigger, logging_mechanism, data_classification,
masking_required, access_roles, hosting_model, architecture_notes.

Example for AP automation:
{{"oracle_module":"Accounts Payable","integration_method":"OIC REST API","processing_mode":"hybrid","agent_type":"Conditional",...}}

Return ONLY JSON.
"""

def gate3_prompt(title, description, business_fn, oracle_module, org_summary="", **kwargs):
    org = inject_org_context(org_summary)
    return f"""{ORACLE_CORE}{org}
Use case: {title} - {description}
Module: {oracle_module}, Function: {business_fn}

Generate Gate 3 JSON: governance_level (level1/2/3), max_transaction_value,
confidence_threshold, restricted_actions, mandatory_approval, compliance_risks,
data_exposure_risks, override_mechanism, rollback_process, log_retention,
monitoring_freq, exception_reporting, governance_owner.

Example for high‑risk finance:
{{"governance_level":"level2","max_transaction_value":"$100,000","confidence_threshold":"85%",...}}

Return ONLY JSON.
"""

def gate4_prompt(title, description, business_fn, oracle_module, org_summary="", **kwargs):
    org = inject_org_context(org_summary)
    return f"""{ORACLE_CORE}{org}
Use case: {title} - {description}
Module: {oracle_module}

Generate Gate 4 JSON: oracle_objects, workflow_states, pricing_logic, exception_types,
deterministic_rules, ai_reasoning, hybrid_model, feedback_method, correction_loop,
improvement_cycle, performance_kpis, edge_cases, ambiguity_strategy, escalation_triggers.

Example for invoice matching:
{{"oracle_objects":"AP_INVOICES,PO_HEADERS","deterministic_rules":"1. PO match required","ai_reasoning":"Anomaly detection",...}}

Return ONLY JSON.
"""

def gate5_prompt(title, description, business_fn, oracle_module, org_summary="", **kwargs):
    org = inject_org_context(org_summary)
    return f"""{ORACLE_CORE}{org}
Use case: {title} - {description}
Module: {oracle_module}

Generate Gate 5 JSON: total_scenarios (int), normal_coverage, exception_coverage,
high_risk_coverage, decision_accuracy_target, decision_accuracy_achieved,
false_positive_rate_target, false_positive_rate_achieved, processing_time_target,
processing_time_achieved, human_override_rate_target, human_override_rate_achieved,
prompt_injection_tested, policy_breach_tested, data_integrity_validated,
performance_validated, stress_test_notes, go_live_status, approval_authority.

Example:
{{"total_scenarios":75,"normal_coverage":"45 standard transactions","go_live_status":"pilot",...}}

Return ONLY JSON.
"""

def gate6_prompt(title, description, business_fn, oracle_module, org_summary="", **kwargs):
    org = inject_org_context(org_summary)
    return f"""{ORACLE_CORE}{org}
Use case: {title} - {description}
Module: {oracle_module}

Generate Gate 6 JSON: action_accuracy, false_positive, override_frequency, roi_achieved,
adoption_rate, sla_adherence, policy_updates, prompt_tuning, model_updates,
issues_detected, corrective_actions, planned_improvements, next_review_date,
improvement_cycle, agent_health, reviewed_by.

Example for AP agent:
{{"action_accuracy":"94%","false_positive":"2.8%","next_review_date":"2025-09-15",...}}

Return ONLY JSON.
"""

GATE_REQUIRED_FIELDS = {
    1: ["business_fn","oracle_module","process_desc","decision_intensity","exception_freq",
        "manual_dependency","sla_delays","revenue_leakage","error_frequency","scalability_limit",
        "business_impact_score","business_impact_remarks","process_friction_score",
        "process_friction_remarks","data_readiness_score","data_readiness_remarks",
        "governance_feasibility_score","governance_feasibility_remarks",
        "implementation_complexity_score","implementation_complexity_remarks",
        "kpi_impacted","pct_improvement","effort_reduction","financial_impact"],
    2: ["oracle_module","integration_method","data_sources","processing_mode","agent_type",
        "llm_layer","rule_engine","memory_type","external_systems","policy_engine",
        "human_loop_points","escalation_trigger","logging_mechanism","data_classification",
        "masking_required","access_roles","hosting_model","architecture_notes"],
    3: ["governance_level","max_transaction_value","confidence_threshold","restricted_actions",
        "mandatory_approval","compliance_risks","data_exposure_risks","override_mechanism",
        "rollback_process","log_retention","monitoring_freq","exception_reporting","governance_owner"],
    4: ["oracle_objects","workflow_states","pricing_logic","exception_types","deterministic_rules",
        "ai_reasoning","hybrid_model","feedback_method","correction_loop","improvement_cycle",
        "performance_kpis","edge_cases","ambiguity_strategy","escalation_triggers"],
    5: ["total_scenarios","normal_coverage","exception_coverage","high_risk_coverage",
        "decision_accuracy_target","decision_accuracy_achieved","false_positive_rate_target",
        "false_positive_rate_achieved","processing_time_target","processing_time_achieved",
        "human_override_rate_target","human_override_rate_achieved","prompt_injection_tested",
        "policy_breach_tested","data_integrity_validated","performance_validated",
        "stress_test_notes","go_live_status","approval_authority"],
    6: ["action_accuracy","false_positive","override_frequency","roi_achieved","adoption_rate",
        "sla_adherence","policy_updates","prompt_tuning","model_updates","issues_detected",
        "corrective_actions","planned_improvements","next_review_date","improvement_cycle",
        "agent_health","reviewed_by"],
}

GATE_DEFAULTS = {
    gate: {k: 0 if k in {"business_impact_score","process_friction_score","data_readiness_score",
                          "governance_feasibility_score","implementation_complexity_score","total_scenarios"}
           else "" for k in keys}
    for gate, keys in GATE_REQUIRED_FIELDS.items()
}

GATE_PROMPTS = {
    1: gate1_prompt,
    2: gate2_prompt,
    3: gate3_prompt,
    4: gate4_prompt,
    5: gate5_prompt,
    6: gate6_prompt,
}