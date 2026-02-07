import frappe
import requests

def sync_product():
    url = "https://dev.enfono.com/api_kabco_ecom/api/v1/admin/products/"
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

        for product in data:
            product_id = product.get("id")
            # Safe parsing of 'other_names' field
            other_names = ", ".join(product.get("other_names", [])) if isinstance(product.get("other_names"), list) else product.get("other_names", "")

            if not frappe.db.exists("Product", {"product_id": product_id}):
                doc = frappe.get_doc({
                    "doctype": "Product",
                    "product_id": product_id,
                    "product_name": product.get("name"),
                    "description": product.get("description"),
                    "other_names": other_names
                })
                doc.insert(ignore_permissions=True)
                created.append(doc.name)

        frappe.logger().info(f"[Product Sync] {len(created)} new Product(s) created.")

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Product Sync Failed")
