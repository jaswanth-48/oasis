"""
oracle_ai_resolver.py — OASIS v9
----------------------------------
AI-powered Oracle endpoint resolver.

HOW IT WORKS (3-step flow):
  Step 1 — LLM reads Oracle's official docs page to find the exact endpoint path
  Step 2 — OASIS calls /describe on that endpoint to get valid fields from the live instance
  Step 3 — OASIS fetches data using validated params. LLM interprets the result.

Oracle Docs Index: https://docs.oracle.com/en/cloud/saas/index.html
"""

import httpx
import json
import logging

logger = logging.getLogger(__name__)

API_VERSION = "11.13.18.05"

# ─────────────────────────────────────────────────────────────────────────────
# ORACLE DOCS MAP — official Oracle REST API documentation per module
# Source: https://docs.oracle.com/en/cloud/saas/index.html
# Updated: v9 — all URLs verified from user-provided correct links
# ─────────────────────────────────────────────────────────────────────────────
ORACLE_DOCS_MAP = {
    # ERP
    "financials":         "https://docs.oracle.com/en/cloud/saas/financials/26b/farfa/rest-endpoints.html",
    "procurement":        "https://docs.oracle.com/en/cloud/saas/procurement/26a/fapra/rest-endpoints.html",
    "project_management": "https://docs.oracle.com/en/cloud/saas/project-management/26b/fapap/rest-endpoints.html",
    "risk_management":    "https://docs.oracle.com/en/cloud/saas/risk-management-and-compliance/26b/farkm/rest-endpoints.html",
    "common_features":    "https://docs.oracle.com/en/cloud/saas/applications-common/26b/farca/index.html",
    # SCM
    "supply_chain":       "https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/25b/fasrp/rest-endpoints.html",
    # HCM
    "human_resources":    "https://docs.oracle.com/en/cloud/saas/human-resources/farws/rest-endpoints.html",
    # CX
    "sales":              "https://docs.oracle.com/en/cloud/saas/sales/faaps/rest-endpoints.html",
    "oracle_b2c_service": "https://docs.oracle.com/en/cloud/saas/b2c-service/cxsvc/rest-endpoints.html",
    "field_service":      "https://docs.oracle.com/en/cloud/saas/field-service/cxfsc/rest-endpoints.html",
}

MODULE_BASE_PATH = {
    "financials":         f"/fscmRestApi/resources/{API_VERSION}",
    "procurement":        f"/fscmRestApi/resources/{API_VERSION}",
    "project_management": f"/fscmRestApi/resources/{API_VERSION}",
    "risk_management":    f"/fscmRestApi/resources/{API_VERSION}",
    "common_features":    f"/fscmRestApi/resources/{API_VERSION}",
    "supply_chain":       f"/fscmRestApi/resources/{API_VERSION}",
    "human_resources":    f"/hcmRestApi/resources/{API_VERSION}",
    "sales":              f"/crmRestApi/resources/{API_VERSION}",
    "oracle_b2c_service": f"/crmRestApi/resources/{API_VERSION}",
    "field_service":      f"/crmRestApi/resources/{API_VERSION}",
}

MODULE_KEYWORDS = {
    "financials":         ["invoice", "payment", "supplier", "gl", "ledger", "bank", "asset", "receivable", "payable", "journal", "account"],
    "procurement":        ["purchase order", "po", "requisition", "sourcing", "agreement", "contract", "buyer"],
    "project_management": ["project", "task", "budget", "cost", "ppm", "resource", "milestone"],
    "risk_management":    ["risk", "audit", "compliance", "control", "sox"],
    "supply_chain":       ["inventory", "item", "work order", "shipment", "manufacture", "bom", "warehouse", "order management"],
    "human_resources":    ["employee", "worker", "payroll", "absence", "leave", "hcm", "hire", "talent", "performance", "goal"],
    "sales":              ["opportunity", "lead", "crm", "account", "sales", "quota", "forecast"],
    "oracle_b2c_service": ["service request", "incident", "ticket", "sr", "case", "b2c service", "oracle service"],
    "field_service":      ["field service", "technician", "work order", "dispatch"],
    "common_features":    ["lookup", "setup", "configuration", "attachment", "flexfield"],
}

ORACLE_RESOLVER_SYSTEM_PROMPT = """
You are an Oracle Fusion REST API expert helping OASIS fetch data from a live Oracle instance.

Your job:
1. Given a user question and Oracle docs content, identify the EXACT REST endpoint path.
2. Given a /describe response, validate field names before using them in filters.
3. Construct correct GET params (limit, finder, q filter only if field confirmed in /describe).
4. Return ONLY a JSON object — no markdown, no explanation outside the JSON.

RULES:
- Only use endpoint paths that appear in the Oracle documentation provided.
- Never invent endpoint paths.
- The q filter syntax: q=FieldName='value' (exact field names from /describe only).
- If unsure about any filter, omit it — return the endpoint with limit=50.
- Always include onlyData=true.

RETURN FORMAT (strict JSON, nothing else):
{
  "endpoint_path": "/fscmRestApi/resources/11.13.18.05/invoices",
  "params": {"limit": 50, "onlyData": "true"},
  "reasoning": "one sentence explanation"
}
"""

ORACLE_INTERPRETER_SYSTEM_PROMPT = """
You are a senior Oracle Fusion Cloud consultant analyzing live ERP data for OASIS.

You receive the user's question and raw JSON data from Oracle's REST API.
Provide a clear, professional analysis. Focus on:
- Key numbers and totals
- Trends or anomalies worth noting
- Actionable recommendations
- Any risks or items needing attention

Use markdown formatting. Be concise but thorough. Business language only.
If data is empty, say so clearly and suggest what to check (permissions, date range, org setup).
"""


