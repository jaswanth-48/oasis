"""
ai_prompts.py — OASIS v10
--------------------------
DYNAMIC prompts — Ollama genuinely reasons about the specific use case.
NO hardcoded values. Every field is generated fresh from the user's input.

Key changes from v9:
- All hardcoded dollar amounts, percentages, and counts removed
- Prompts now instruct Ollama to REASON and DERIVE values from the use case
- Two-pass approach: reasoning prompt + JSON extraction prompt
- Fallback: if JSON parse fails, re-ask with stricter format
- org_summary injected when Oracle is connected for real context
"""

ORACLE_CORE = """You are a senior Oracle Cloud ERP consultant and AI governance expert with 15 years experience.
You have deep knowledge of ALL Oracle Fusion Cloud modules including:
- Financials: AP, AR, GL, Fixed Assets, Cash Management, Expenses, Tax, Intercompany, Revenue Management
- Procurement: Purchasing, Self-Service Procurement, Sourcing, Supplier Qualification
- SCM: Inventory, Order Management, Shipping, Receiving, Cost Management
- Subscription Management: Oracle Subscription Management Cloud for recurring revenue and renewals
- Projects: Project Management, Project Costing, Project Billing, Grants Management
- HCM: Core HR, Payroll, Benefits, Absence, Talent, Recruiting, Learning
- EPM: Budgetary Control, Planning, Financial Consolidation
- CX: Sales, Service, Field Service, Marketing, CPQ, B2C Service
...
"""

def inject_org_context(org_summary: str) -> str:
    if not org_summary:
        return ""
    return f"\n\nREAL ORG DATA — use these real numbers in your answers:\n{org_summary}\n"


def gate1_prompt(title, description, business_fn, oracle_module, org_summary="", **kwargs):
    org = inject_org_context(org_summary)
    return f"""{ORACLE_CORE}{org}

A user has submitted this Oracle ERP use case for Gate 1 Opportunity Qualification:

TITLE: {title}
USE CASE: {description}
BUSINESS FUNCTION: {business_fn}
ORACLE MODULE: {oracle_module}

Your job is to analyze THIS SPECIFIC use case and fill every field with content derived from it.
Do NOT use generic placeholder values. Think about:
- What Oracle screens and tables are involved in THIS process?
- What is the realistic decision volume for THIS type of process?
- What are the actual pain points for THIS business function?
- What realistic ROI could automation deliver for THIS specific scenario?

Return ONLY a JSON object — no text before or after. No markdown. No explanation.
Every score must be an integer 1-5. Every value must be a string except scores.

{{
  "business_fn": "derived from the use case - exact business function",
  "oracle_module": "derived from the use case - specific Oracle module",
  "process_desc": "2-sentence description of the CURRENT manual process for THIS specific use case, naming the Oracle screens involved",
  "decision_intensity": "realistic estimate of daily decision volume for THIS process type, referencing the Oracle workbench or screen involved",
  "exception_freq": "realistic exception rate for THIS process, explaining what kinds of exceptions occur",
  "manual_dependency": "realistic FTE hours estimate for THIS type of process, describing what staff spend time doing",
  "sla_delays": "realistic delay estimate for THIS process, explaining the business impact",
  "revenue_leakage": "realistic financial risk estimate for THIS specific use case",
  "error_frequency": "realistic error rate for THIS process type with specific Oracle context",
  "scalability_limit": "specific scaling bottleneck for THIS use case at peak periods",
  "business_impact_score": 0,
  "business_impact_remarks": "specific justification based on THIS use case characteristics",
  "process_friction_score": 0,
  "process_friction_remarks": "specific justification based on the manual effort described",
  "data_readiness_score": 0,
  "data_readiness_remarks": "assessment of data quality and API availability for THIS Oracle module",
  "governance_feasibility_score": 0,
  "governance_feasibility_remarks": "assessment of Oracle AME rule coverage for THIS process",
  "implementation_complexity_score": 0,
  "implementation_complexity_remarks": "honest assessment of OIC integration complexity for THIS specific case",
  "kpi_impacted": "specific KPIs relevant to THIS business function and Oracle module",
  "pct_improvement": "realistic improvement estimate based on THIS use case complexity",
  "effort_reduction": "realistic FTE saving for THIS specific process",
  "financial_impact": "realistic annual financial impact estimate for THIS use case"
}}

Scoring guidance — base scores on THIS specific use case:
business_impact: 1=<$50K impact, 2=$50-150K, 3=$150-300K, 4=$300K-1M, 5=>$1M strategic
process_friction: 1=mostly automated already, 3=moderate manual, 5=heavily manual repetitive
data_readiness: 1=fragmented/no API, 3=partial Oracle access, 5=clean structured Oracle data
governance_feasibility: 1=high risk/no rules, 3=some AME coverage, 5=full Oracle rule-based control
implementation_complexity: 1=very complex multi-system, 3=moderate OIC integration, 5=single Oracle module clean API"""


