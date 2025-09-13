# grizzly_api.py
import requests
from typing import Optional, Dict, Any

class GrizzlyAPIError(Exception):
    pass

class GrizzlyAPI:
    def __init__(self, api_key: str, base_url: str = "https://grizzlysms.com/api"):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

    def _post(self, path: str, data: dict) -> dict:
        url = f"{self.base_url}/{path.lstrip('/')}"
        headers = {"Authorization": f"Bearer {self.api_key}", "Accept": "application/json"}
        resp = requests.post(url, json=data, headers=headers, timeout=20)
        j = resp.json()
        if resp.status_code >= 400:
            raise GrizzlyAPIError(j)
        return j

    def _get(self, path: str, params: Optional[dict] = None) -> dict:
        url = f"{self.base_url}/{path.lstrip('/')}"
        headers = {"Authorization": f"Bearer {self.api_key}", "Accept": "application/json"}
        resp = requests.get(url, params=params or {}, headers=headers, timeout=20)
        j = resp.json()
        if resp.status_code >= 400:
            raise GrizzlyAPIError(j)
        return j

    def get_balance(self) -> Dict[str, Any]:
        return self._get("/balance")

    def get_services(self) -> Dict[str, Any]:
        return self._get("/services")

    def buy_number(self, service: str, country: str) -> Dict[str, Any]:
        return self._post("/buy", {"service": service, "country": country})

    def get_order_status(self, order_id: str) -> Dict[str, Any]:
        return self._get(f"/status/{order_id}")

    def get_sms(self, order_id: str) -> Dict[str, Any]:
        return self._get(f"/sms/{order_id}")

    def cancel_order(self, order_id: str) -> Dict[str, Any]:
        return self._post("/cancel", {"order_id": order_id})