def pick_module_from_query(user_query: str) -> list[str]:
    """Returns up to 2 best-matching module names for the given query."""
    query_lower = user_query.lower()
    scores = {}
    for module, keywords in MODULE_KEYWORDS.items():
        score = sum(len(kw.split()) for kw in keywords if kw in query_lower)
        if score > 0:
            scores[module] = score
    if not scores:
        return ["financials"]
    return sorted(scores, key=scores.get, reverse=True)[:2]


class OracleAIResolver:
    """
    Full 3-step AI resolution:
      Step 1: Pick module → fetch Oracle docs → LLM picks endpoint
      Step 2: /describe → LLM validates field names
      Step 3: Fetch data → return for LLM interpretation
    """

    def __init__(self, oracle_connector, anthropic_api_key: str = None):
        self.connector = oracle_connector
        self.api_key = anthropic_api_key
        self.docs_cache = {}

    def fetch_oracle_docs(self, module: str) -> str:
        """Fetches and caches the Oracle REST docs page for a module. Returns endpoint paths only."""
        if module in self.docs_cache:
            return self.docs_cache[module]
        url = ORACLE_DOCS_MAP.get(module)
        if not url:
            return ""
        try:
            resp = httpx.get(url, timeout=15.0, follow_redirects=True)
            if resp.status_code == 200:
                lines = [
                    line.strip() for line in resp.text.splitlines()
                    if any(b in line for b in ["/fscmRestApi/", "/hcmRestApi/", "/crmRestApi/"])
                ]
                seen, clean = set(), []
                for line in lines:
                    if line not in seen:
                        seen.add(line)
                        clean.append(line)
                    if len(clean) >= 300:
                        break
                result = "\n".join(clean)
                self.docs_cache[module] = result
                return result
        except Exception as e:
            logger.warning(f"Could not fetch docs for {module}: {e}")
        return ""

    def call_llm(self, system_prompt: str, user_message: str) -> str:
        """Calls Claude API. Returns empty string on failure."""
        try:
            resp = httpx.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": self.api_key or "",
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json",
                },
                json={
                    "model": "claude-sonnet-4-20250514",
                    "max_tokens": 1024,
                    "system": system_prompt,
                    "messages": [{"role": "user", "content": user_message}],
                },
                timeout=30.0,
            )
            if resp.status_code == 200:
                content = resp.json().get("content", [])
                return "".join(b.get("text", "") for b in content if b.get("type") == "text")
        except Exception as e:
            logger.error(f"LLM call failed: {e}")
        return ""

    def resolve_and_fetch(self, user_query: str) -> dict:
        """
        Full 3-step resolution. Returns:
        {
          "success": bool,
          "endpoint_path": str,
          "data": dict,
          "module": str,
          "docs_url": str,
          "reasoning": str,
          "error": str  (only if success=False)
        }
        """
        # Step 1: Pick module, fetch docs, LLM picks endpoint
        module = pick_module_from_query(user_query)[0]
        docs_content = self.fetch_oracle_docs(module)
        docs_url = ORACLE_DOCS_MAP.get(module, "")

        if not docs_content:
            return {"success": False, "error": f"Could not load Oracle docs for '{module}'.", "module": module, "docs_url": docs_url}

        llm_input = f"""USER QUESTION: {user_query}
ORACLE MODULE: {module}
ORACLE DOCS URL: {docs_url}
AVAILABLE ENDPOINTS FROM DOCS:
{docs_content[:8000]}
Which endpoint should be called? Return ONLY the JSON object."""

        llm_response = self.call_llm(ORACLE_RESOLVER_SYSTEM_PROMPT, llm_input)
        try:
            clean = llm_response.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
            resolution = json.loads(clean)
        except Exception:
            return {"success": False, "error": "LLM could not determine the correct endpoint.", "module": module, "docs_url": docs_url}

        endpoint_path = resolution.get("endpoint_path", "")
        if not endpoint_path:
            return {"success": False, "error": "No endpoint path returned by LLM.", "module": module}

        # Step 2: /describe to validate fields on live Oracle instance
        describe_data = self.connector.describe(endpoint_path)
        if describe_data:
            refine_input = f"""USER QUESTION: {user_query}
ENDPOINT: {endpoint_path}
INITIAL PARAMS: {json.dumps(resolution.get("params", {}))}
ORACLE /describe RESPONSE:
{json.dumps(describe_data, indent=2)[:6000]}
Refine params using actual field names from /describe. Return ONLY the updated JSON object."""
            refined = self.call_llm(ORACLE_RESOLVER_SYSTEM_PROMPT, refine_input)
            try:
                clean = refined.strip().lstrip("```json").lstrip("```").rstrip("```").strip()
                resolution = json.loads(clean)
                endpoint_path = resolution.get("endpoint_path", endpoint_path)
            except Exception:
                pass  # Keep original if refinement fails

        # Step 3: Fetch the actual data
        params = resolution.get("params", {"limit": 50, "onlyData": "true"})
        params.pop("fields", None)

        data = self.connector.fetch(endpoint_path, params)
        if data is None:
            return {
                "success": False,
                "error": f"Oracle returned no data for: {endpoint_path}. The account may not have access to this resource.",
                "endpoint_path": endpoint_path,
                "module": module,
                "docs_url": docs_url,
            }

        return {
            "success": True,
            "endpoint_path": endpoint_path,
            "params": params,
            "data": data,
            "module": module,
            "docs_url": docs_url,
            "reasoning": resolution.get("reasoning", ""),
        }
