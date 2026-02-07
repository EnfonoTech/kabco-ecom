import frappe
import requests
from datetime import datetime

def sync_buyer():
    url = "https://dev.enfono.com/api_kabco_ecom/api/v1/admin/buyers/"
    api_key = frappe.db.get_single_value("ECOM Settings", "api_key")
    if not api_key:
        frappe.throw("ECOM Settings: API Key is not set.")
    headers = {
        "Accept": "application/json",
        "Authorization": f"Api-Key {api_key}",
    }

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()

        data = response.json().get("results", [])

        created = []

        for buyer in data:
            user = buyer.get("user", {})
            mobile = user.get("mobile")

            # Parse nested fields safely
            district_data = buyer.get("district")
            district = district_data.get("name") if isinstance(district_data, dict) else district_data

            area_data = buyer.get("area")
            area = area_data.get("name") if isinstance(area_data, dict) else area_data

            if not frappe.db.exists("Buyer", {"mobile": mobile}):
                doc = frappe.get_doc({
                    "doctype": "Buyer",
                    "mobile": mobile,
                    "name1": buyer.get("name"),
                    "date_joined": parse_iso_datetime(user.get("date_joined")),
                    "district": district,
                    "area": area,
                    "selected_market_place": buyer.get("selected_market_place"),
                    "dob": buyer.get("dob"),
                    "pincode": buyer.get("pincode"),
                    "whatsapp": buyer.get("whatsapp"),
                    "buyer_type": buyer.get("buyer_type")
                })
                doc.insert(ignore_permissions=True)
                created.append(doc.name)

        frappe.logger().info(f"[Buyer Sync] {len(created)} new Buyer(s) created.")

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Buyer Sync Failed")

def parse_iso_datetime(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    except Exception:
        return None
