"""
oracle_connector.py  — OASIS v9
---------------------------------
Universal Oracle Fusion REST API connector.
- Connects to any Oracle Fusion instance
- Tests connection using 5 reliable endpoints
- Universal fetch() method — no hardcoded module methods
- Never sends 'fields' param (causes 400 errors)
- Returns {"success": True/False, "error": "..."} from test_connection()
"""
import httpx
import logging

logger = logging.getLogger(__name__)

API_VERSION = "11.13.18.05"

TEST_ENDPOINTS = [
    f"/fscmRestApi/resources/{API_VERSION}/invoices",
    f"/fscmRestApi/resources/{API_VERSION}/suppliers",
    f"/fscmRestApi/resources/{API_VERSION}/purchaseOrders",
    f"/hcmRestApi/resources/{API_VERSION}/workers",
    f"/fscmRestApi/resources/{API_VERSION}/businessUnits",
]


class OracleConnector:
    def __init__(self, base_url: str, username: str, password: str):
        self.base_url = base_url.rstrip("/")
        if not self.base_url.startswith("http"):
            self.base_url = "https://" + self.base_url
        self.username = username
        self.password = password
        self.client = httpx.Client(
            auth=(username, password),
            verify=False,
            timeout=30.0,
            headers={"Accept": "application/json"},
        )

    def test_connection(self) -> dict:
        """Tests connection. Returns {"success": True, "endpoint_used": "..."} or {"success": False, "error": "..."}"""
        for endpoint in TEST_ENDPOINTS:
            url = f"{self.base_url}{endpoint}"
            try:
                resp = self.client.get(url, params={"limit": 1, "onlyData": "true"})
                if resp.status_code == 200:
                    return {"success": True, "endpoint_used": endpoint}
                elif resp.status_code == 401:
                    return {"success": False, "error": "Invalid username or password (401)."}
                elif resp.status_code == 403:
                    return {"success": False, "error": "Access denied (403). Account lacks REST API privileges."}
            except httpx.ConnectError:
                return {"success": False, "error": f"Cannot reach server: {self.base_url}"}
            except Exception as e:
                logger.warning(f"{url}: {e}")
                continue
        return {"success": False, "error": "Could not connect. Verify the Oracle Fusion Base URL and account privileges."}

    def fetch(self, full_path: str, params: dict = None) -> dict | None:
        """
        Universal GET — works for ANY Oracle Fusion endpoint.
        full_path: e.g. /fscmRestApi/resources/11.13.18.05/invoices
        Never sends 'fields' param — causes 400 errors on Oracle.
        """
        url = f"{self.base_url}{full_path}"
        safe_params = {"limit": 100, "onlyData": "true"}
        if params:
            safe_params.update(params)
        safe_params.pop("fields", None)  # NEVER send fields param

        try:
            resp = self.client.get(url, params=safe_params)
            if resp.status_code == 200:
                return resp.json()
            logger.warning(f"GET {url} → {resp.status_code}: {resp.text[:300]}")
            return None
        except Exception as e:
            logger.error(f"GET {url} failed: {e}")
            return None

    def describe(self, full_path: str) -> dict | None:
        """
        Calls Oracle's built-in /describe endpoint.
        Returns live field metadata: valid field names, finders, operations.
        Use this before filtering to validate field names.
        """
        return self.fetch(full_path + "/describe")

    def sync_financials(self) -> dict:
        """
        Fetches a sample from core financial endpoints.
        Returns dict of {resource_name: {total, items}} — skips failed endpoints gracefully.
        Used by POST /oracle/sync in main.py.
        """
        endpoints = {
            "invoices":       f"/fscmRestApi/resources/{API_VERSION}/invoices",
            "suppliers":      f"/fscmRestApi/resources/{API_VERSION}/suppliers",
            "purchaseOrders": f"/fscmRestApi/resources/{API_VERSION}/purchaseOrders",
            "businessUnits":  f"/fscmRestApi/resources/{API_VERSION}/businessUnits",
        }
        results = {}
        for name, path in endpoints.items():
            data = self.fetch(path, {"limit": 50})
            if data:
                items = data.get("items", [])
                results[name] = {"total": data.get("count", len(items)), "items": items[:20]}
            else:
                results[name] = None
        return results

    def close(self):
        self.client.close()
