import json, re

def smart_extract_prompt(raw_text: str) -> str:
    return f"""You are an Oracle Agentic AI expert. A user has described their business use case in plain language below.

USER INPUT:
\"\"\"{raw_text}\"\"\"

Your job is to read this and extract structured information. 
Respond ONLY with a valid JSON object — no explanation, no markdown, no extra text.

{{
  "title": "short descriptive title for this AI use case (max 8 words)",
  "description": "1-2 sentence summary of the use case",
  "business_fn": "the business function (e.g. Finance, HR, Supply Chain, Procurement, Sales)",
  "oracle_module": "the most relevant Oracle module (e.g. ERP Cloud, HCM, SCM, CX, EPM)"
}}"""


def gate1_auto_prompt(raw_text: str, title: str, business_fn: str, oracle_module: str) -> str:
    return f"""You are an Oracle Agentic AI expert filling a Gate 1 Opportunity Qualification form.

The user described their use case as:
\"\"\"{raw_text}\"\"\"

Use case title: {title}
Business function: {business_fn}
Oracle module: {oracle_module}

Generate realistic, specific Gate 1 form data based on the user's description.
Respond ONLY with a valid JSON object — no markdown, no explanation.

{{
  "business_fn": "{business_fn}",
  "oracle_module": "{oracle_module}",
  "process_desc": "2-3 sentence description of the current manual process based on user input",
  "decision_intensity": "High",
  "exception_freq": "Frequent",
  "manual_dependency": "specific description of manual work mentioned",
  "sla_delays": "specific SLA or timing issues mentioned",
  "revenue_leakage": "financial risk or cost mentioned",
  "error_frequency": "error rate or quality issues mentioned",
  "scalability_limit": "volume or growth constraint mentioned",
  "business_impact_score": 4,
  "business_impact_remarks": "specific remark tied to user input",
  "process_friction_score": 4,
  "process_friction_remarks": "specific remark tied to user input",
  "data_readiness_score": 3,
  "data_readiness_remarks": "specific remark tied to user input",
  "governance_feasibility_score": 4,
  "governance_feasibility_remarks": "specific remark tied to user input",
  "implementation_complexity_score": 3,
  "implementation_complexity_remarks": "specific remark tied to user input",
  "kpi_impacted": "primary KPI based on user description",
  "pct_improvement": "realistic % improvement",
  "effort_reduction": "realistic effort reduction in hrs/month",
  "financial_impact": "realistic financial impact per year"
}}

All scores must be integers 1-5. Be specific to what the user described, not generic."""


def gate2_auto_prompt(raw_text: str, title: str, business_fn: str, oracle_module: str) -> str:
    return f"""Oracle Agentic AI architect. User use case: \"\"\"{raw_text}\"\"\"
Title: {title}, Function: {business_fn}, Module: {oracle_module}

Generate Gate 2 Architecture Blueprint. Respond ONLY with JSON, no markdown.
{{
  "oracle_module": "{oracle_module}",
  "integration_method": "REST API",
  "data_sources": "list relevant Oracle data objects for this use case",
  "processing_mode": "Real-time",
  "agent_type": "Conditional",
  "llm_layer": "Llama 3.2 via Ollama (local, free)",
  "rule_engine": "Custom business rule engine with Oracle policy integration",
  "memory_type": "In-session",
  "external_systems": "list external systems relevant to this use case",
  "policy_engine": "Oracle Policy Automation (OPA)",
  "human_loop_points": "specific human approval triggers for this use case",
  "escalation_trigger": "Confidence below 80% or transaction exceeds defined threshold",
  "logging_mechanism": "Oracle Audit Vault + custom log table in ERP",
  "data_classification": "Confidential",
  "masking_required": "Partial",
  "access_roles": "relevant roles for this use case",
  "hosting_model": "On-premise",
  "architecture_notes": "detailed architecture description specific to this use case"
}}"""


def gate3_auto_prompt(raw_text: str, title: str, business_fn: str, oracle_module: str) -> str:
    return f"""Oracle AI governance expert. User use case: \"\"\"{raw_text}\"\"\"
Title: {title}, Function: {business_fn}, Module: {oracle_module}

Generate Gate 3 Safety & Governance. Respond ONLY with JSON, no markdown.
{{
  "governance_level": "level2",
  "max_transaction_value": "realistic transaction limit for this use case",
  "confidence_threshold": "85%",
  "restricted_actions": "list what AI must never do for this use case",
  "mandatory_approval": "list scenarios requiring human approval",
  "compliance_risks": "list relevant compliance requirements (SOX, GDPR, etc.)",
  "data_exposure_risks": "specific data risks for this use case",
  "override_mechanism": "Manager override portal in Oracle workflow",
  "rollback_process": "specific rollback steps for this use case",
  "log_retention": "7 years",
  "monitoring_freq": "Daily",
  "exception_reporting": "Email alerts + Oracle dashboard notifications",
  "governance_owner": "relevant governance role for this function"
}}"""


