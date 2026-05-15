"""
anonymizer.py — OASIS v9
--------------------------
Converts raw Oracle data (from sync_financials()) into safe statistical summaries.
Raw data is NEVER stored — only anonymized bands and percentages.

Input format (from oracle_connector.sync_financials()):
{
  "invoices":       {"total": int, "items": [...]},
  "suppliers":      {"total": int, "items": [...]},
  "purchaseOrders": {"total": int, "items": [...]},
  "businessUnits":  {"total": int, "items": [...]},
}
"""
from typing import Dict


def build_org_profile(raw_data: dict) -> dict:
    """
    Main entry point. Accepts sync_financials() dict.
    Returns anonymized profile with a plain-English summary for AI prompts.
    """
    if not raw_data:
        return {"summary": "No Oracle data available yet.", "stats": {}}

    invoices       = _safe_items(raw_data.get("invoices"))
    suppliers      = _safe_items(raw_data.get("suppliers"))
    purchase_orders= _safe_items(raw_data.get("purchaseOrders"))
    business_units = _safe_items(raw_data.get("businessUnits"))

    inv_stats  = _anonymize_invoices(invoices)
    sup_stats  = _anonymize_suppliers(suppliers)
    po_stats   = _anonymize_pos(purchase_orders)
    bu_stats   = _anonymize_bus(business_units)

    stats = {
        "invoices":        inv_stats,
        "suppliers":       sup_stats,
        "purchase_orders": po_stats,
        "business_units":  bu_stats,
    }

    summary = _build_summary(inv_stats, sup_stats, po_stats, bu_stats)

    return {"summary": summary, "stats": stats}


# ── Invoice stats ─────────────────────────────────────────────────────────────

def _anonymize_invoices(items: list) -> dict:
    total = len(items)
    if total == 0:
        return {"volume_band": "No data", "amount_band": "Unknown",
                "approval_pct": 0, "hold_pct": 0, "multi_currency": False}

    statuses   = [i.get("InvoiceStatus") or i.get("Status") or "" for i in items]
    amounts    = [_safe_float(i.get("InvoiceAmount") or i.get("Amount")) for i in items]
    currencies = set(i.get("InvoiceCurrencyCode") or i.get("CurrencyCode") or "" for i in items)
    holds      = [s for s in statuses if "HOLD" in s.upper()]

    avg_amt    = sum(amounts) / len(amounts) if amounts else 0

    return {
        "volume_band":    _volume_band(total),
        "amount_band":    _amount_band(avg_amt),
        "approval_pct":   _pct(statuses.count("APPROVED"), total),
        "paid_pct":       _pct(statuses.count("PAID"), total),
        "hold_pct":       _pct(len(holds), total),
        "multi_currency": len(currencies) > 1,
        "currency_count": len(currencies),
    }


# ── Supplier stats ────────────────────────────────────────────────────────────

def _anonymize_suppliers(items: list) -> dict:
    total  = len(items)
    if total == 0:
        return {"volume_band": "No data", "active_pct": 0}

    statuses = [i.get("SupplierStatus") or i.get("Status") or "" for i in items]
    active   = [s for s in statuses if s.upper() in ("ACTIVE", "A")]

    return {
        "volume_band": _volume_band(total),
        "active_pct":  _pct(len(active), total),
    }


# ── Purchase Order stats ──────────────────────────────────────────────────────

def _anonymize_pos(items: list) -> dict:
    total    = len(items)
    if total == 0:
        return {"volume_band": "No data", "open_pct": 0}

    statuses = [i.get("OrderStatus") or i.get("Status") or "" for i in items]
    open_pos = [s for s in statuses if "OPEN" in s.upper()]

    return {
        "volume_band": _volume_band(total),
        "open_pct":    _pct(len(open_pos), total),
    }


# ── Business Unit stats ───────────────────────────────────────────────────────

def _anonymize_bus(items: list) -> dict:
    names = [i.get("BusinessUnitName") or i.get("Name") or "" for i in items if i]
    return {
        "count":    len(items),
        "multi_bu": len(items) > 1,
        "bu_names": names[:5],   # first 5 BU names only — not confidential
    }


# ── Build plain-English summary for AI prompts ───────────────────────────────

def _build_summary(inv: dict, sup: dict, po: dict, bu: dict) -> str:
    parts = []

    if inv.get("volume_band") and inv["volume_band"] != "No data":
        parts.append(f"Invoice volume: {inv['volume_band']} per period.")
        parts.append(f"Average invoice size: {inv['amount_band']}.")
        parts.append(f"Invoice approval rate: {inv['approval_pct']}%. "
                     f"Paid rate: {inv['paid_pct']}%. "
                     f"Hold/exception rate: {inv['hold_pct']}%.")
        if inv.get("multi_currency"):
            parts.append(f"Multi-currency organisation ({inv['currency_count']} currencies).")

    if sup.get("volume_band") and sup["volume_band"] != "No data":
        parts.append(f"Active supplier base: {sup['volume_band']}. "
                     f"Active: {sup['active_pct']}%.")

    if po.get("volume_band") and po["volume_band"] != "No data":
        parts.append(f"Purchase order volume: {po['volume_band']}. "
                     f"Open POs: {po['open_pct']}%.")

    if bu.get("count", 0) > 0:
        label = "Multi-BU organisation" if bu["multi_bu"] else "Single business unit"
        parts.append(f"{label} ({bu['count']} business units).")

    return " ".join(parts) if parts else "Oracle connection established. Awaiting data."


# ── Helpers ───────────────────────────────────────────────────────────────────

def _safe_items(block) -> list:
    """Safely extract items list from sync_financials() block."""
    if block is None:
        return []
    if isinstance(block, dict):
        return block.get("items", []) or []
    if isinstance(block, list):
        return block
    return []

def _safe_float(v) -> float:
    try:
        return float(v or 0)
    except (TypeError, ValueError):
        return 0.0

def _pct(count: int, total: int) -> float:
    return round(count / total * 100, 1) if total > 0 else 0.0

def _volume_band(n: int) -> str:
    if n == 0:      return "None"
    if n < 50:      return "Under 50"
    if n < 200:     return "50-200"
    if n < 500:     return "200-500"
    if n < 1000:    return "500-1,000"
    if n < 5000:    return "1,000-5,000"
    return "Over 5,000"

def _amount_band(avg: float) -> str:
    if avg <= 0:        return "Unknown"
    if avg < 1000:      return "Under $1K"
    if avg < 5000:      return "$1K-$5K"
    if avg < 25000:     return "$5K-$25K"
    if avg < 100000:    return "$25K-$100K"
    if avg < 500000:    return "$100K-$500K"
    return "Over $500K"
