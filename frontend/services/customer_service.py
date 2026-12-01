import requests
from typing import List, Dict, Optional, Tuple

API_CUSTOMERS_URL = "http://127.0.0.1:8000/customers"

class CustomerService:
    @staticmethod
    def get_all() -> Tuple[Optional[List[Dict]], Optional[str]]:
        try:
            res = requests.get(f"{API_CUSTOMERS_URL}/", timeout=5)
            if res.status_code == 200:
                return res.json(), None
            return None, res.json().get("detail", "Error cargando clientes")
        except requests.exceptions.RequestException as e:
            return None, f"Error de red: {e}"

    @staticmethod
    def search_by_email(email: str) -> Tuple[Optional[Dict], Optional[str]]:
        clean_email = email.strip()
        if not clean_email:
            return None, "Ingresá un email para buscar."

        try:
            res = requests.get(
                f"{API_CUSTOMERS_URL}/search",
                params={"email": clean_email},
                timeout=5
            )
            if res.status_code == 200:
                return res.json(), None
            try:
                detail = res.json().get("detail", "Cliente no encontrado")
            except ValueError:
                detail = "Cliente no encontrado"
            return None, detail
        except requests.exceptions.RequestException as e:
            return None, f"Error de red al buscar cliente: {e}"

    @staticmethod
    def create(name: str, email: str, phone: str) -> Tuple[Optional[Dict], Optional[str]]:
        try:
            res = requests.post(f"{API_CUSTOMERS_URL}/", json={"name": name, "email": email, "phone": phone}, timeout=5)
            if res.status_code == 201:
                return res.json(), None
            return None, res.json().get("detail", "Error creando cliente")
        except requests.exceptions.RequestException as e:
            return None, f"Error de red: {e}"

    @staticmethod
    def delete(customer_id: int) -> Tuple[bool, Optional[str]]:
        try:
            res = requests.delete(f"{API_CUSTOMERS_URL}/{customer_id}", timeout=5)
            if res.status_code == 200:
                return True, None
            return False, res.json().get("detail", "No se puede eliminar")
        except requests.exceptions.RequestException as e:
            return False, f"Error de red: {e}"