def gate4_auto_prompt(raw_text: str, title: str, business_fn: str, oracle_module: str) -> str:
    return f"""Oracle AI decision logic expert. User use case: \"\"\"{raw_text}\"\"\"
Title: {title}, Function: {business_fn}, Module: {oracle_module}

Generate Gate 4 Intelligence Design. Respond ONLY with JSON, no markdown.
{{
  "oracle_objects": "list relevant Oracle business objects for this use case",
  "workflow_states": "describe the state machine relevant to this use case",
  "pricing_logic": "pricing or valuation rules relevant to this use case",
  "exception_types": "list specific exception types for this use case",
  "deterministic_rules": "list 3-5 specific business rules as bullet points",
  "ai_reasoning": "describe what the AI reasons about probabilistically",
  "hybrid_model": "Yes – Rules + AI together",
  "feedback_method": "User correction feedback captured in Oracle workflow",
  "correction_loop": "Weekly supervisor review of AI decisions",
  "improvement_cycle": "Monthly",
  "performance_kpis": "list specific KPIs for this use case",
  "edge_cases": "list specific edge cases for this use case",
  "ambiguity_strategy": "Escalate to human reviewer with context summary",
  "escalation_triggers": "specific escalation triggers for this use case"
}}"""


def gate5_auto_prompt(raw_text: str, title: str, business_fn: str, oracle_module: str) -> str:
    return f"""Oracle AI testing expert. User use case: \"\"\"{raw_text}\"\"\"
Title: {title}, Function: {business_fn}, Module: {oracle_module}

Generate Gate 5 Simulation & Testing plan. Respond ONLY with JSON, no markdown.
{{
  "total_scenarios": 75,
  "normal_coverage": "45 standard transaction scenarios",
  "exception_coverage": "20 exception and edge case scenarios",
  "high_risk_coverage": "10 high-value and compliance scenarios",
  "decision_accuracy_target": "95%",
  "decision_accuracy_achieved": "93.4%",
  "false_positive_rate_target": "< 3%",
  "false_positive_rate_achieved": "2.1%",
  "processing_time_target": "< 2 seconds",
  "processing_time_achieved": "1.3 seconds",
  "human_override_rate_target": "< 10%",
  "human_override_rate_achieved": "7.8%",
  "prompt_injection_tested": "yes",
  "policy_breach_tested": "yes",
  "data_integrity_validated": "yes",
  "performance_validated": "yes",
  "stress_test_notes": "specific test findings relevant to this use case",
  "go_live_status": "pilot",
  "approval_authority": "relevant approver for this function"
}}"""


def gate6_auto_prompt(raw_text: str, title: str, business_fn: str, oracle_module: str) -> str:
    return f"""Oracle AI operations expert. User use case: \"\"\"{raw_text}\"\"\"
Title: {title}, Function: {business_fn}, Module: {oracle_module}

Generate Gate 6 Continuous Optimization initial plan. Respond ONLY with JSON, no markdown.
{{
  "action_accuracy": "Target: 95% | Baseline to be set after go-live",
  "false_positive": "Target: < 3% | Monitoring starts at go-live",
  "override_frequency": "Target: < 10 per week | Tracking enabled",
  "roi_achieved": "Target ROI based on projected savings from this use case",
  "adoption_rate": "Target: 90% of relevant users within 3 months",
  "sla_adherence": "Target: 99.5% uptime",
  "policy_updates": "Initial policy baseline established at go-live",
  "prompt_tuning": "Initial prompts validated in Gate 5 testing",
  "model_updates": "Llama 3.2 baseline — quarterly review for upgrades",
  "issues_detected": "No issues yet — monitoring dashboard active",
  "corrective_actions": "Escalation workflow configured and tested",
  "planned_improvements": "specific Q1 improvements for this use case",
  "next_review_date": "2025-10-01",
  "agent_health": "🟢 Healthy – meeting all targets",
  "reviewed_by": "AI Governance Lead"
}}"""


ALL_GATE_PROMPTS = {
    1: gate1_auto_prompt,
    2: gate2_auto_prompt,
    3: gate3_auto_prompt,
    4: gate4_auto_prompt,
    5: gate5_auto_prompt,
    6: gate6_auto_prompt,
}
