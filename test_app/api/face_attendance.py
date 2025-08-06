import frappe
import base64
from PIL import Image
from io import BytesIO
import numpy as np
import face_recognition
from frappe.utils import now
import os
import cv2

@frappe.whitelist(allow_guest=True)
def face_match(image):
    try:
        # Decode base64 input image
        header, encoded = image.split(",", 1)
        img_data = base64.b64decode(encoded)
        img = Image.open(BytesIO(img_data)).convert("RGB")
        img_np = np.array(img)

        unknown_encoding = face_recognition.face_encodings(img_np)
        if not unknown_encoding:
            return {"success": False, "message": "No face detected in scanned image"}

        unknown_encoding = unknown_encoding[0]

        # Go through all employees
        employees = frappe.get_all("Employee", fields=["name", "employee_name", "employee_number", "image"])
        for emp in employees:
            if not emp.image:
                continue

            file_url = emp.image

            # Handle private and public file paths
            if file_url.startswith("/private/files/"):
                image_path = os.path.join(frappe.get_site_path("private"), file_url.replace("/private/files/", "files/"))
            else:
                image_path = os.path.join(frappe.get_site_path("public"), file_url.lstrip("/"))

            if not os.path.exists(image_path):
                print(f"Image not found: {image_path}")
                continue

            known_img = face_recognition.load_image_file(image_path)
            known_encodings = face_recognition.face_encodings(known_img)
            if not known_encodings:
                print(f"No face encoding for {emp.name}")
                continue

            match = face_recognition.compare_faces([known_encodings[0]], unknown_encoding, tolerance=0.6)
            if match[0]:
                doc = frappe.get_doc({
                    "doctype": "Employee Checkin",
                    "employee": emp.name,
                    "log_type": "IN",
                    "time": now()
                })
                doc.insert(ignore_permissions=True)
                frappe.db.commit()

                return {
                    "success": True,
                    "employee_id": emp.name,
                    "employee_name": emp.employee_name
                }

        return {"success": False, "message": "No matching employee found"}

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Face Match Error")
        return {"success": False, "message": str(e)}