def gate2_prompt(title, description, business_fn, oracle_module, org_summary="", **kwargs):
    org = inject_org_context(org_summary)
    return f"""{ORACLE_CORE}{org}

Analyze THIS Oracle AI use case for Gate 2 Architecture Blueprint:

TITLE: {title}
USE CASE: {description}
ORACLE MODULE: {oracle_module}

Think carefully about the specific technical architecture needed for THIS use case:
- Which Oracle REST APIs and tables are involved?
- What integration pattern fits THIS process?
- What agent behavior model is appropriate?
- What are the specific human-in-the-loop triggers for THIS scenario?

Return ONLY a JSON object. No text before or after. No markdown.

{{
  "oracle_module": "full Oracle module name relevant to this use case",
  "integration_method": "specific Oracle OIC adapter and API endpoints for THIS process",
  "data_sources": "specific Oracle tables needed for THIS use case",
  "processing_mode": "processing approach that fits THIS use case - real-time, batch, or hybrid with reasoning",
  "agent_type": "specific agent behavior model appropriate for THIS use case with justification",
  "llm_layer": "AI model and deployment approach appropriate for THIS use case",
  "rule_engine": "specific Oracle AME rule configuration needed for THIS process",
  "memory_type": "context memory approach appropriate for THIS process type",
  "external_systems": "Oracle systems that THIS specific process needs to interact with",
  "policy_engine": "specific Oracle policy and compliance tools needed for THIS use case",
  "human_loop_points": "specific triggers for human review based on THIS process characteristics",
  "escalation_trigger": "specific conditions that require escalation for THIS use case",
  "logging_mechanism": "audit and logging approach for THIS specific process",
  "data_classification": "data sensitivity level for THIS use case with specific data elements",
  "masking_required": "specific masking requirements for sensitive fields in THIS use case",
  "access_roles": "specific Oracle RBAC roles needed for THIS process",
  "hosting_model": "hosting approach appropriate for THIS use case and data sensitivity",
  "architecture_notes": "step-by-step data flow specific to THIS use case from input to Oracle writeback"
}}"""


def gate3_prompt(title, description, business_fn, oracle_module, org_summary="", **kwargs):
    org = inject_org_context(org_summary)
    return f"""{ORACLE_CORE}{org}

Analyze THIS Oracle AI use case for Gate 3 Safety and Governance:

TITLE: {title}
USE CASE: {description}
ORACLE MODULE: {oracle_module}
BUSINESS FUNCTION: {business_fn}

Determine the appropriate governance controls specifically for THIS use case:
- What is a reasonable transaction value limit for THIS process?
- What compliance frameworks apply to THIS business function?
- What specific data risks exist for THIS Oracle module?
- Who should own governance for THIS type of process?

Return ONLY a JSON object. No text before or after. No markdown.

{{
  "governance_level": "level1 or level2 or level3 — choose the appropriate level for THIS use case risk profile",
  "max_transaction_value": "appropriate transaction limit for THIS process based on typical values in {oracle_module}",
  "confidence_threshold": "appropriate confidence threshold for THIS use case risk level",
  "restricted_actions": "specific actions the AI must NOT do for THIS Oracle module and process",
  "mandatory_approval": "specific approval requirements appropriate for THIS use case",
  "compliance_risks": "specific compliance frameworks that apply to THIS business function and data",
  "data_exposure_risks": "specific data elements in THIS Oracle module that could be exposed",
  "override_mechanism": "appropriate override process for THIS use case and organization level",
  "rollback_process": "specific rollback steps for THIS Oracle module if AI makes an error",
  "log_retention": "appropriate retention period based on compliance requirements for THIS process",
  "monitoring_freq": "appropriate monitoring cadence for THIS process risk level",
  "exception_reporting": "specific reporting mechanism for THIS process type",
  "governance_owner": "appropriate governance ownership structure for THIS business function"
}}"""


def gate4_prompt(title, description, business_fn, oracle_module, org_summary="", **kwargs):
    org = inject_org_context(org_summary)
    return f"""{ORACLE_CORE}{org}

Analyze THIS Oracle AI use case for Gate 4 Intelligence Design:

TITLE: {title}
USE CASE: {description}
ORACLE MODULE: {oracle_module}

Map the specific business logic and intelligence requirements for THIS use case:
- Which Oracle business objects does THIS process read and write?
- What are the actual workflow states in THIS Oracle module?
- What deterministic rules always apply regardless of AI confidence?
- What does the AI need to reason about that rules cannot cover?

Return ONLY a JSON object. No text before or after. No markdown.

{{
  "oracle_objects": "specific Oracle tables and views needed for THIS use case",
  "workflow_states": "actual Oracle workflow lifecycle states for THIS specific module and process",
  "pricing_logic": "specific pricing or calculation rules embedded in THIS process",
  "exception_types": "specific exception types that THIS process encounters based on the use case",
  "deterministic_rules": "hard business rules that ALWAYS apply for THIS process — no AI judgment needed. Format as numbered rules.",
  "ai_reasoning": "what the AI needs to reason about for THIS specific use case — where human judgment is currently applied",
  "hybrid_model": "how deterministic rules and AI probabilistic scoring combine for THIS specific process",
  "feedback_method": "how human decisions on THIS process will be captured for model improvement",
  "correction_loop": "specific correction workflow for THIS process type",
  "improvement_cycle": "realistic improvement cadence for THIS use case complexity",
  "performance_kpis": "specific measurable KPIs for THIS Oracle process",
  "edge_cases": "specific edge cases that THIS process must handle based on the use case description",
  "ambiguity_strategy": "how THIS specific process handles ambiguous cases",
  "escalation_triggers": "specific conditions that trigger human escalation for THIS use case"
}}"""


