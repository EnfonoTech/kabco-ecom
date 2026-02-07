import frappe
import requests
from datetime import datetime

def sync_farmer():
    url = "https://dev.enfono.com/api_kabco_ecom/api/v1/admin/farmers/"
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

        for farmer in data:
            user = farmer.get("user", {})
            mobile = user.get("mobile")

            # Fix nested dict fields
            district_data = farmer.get("district")
            district = district_data.get("name") if isinstance(district_data, dict) else district_data

            market_places_data = farmer.get("market_places")
            market_places = market_places_data.get("name") if isinstance(market_places_data, dict) else market_places_data

            area_data = farmer.get("area")
            area = area_data.get("name") if isinstance(area_data, dict) else area_data


            if not frappe.db.exists("Farmer", {"mobile": mobile}):
                doc = frappe.get_doc({
                    "doctype": "Farmer",
                    "date_joined": parse_iso_datetime(user.get("date_joined")),
                    "id": farmer.get("id"),
                    "mobile": mobile,
                    "area": area,
                    "market_places": market_places,
                    "name1": farmer.get("name"),
                    "district": district,
                    "dob": farmer.get("dob"),
                    "pincode": farmer.get("pincode"),
                    "whatsapp": farmer.get("whatsapp"),
                    "farming_area": farmer.get("farming_area"),
                    "day_markets": farmer.get("day_markets")
                })
                doc.insert(ignore_permissions=True)
                created.append(doc.name)

        frappe.logger().info(f"[Farmer Sync] {len(created)} new Farmer(s) created.")

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Farmer Sync Failed")

def parse_iso_datetime(value):
    if not value:
        return None
    try:
        # Remove timezone info and convert to datetime string
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return dt.strftime('%Y-%m-%d %H:%M:%S')  # MySQL-friendly format
    except Exception:
        return None