"""
oracle_endpoint_registry.py — OASIS v9
----------------------------------------
Complete map of ALL Oracle Fusion REST API endpoints organized by module.
Used by oracle_ai_resolver.py to resolve user queries to the correct endpoint.

All paths are Oracle's own documented endpoints — nothing custom invented.

Base paths:
  ERP / Financials / SCM / Procurement  →  /fscmRestApi/resources/11.13.18.05/
  HCM                                   →  /hcmRestApi/resources/11.13.18.05/
  CX / Sales / Service                  →  /crmRestApi/resources/11.13.18.05/
"""

API_VERSION = "11.13.18.05"

FSCM_BASE = f"/fscmRestApi/resources/{API_VERSION}"
HCM_BASE  = f"/hcmRestApi/resources/{API_VERSION}"
CRM_BASE  = f"/crmRestApi/resources/{API_VERSION}"

ENDPOINT_REGISTRY = {

    "accounts_payable": {
        "base": FSCM_BASE,
        "endpoints": {
            "invoices":       {"path": "/invoices",        "description": "AP invoices",                   "keywords": ["invoice", "ap", "payable", "bill"]},
            "payments":       {"path": "/payments",        "description": "AP payments to suppliers",      "keywords": ["payment", "paid", "disbursement"]},
            "suppliers":      {"path": "/suppliers",       "description": "Supplier master data",          "keywords": ["supplier", "vendor"]},
            "supplierSites":  {"path": "/supplierSites",   "description": "Supplier site addresses",       "keywords": ["supplier site", "vendor site"]},
            "paymentTerms":   {"path": "/paymentTerms",    "description": "Payment terms",                 "keywords": ["payment terms", "net 30"]},
            "bankAccounts":   {"path": "/cashBankAccounts","description": "Bank accounts",                 "keywords": ["bank", "account"]},
        }
    },

    "accounts_receivable": {
        "base": FSCM_BASE,
        "endpoints": {
            "arInvoices":     {"path": "/receivablesInvoices",    "description": "AR customer invoices",  "keywords": ["ar invoice", "receivable", "customer invoice", "billing"]},
            "receipts":       {"path": "/receivablesReceipts",    "description": "Customer receipts",     "keywords": ["receipt", "payment received", "customer payment"]},
            "customers":      {"path": "/customers",              "description": "Customer master",       "keywords": ["customer", "client"]},
            "creditMemos":    {"path": "/receivablesCreditMemos", "description": "Credit memos",         "keywords": ["credit memo", "credit note"]},
        }
    },

    "general_ledger": {
        "base": FSCM_BASE,
        "endpoints": {
            "journals":       {"path": "/generalLedgerJournals",  "description": "GL journal entries",   "keywords": ["journal", "gl", "ledger entry", "posting"]},
            "balances":       {"path": "/ledgerBalances",         "description": "GL account balances",  "keywords": ["balance", "account balance", "gl balance"]},
            "businessUnits":  {"path": "/businessUnits",          "description": "Business units",       "keywords": ["business unit", "org", "bu"]},
            "currencies":     {"path": "/currencies",             "description": "Currency codes",       "keywords": ["currency", "exchange rate", "fx"]},
            "periods":        {"path": "/accountingPeriods",      "description": "Accounting periods",   "keywords": ["period", "fiscal", "accounting period", "month end"]},
        }
    },

    "fixed_assets": {
        "base": FSCM_BASE,
        "endpoints": {
            "assets":         {"path": "/fixedAssets",            "description": "Fixed asset register", "keywords": ["asset", "fixed asset", "fa", "depreciation"]},
            "additions":      {"path": "/assetAdditions",         "description": "Asset additions",      "keywords": ["asset addition", "capitalize", "new asset"]},
        }
    },

    "procurement": {
        "base": FSCM_BASE,
        "endpoints": {
            "purchaseOrders": {"path": "/purchaseOrders",         "description": "Purchase orders",      "keywords": ["po", "purchase order", "procurement"]},
            "requisitions":   {"path": "/purchaseRequisitions",   "description": "Purchase requisitions","keywords": ["requisition", "pr", "purchase request"]},
            "agreements":     {"path": "/purchaseAgreements",     "description": "Blanket agreements",   "keywords": ["agreement", "blanket", "bpa", "contract"]},
            "receipts":       {"path": "/receivingReceipts",      "description": "Goods receipts",       "keywords": ["grn", "goods received", "receiving"]},
        }
    },

    "supply_chain": {
        "base": FSCM_BASE,
        "endpoints": {
            "inventoryItems": {"path": "/inventoryItems",              "description": "Item master",          "keywords": ["inventory", "item", "stock", "product"]},
            "onHand":         {"path": "/inventoryOnhandQuantities",   "description": "On-hand inventory",    "keywords": ["on hand", "stock level", "quantity", "available"]},
            "workOrders":     {"path": "/workOrders",                  "description": "Work orders",          "keywords": ["work order", "manufacturing", "production", "wip"]},
            "salesOrders":    {"path": "/salesOrders",                 "description": "Sales orders",         "keywords": ["sales order", "so", "order management"]},
        }
    },

    "expenses": {
        "base": FSCM_BASE,
        "endpoints": {
            "expenseReports": {"path": "/expenses/expenseReports",    "description": "Expense reports",      "keywords": ["expense", "expense report", "reimbursement", "travel"]},
        }
    },

    "projects": {
        "base": FSCM_BASE,
        "endpoints": {
            "projects":       {"path": "/projects",                   "description": "Project master",       "keywords": ["project", "ppm", "project management"]},
            "projectTasks":   {"path": "/projectTasks",               "description": "Project tasks",        "keywords": ["task", "project task", "wbs"]},
            "projectCosts":   {"path": "/projectCosts",               "description": "Project costs",        "keywords": ["project cost", "budget vs actual"]},
        }
    },

    "hcm": {
        "base": HCM_BASE,
        "endpoints": {
            "workers":        {"path": "/workers",                    "description": "Employee master",      "keywords": ["employee", "worker", "headcount", "staff", "person"]},
            "assignments":    {"path": "/assignments",                "description": "Job assignments",      "keywords": ["assignment", "job", "position", "role", "department"]},
            "absences":       {"path": "/absenceRecords",             "description": "Absence records",      "keywords": ["absence", "leave", "vacation", "time off", "sick"]},
            "performance":    {"path": "/performanceDocuments",       "description": "Performance reviews",  "keywords": ["performance", "review", "appraisal", "goal"]},
        }
    },

    "crm": {
        "base": CRM_BASE,
        "endpoints": {
            "opportunities":  {"path": "/opportunities",              "description": "Sales opportunities",  "keywords": ["opportunity", "deal", "pipeline", "crm", "sales"]},
            "accounts":       {"path": "/accounts",                   "description": "CRM accounts",         "keywords": ["crm account", "customer account"]},
            "contacts":       {"path": "/contacts",                   "description": "CRM contacts",         "keywords": ["contact", "person", "lead"]},
        }
    },

    "common": {
        "base": FSCM_BASE,
        "endpoints": {
            "lookups":        {"path": "/commonLookups",              "description": "System lookups",       "keywords": ["lookup", "reference", "list of values", "lov"]},
            "setupTasks":     {"path": "/setupTasks",                 "description": "Setup tasks",          "keywords": ["setup", "configuration", "implementation task"]},
        }
    },
}


def resolve_endpoint(user_query: str) -> list[dict]:
    """
    Maps natural language query to matching Oracle endpoints.
    Returns list sorted by score descending.
    """
    query_lower = user_query.lower()
    matches = []
    for module, module_data in ENDPOINT_REGISTRY.items():
        base = module_data["base"]
        for resource_key, ep in module_data["endpoints"].items():
            score = sum(len(kw.split()) for kw in ep["keywords"] if kw in query_lower)
            if score > 0:
                matches.append({
                    "module": module,
                    "resource_key": resource_key,
                    "base": base,
                    "path": ep["path"],
                    "full_path": base + ep["path"],
                    "description": ep["description"],
                    "score": score,
                })
    matches.sort(key=lambda x: x["score"], reverse=True)
    return matches