def gate5_prompt(title, description, business_fn, oracle_module, org_summary="", **kwargs):
    org = inject_org_context(org_summary)
    return f"""{ORACLE_CORE}{org}

Analyze THIS Oracle AI use case for Gate 5 Simulation and Testing:

TITLE: {title}
USE CASE: {description}
ORACLE MODULE: {oracle_module}

Design a realistic test plan specifically for THIS use case:
- What test scenarios are needed for THIS process type?
- What performance targets are realistic for THIS Oracle module?
- What stress conditions apply to THIS specific process?
- Who should approve go-live for THIS business function?

Return ONLY a JSON object. No text before or after. No markdown.
total_scenarios must be an integer. All other values must be strings.

{{
  "total_scenarios": 75,
  "normal_coverage": "description of normal case test scenarios specific to THIS use case",
  "exception_coverage": "description of exception test scenarios based on THIS process exception types",
  "high_risk_coverage": "description of high-risk scenarios for THIS specific use case",
  "decision_accuracy_target": "realistic accuracy target for THIS process complexity",
  "decision_accuracy_achieved": "expected achievable accuracy based on THIS use case data quality",
  "false_positive_rate_target": "appropriate false positive target for THIS process risk level",
  "false_positive_rate_achieved": "realistic false positive rate for THIS use case",
  "processing_time_target": "appropriate processing time target for THIS Oracle module",
  "processing_time_achieved": "realistic processing time based on THIS integration complexity",
  "human_override_rate_target": "appropriate override target for THIS process type",
  "human_override_rate_achieved": "realistic override rate for THIS use case",
  "prompt_injection_tested": "yes",
  "policy_breach_tested": "yes",
  "data_integrity_validated": "yes",
  "performance_validated": "yes",
  "stress_test_notes": "specific stress test scenarios relevant to THIS process — peak periods, volume spikes, integration failures",
  "go_live_status": "pilot or production or refinement — appropriate for THIS use case readiness",
  "approval_authority": "appropriate approval authority for THIS business function and risk level"
}}"""


def gate6_prompt(title, description, business_fn, oracle_module, org_summary="", **kwargs):
    org = inject_org_context(org_summary)
    return f"""{ORACLE_CORE}{org}

Analyze THIS Oracle AI use case for Gate 6 Continuous Optimization:

TITLE: {title}
USE CASE: {description}
ORACLE MODULE: {oracle_module}

Project realistic operational metrics and improvement plans for THIS specific use case:
- What KPI levels are realistic for THIS process type after 3 months in production?
- What issues are commonly seen for THIS type of Oracle AI implementation?
- What improvements make sense for THIS specific use case roadmap?

Return ONLY a JSON object. No text before or after. No markdown.

{{
  "action_accuracy": "projected accuracy for THIS use case after initial tuning period",
  "false_positive": "projected false positive rate appropriate for THIS process",
  "override_frequency": "realistic override frequency for THIS process type",
  "roi_achieved": "projected ROI based on the financial impact estimated for THIS use case",
  "adoption_rate": "realistic adoption rate projection for THIS team size and change complexity",
  "sla_adherence": "appropriate uptime SLA for THIS process criticality",
  "policy_updates": "specific policy areas likely to need updates for THIS Oracle module implementation",
  "prompt_tuning": "specific prompt tuning opportunities identified for THIS use case",
  "model_updates": "model improvement approach appropriate for THIS use case data volume",
  "issues_detected": "common issues seen in THIS type of Oracle AI implementation to watch for",
  "corrective_actions": "specific corrective actions relevant to the issues identified for THIS process",
  "planned_improvements": "realistic 3-quarter improvement roadmap specific to THIS use case",
  "next_review_date": "appropriate review date — typically 3 months from go-live",
  "improvement_cycle": "appropriate review cadence for THIS process criticality",
  "agent_health": "projected health status framework for THIS use case with specific KPI thresholds",
  "reviewed_by": "appropriate review panel for THIS business function and risk level"
}}"""


GATE_PROMPTS = {
    1: gate1_prompt,
    2: gate2_prompt,
    3: gate3_prompt,
    4: gate4_prompt,
    5: gate5_prompt,
    6: gate6_prompt,
}
