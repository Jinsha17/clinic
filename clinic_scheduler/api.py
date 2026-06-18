import frappe
from frappe import _
from frappe.utils.password import check_password, update_password
import datetime

# ─────────────────────────────────────────
#  AUTH & AUTHORIZATION HELPERS
# ─────────────────────────────────────────

def is_admin():
	"""Check if the currently logged-in user is an Administrator or System Manager."""
	return frappe.session.user == "Administrator" or "System Manager" in frappe.get_roles()


def ensure_user_exists(email, password, full_name, user_type):
	"""Ensure a standard Frappe User document exists for authentication."""
	if not frappe.db.exists("User", email):
		user = frappe.get_doc({
			"doctype": "User",
			"email": email,
			"first_name": full_name,
			"enabled": 1,
			"send_welcome_email": 0,
			"user_type": user_type
		})
		role_name = "All"
		user.append("roles", {
			"role": role_name
		})
		user.insert(ignore_permissions=True)
		update_password(email, password)
		frappe.db.commit()
	else:
		# Verify and update password in User table if out of sync with Patient/Doctor record
		try:
			check_password(email, password)
		except frappe.AuthenticationError:
			update_password(email, password)
			frappe.db.commit()


# ─────────────────────────────────────────
#  MAPPING HELPERS
# ─────────────────────────────────────────

DAYS_MAP = [
	("Mon", "monday"),
	("Tue", "tuesday"),
	("Wed", "wednesday"),
	("Thu", "thursday"),
	("Fri", "friday"),
	("Sat", "saturday"),
	("Sun", "sunday")
]

def map_doctor(doc):
	"""Map Doctor document fields to the API schema required by the Vue frontend."""
	available_days = doc.get("available_days")
	if not available_days:
		days_list = []
		for abbr, fieldname in DAYS_MAP:
			if doc.get(fieldname):
				days_list.append(abbr)
		available_days = ",".join(days_list)
	
	return {
		"name": doc.name,
		"doctor_name": doc.full_name,
		"specialization": doc.specialization,
		"phone": doc.phone,
		"email": doc.email,
		"bio": doc.get("bio") or "",
		"profile_image": doc.get("profile_image") or "",
		"available_days": available_days,
		"max_appointments": doc.get("max_appointments") or 0
	}


def map_patient(doc):
	"""Map Patient document fields to the API schema required by the Vue frontend."""
	return {
		"name": doc.name,
		"patient_name": doc.full_name,
		"age": doc.age,
		"gender": doc.gender,
		"phone": doc.phone,
		"email": doc.email,
		"profile_image": doc.get("profile_image") or "",
		"medical_history": doc.get("medical_history") or ""
	}


# ─────────────────────────────────────────
#  Unified Login & Registration
# ─────────────────────────────────────────

@frappe.whitelist(allow_guest=True)
def login_patient(email, password):
	"""Authenticate a patient and return their profile details."""
	# Support admin panel login via this route
	if email.lower() in ("administrator@example.com", "admin", "administrator"):
		try:
			frappe.local.login_manager.authenticate("Administrator", password)
			frappe.local.login_manager.post_login()
			return {
				"name": "Administrator",
				"patient_name": "Administrator",
				"email": "administrator@example.com"
			}
		except frappe.AuthenticationError:
			frappe.throw(_("Invalid email or password"), frappe.AuthenticationError)

	patient_name = frappe.db.get_value("Patient", {"email": email}, "name")
	if not patient_name:
		frappe.throw(_("No patient record found for this email."))
		
	p_doc = frappe.get_doc("Patient", patient_name)
	stored_password = p_doc.get_password("password", raise_exception=False)
	if stored_password != password:
		frappe.throw(_("Invalid email or password"), frappe.AuthenticationError)

	# Make sure User record exists for authentication
	ensure_user_exists(email, password, p_doc.full_name, "Website User")

	# Sign in via login manager
	try:
		if getattr(frappe.local, "request", None):
			if not getattr(frappe.local, "login_manager", None):
				from frappe.auth import LoginManager
				frappe.local.login_manager = LoginManager()
			frappe.local.login_manager.authenticate(email, password)
			frappe.local.login_manager.post_login()
	except frappe.AuthenticationError:
		frappe.throw(_("Authentication failed"), frappe.AuthenticationError)

	return map_patient(p_doc)


@frappe.whitelist(allow_guest=True)
def login_doctor(email, password):
	"""Authenticate a doctor and return their profile details."""
	doctor_name = frappe.db.get_value("Doctor", {"email": email}, "name")
	if not doctor_name:
		frappe.throw(_("No doctor record found for this email."))
		
	d_doc = frappe.get_doc("Doctor", doctor_name)
	stored_password = d_doc.get_password("password", raise_exception=False)
	if stored_password != password:
		frappe.throw(_("Invalid email or password"), frappe.AuthenticationError)

	# Make sure User record exists for authentication
	ensure_user_exists(email, password, d_doc.full_name, "System User")

	try:
		if getattr(frappe.local, "request", None):
			if not getattr(frappe.local, "login_manager", None):
				from frappe.auth import LoginManager
				frappe.local.login_manager = LoginManager()
			frappe.local.login_manager.authenticate(email, password)
			frappe.local.login_manager.post_login()
	except frappe.AuthenticationError:
		frappe.throw(_("Authentication failed"), frappe.AuthenticationError)

	return map_doctor(d_doc)


@frappe.whitelist(allow_guest=True)
def login_unified(email, password):
	"""Unified login checking role and authenticating."""
	# 1. Admin login check
	if email.lower() in ("administrator@example.com", "admin", "administrator"):
		try:
			if getattr(frappe.local, "request", None):
				if not getattr(frappe.local, "login_manager", None):
					from frappe.auth import LoginManager
					frappe.local.login_manager = LoginManager()
				frappe.local.login_manager.authenticate("Administrator", password)
				frappe.local.login_manager.post_login()
			return {"role": "admin", "redirect_url": "/admin-panel"}
		except frappe.AuthenticationError:
			frappe.throw(_("Invalid admin credentials"), frappe.AuthenticationError)

	# 2. Doctor login check
	doctor_name = frappe.db.get_value("Doctor", {"email": email}, "name")
	if doctor_name:
		d_doc = frappe.get_doc("Doctor", doctor_name)
		stored_password = d_doc.get_password("password", raise_exception=False)
		if stored_password == password:
			ensure_user_exists(email, password, d_doc.full_name, "System User")
			try:
				if getattr(frappe.local, "request", None):
					if not getattr(frappe.local, "login_manager", None):
						from frappe.auth import LoginManager
						frappe.local.login_manager = LoginManager()
					frappe.local.login_manager.authenticate(email, password)
					frappe.local.login_manager.post_login()
				return {"role": "doctor", "redirect_url": "/doctor-app"}
			except frappe.AuthenticationError:
				frappe.throw(_("Authentication failed"), frappe.AuthenticationError)

	# 3. Patient login check
	patient_name = frappe.db.get_value("Patient", {"email": email}, "name")
	if patient_name:
		p_doc = frappe.get_doc("Patient", patient_name)
		stored_password = p_doc.get_password("password", raise_exception=False)
		if stored_password == password:
			ensure_user_exists(email, password, p_doc.full_name, "Website User")
			try:
				if getattr(frappe.local, "request", None):
					if not getattr(frappe.local, "login_manager", None):
						from frappe.auth import LoginManager
						frappe.local.login_manager = LoginManager()
					frappe.local.login_manager.authenticate(email, password)
					frappe.local.login_manager.post_login()
				return {"role": "patient", "redirect_url": "/clinic-app"}
			except frappe.AuthenticationError:
				frappe.throw(_("Authentication failed"), frappe.AuthenticationError)

	frappe.throw(_("Invalid email or password"), frappe.AuthenticationError)


@frappe.whitelist(allow_guest=True)
def register_patient_self(email, password, full_name, age, gender, phone=None):
	"""Patient self-registration."""
	if frappe.db.exists("Patient", {"email": email}) or frappe.db.exists("Doctor", {"email": email}):
		frappe.throw(_("Email already registered"))

	doc = frappe.new_doc("Patient")
	doc.full_name = full_name
	doc.age = int(age)
	doc.gender = gender
	doc.email = email
	doc.phone = phone
	doc.password = password
	doc.insert(ignore_permissions=True)

	ensure_user_exists(email, password, full_name, "Website User")

	# Log in immediately after sign up
	try:
		if getattr(frappe.local, "request", None):
			if not getattr(frappe.local, "login_manager", None):
				from frappe.auth import LoginManager
				frappe.local.login_manager = LoginManager()
			frappe.local.login_manager.authenticate(email, password)
			frappe.local.login_manager.post_login()
	except frappe.AuthenticationError:
		pass

	frappe.db.commit()
	return {"status": "ok", "redirect_url": "/clinic-app"}


@frappe.whitelist(allow_guest=True)
def register_doctor_self(email, password, full_name, specialization, phone=None, bio=None, available_days=None):
	"""Doctor self-registration."""
	if frappe.db.exists("Patient", {"email": email}) or frappe.db.exists("Doctor", {"email": email}):
		frappe.throw(_("Email already registered"))

	doc = frappe.new_doc("Doctor")
	doc.full_name = full_name
	doc.specialization = specialization
	doc.email = email
	doc.phone = phone
	doc.bio = bio
	doc.password = password
	doc.status = "Active"

	if available_days:
		days_list = [d.strip() for d in available_days.split(",") if d.strip()]
		for abbr, fieldname in DAYS_MAP:
			setattr(doc, fieldname, 1 if abbr in days_list else 0)
		doc.available_days = available_days

	doc.insert(ignore_permissions=True)

	ensure_user_exists(email, password, full_name, "System User")

	# Log in immediately after sign up
	try:
		if getattr(frappe.local, "request", None):
			if not getattr(frappe.local, "login_manager", None):
				from frappe.auth import LoginManager
				frappe.local.login_manager = LoginManager()
			frappe.local.login_manager.authenticate(email, password)
			frappe.local.login_manager.post_login()
	except frappe.AuthenticationError:
		pass

	frappe.db.commit()
	return {"status": "ok", "redirect_url": "/doctor-app"}


@frappe.whitelist(allow_guest=True)
def whoami():
	"""Get role and redirection details of currently logged-in user."""
	user = frappe.session.user
	if user == "Administrator":
		return {"role": "admin", "redirect_url": "/admin-panel", "email": user}
	
	doctor_name = frappe.db.get_value("Doctor", {"email": user}, "name")
	if doctor_name:
		d_doc = frappe.get_doc("Doctor", doctor_name)
		return {"role": "doctor", "redirect_url": "/doctor-app", "email": user, "info": map_doctor(d_doc)}
		
	patient_name = frappe.db.get_value("Patient", {"email": user}, "name")
	if patient_name:
		p_doc = frappe.get_doc("Patient", patient_name)
		return {"role": "patient", "redirect_url": "/clinic-app", "email": user, "info": map_patient(p_doc)}
		
	return {"role": "guest"}


@frappe.whitelist(allow_guest=True)
def logout_user():
	"""Clear active session and log out the user."""
	if hasattr(frappe.local, "login_manager"):
		frappe.local.login_manager.logout()
	frappe.db.commit()
	return {"status": "logged_out"}


# ─────────────────────────────────────────
#  DOCTORS
# ─────────────────────────────────────────

@frappe.whitelist(allow_guest=True)
def get_all_doctors():
	"""Return all active doctors with available days."""
	doctors = frappe.get_all(
		"Doctor",
		fields=["name", "full_name", "specialization", "phone", "email", "bio", "profile_image", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
	)
	return [map_doctor(d) for d in doctors]


@frappe.whitelist()
def update_doctor_availability(doctor_id, available_days):
	"""Doctor updates their available days (comma-separated abbreviations string)."""
	doctor_email = frappe.db.get_value("Doctor", doctor_id, "email")
	if not is_admin() and frappe.session.user != doctor_email:
		frappe.throw(_("Not permitted to modify this profile"), frappe.PermissionError)

	doc = frappe.get_doc("Doctor", doctor_id)
	days_list = [d.strip() for d in available_days.split(",") if d.strip()]
	
	# Sync Checkbox fields
	for abbr, fieldname in DAYS_MAP:
		setattr(doc, fieldname, 1 if abbr in days_list else 0)
		
	doc.available_days = available_days
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	
	return {"status": "updated", "available_days": doc.available_days}


@frappe.whitelist()
def update_doctor_profile(doctor_id, doctor_name=None, specialization=None, phone=None, bio=None):
	"""Doctor updates their own profile details."""
	doctor_email = frappe.db.get_value("Doctor", doctor_id, "email")
	if not is_admin() and frappe.session.user != doctor_email:
		frappe.throw(_("Not permitted to modify this profile"), frappe.PermissionError)

	doc = frappe.get_doc("Doctor", doctor_id)
	if doctor_name is not None:
		doc.doctor_name = doctor_name
	if specialization is not None:
		doc.specialization = specialization
	if phone is not None:
		doc.phone = phone
	if bio is not None:
		doc.bio = bio
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return {"status": "updated"}


# ─────────────────────────────────────────
#  PATIENTS
# ─────────────────────────────────────────

@frappe.whitelist()
def get_all_patients():
	"""Admin: return all patients."""
	if not is_admin():
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	patients = frappe.get_all(
		"Patient",
		fields=["name", "full_name", "age", "gender", "email", "phone"]
	)
	return [map_patient(p) for p in patients]


@frappe.whitelist()
def add_patient(patient_name, age, gender, email, phone):
	"""Admin: create a new patient record."""
	if not is_admin():
		frappe.throw(_("Not permitted"), frappe.PermissionError)
		
	doc = frappe.new_doc("Patient")
	doc.full_name = patient_name
	doc.age = age
	doc.gender = gender
	doc.email = email
	doc.phone = phone
	doc.password = "password123"
	doc.insert(ignore_permissions=True)
	
	ensure_user_exists(email, "password123", patient_name, "Website User")
	
	frappe.db.commit()
	return {"name": doc.name, "patient_name": doc.full_name}


@frappe.whitelist()
def remove_patient(patient_id):
	"""Admin: delete a patient record and cascade clean up references."""
	if not is_admin():
		frappe.throw(_("Not permitted"), frappe.PermissionError)
		
	# Cascade delete appointments and billing records
	frappe.db.delete("Clinic Appointment", {"patient": patient_id})
	frappe.db.delete("Billing Transaction", {"patient": patient_id})
		
	email = frappe.db.get_value("Patient", patient_id, "email")
	frappe.delete_doc("Patient", patient_id, ignore_permissions=True, ignore_links=True)
	if email and frappe.db.exists("User", email):
		frappe.delete_doc("User", email, ignore_permissions=True, ignore_links=True)
		
	frappe.db.commit()
	return {"status": "deleted"}


@frappe.whitelist()
def update_patient_profile(patient_id, patient_name=None, phone=None, age=None, gender=None):
	"""Patient updates their own profile details."""
	patient_email = frappe.db.get_value("Patient", patient_id, "email")
	if not is_admin() and frappe.session.user != patient_email:
		frappe.throw(_("Not permitted to modify this profile"), frappe.PermissionError)

	doc = frappe.get_doc("Patient", patient_id)
	if patient_name is not None:
		doc.patient_name = patient_name
	if phone is not None:
		doc.phone = phone
	if age is not None:
		doc.age = age
	if gender is not None:
		doc.gender = gender
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return {"status": "updated"}


@frappe.whitelist()
def add_doctor(doctor_name, specialization, email, phone, available_days):
	"""Admin: create a new doctor record."""
	if not is_admin():
		frappe.throw(_("Not permitted"), frappe.PermissionError)
		
	doc = frappe.new_doc("Doctor")
	doc.full_name = doctor_name
	doc.specialization = specialization
	doc.email = email
	doc.phone = phone
	doc.password = "password123"
	
	days_list = [d.strip() for d in available_days.split(",") if d.strip()]
	for abbr, fieldname in DAYS_MAP:
		setattr(doc, fieldname, 1 if abbr in days_list else 0)
		
	doc.insert(ignore_permissions=True)
	
	ensure_user_exists(email, "password123", doctor_name, "System User")
	
	frappe.db.commit()
	return {"name": doc.name, "doctor_name": doc.full_name}


@frappe.whitelist()
def remove_doctor(doctor_id):
	"""Admin: delete a doctor record and cascade clean up references."""
	if not is_admin():
		frappe.throw(_("Not permitted"), frappe.PermissionError)
		
	# Cascade delete appointments and time slots
	frappe.db.delete("Clinic Appointment", {"doctor": doctor_id})
	frappe.db.delete("Time Slot", {"doctor": doctor_id})
		
	email = frappe.db.get_value("Doctor", doctor_id, "email")
	frappe.delete_doc("Doctor", doctor_id, ignore_permissions=True, ignore_links=True)
	if email and frappe.db.exists("User", email):
		frappe.delete_doc("User", email, ignore_permissions=True, ignore_links=True)
		
	frappe.db.commit()
	return {"status": "deleted"}


# ─────────────────────────────────────────
#  TIME SLOTS
# ─────────────────────────────────────────

@frappe.whitelist(allow_guest=True)
def get_available_slots(doctor_id, date):
	"""Get available time slots for a doctor on a specific date. Auto-generates fallback slots if weekday matches."""
	slots = frappe.get_all(
		"Time Slot",
		filters={"doctor": doctor_id, "date": date, "status": "Available"},
		fields=["name", "start_time", "end_time", "status"]
	)
	
	if not slots:
		doctor = frappe.get_doc("Doctor", doctor_id)
		day_abbr = frappe.utils.get_datetime(date).strftime("%a")
		available_days = map_doctor(doctor)["available_days"]
		
		# Auto-generate standard hourly slots if doctor works on this weekday
		if day_abbr in available_days:
			default_times = [
				("09:00:00", "10:00:00"),
				("11:00:00", "12:00:00"),
				("14:00:00", "15:00:00")
			]
			for start, end in default_times:
				if not frappe.db.exists("Time Slot", {"doctor": doctor_id, "date": date, "start_time": start}):
					slot_doc = frappe.get_doc({
						"doctype": "Time Slot",
						"doctor": doctor_id,
						"date": date,
						"start_time": start,
						"end_time": end,
						"status": "Available"
					})
					slot_doc.insert(ignore_permissions=True)
			frappe.db.commit()
			
			slots = frappe.get_all(
				"Time Slot",
				filters={"doctor": doctor_id, "date": date, "status": "Available"},
				fields=["name", "start_time", "end_time", "status"]
			)
			
	# Format slot times to HH:MM format for Vue layout
	for s in slots:
		s["start_time"] = str(s["start_time"])[:-3] if len(str(s["start_time"])) == 8 else str(s["start_time"])
		s["end_time"] = str(s["end_time"])[:-3] if len(str(s["end_time"])) == 8 else str(s["end_time"])
		
	return slots


# ─────────────────────────────────────────
#  APPOINTMENTS
# ─────────────────────────────────────────

@frappe.whitelist()
def get_appointments_for_patient(patient_id):
	"""Secure patient appointment history query (RLS isolation)."""
	patient_email = frappe.db.get_value("Patient", patient_id, "email")
	if not is_admin() and frappe.session.user != patient_email:
		frappe.throw(_("Not permitted to view these appointments"), frappe.PermissionError)

	appointments = frappe.get_all(
		"Clinic Appointment",
		filters={"patient": patient_id},
		fields=["name", "patient", "doctor", "time_slot", "appointment_date", "status", "reason", "creation"],
		order_by="appointment_date desc"
	)
	
	result = []
	for a in appointments:
		d_name, d_spec = frappe.db.get_value("Doctor", a.doctor, ["full_name", "specialization"]) or (a.doctor, "")
		p_name = frappe.db.get_value("Patient", a.patient, "full_name") or a.patient
		
		slot_str = ""
		if a.time_slot:
			slot = frappe.db.get_value("Time Slot", a.time_slot, ["start_time", "end_time"], as_dict=True)
			if slot:
				st = str(slot.start_time)
				et = str(slot.end_time)
				st_fmt = st[:-3] if len(st) == 8 else st
				et_fmt = et[:-3] if len(et) == 8 else et
				slot_str = f" ({st_fmt} - {et_fmt})"

		result.append({
			"name": a.name,
			"patient": a.patient,
			"patient_name": p_name,
			"doctor": a.doctor,
			"doctor_name": d_name,
			"specialization": d_spec,
			"appointment_date": str(a.appointment_date) + slot_str,
			"reason": a.reason or "",
			"status": a.status,
			"booking_timestamp": str(a.creation)
		})
	return result


@frappe.whitelist()
def get_appointments_for_doctor(doctor_id):
	"""Secure doctor schedule view (RLS isolation). Only exposes linked patient details (Name, Age)."""
	doctor_email = frappe.db.get_value("Doctor", doctor_id, "email")
	if not is_admin() and frappe.session.user != doctor_email:
		frappe.throw(_("Not permitted to view these appointments"), frappe.PermissionError)

	appointments = frappe.get_all(
		"Clinic Appointment",
		filters={"doctor": doctor_id},
		fields=["name", "patient", "doctor", "time_slot", "appointment_date", "status", "reason", "creation"],
		order_by="appointment_date asc"
	)
	
	result = []
	for a in appointments:
		# Enforces secure patient data binding: Name and Age exposed to Doctor only through this booking link
		p_name, p_age = frappe.db.get_value("Patient", a.patient, ["full_name", "age"]) or (a.patient, 0)
		d_name = frappe.db.get_value("Doctor", a.doctor, "full_name") or a.doctor

		slot_str = ""
		if a.time_slot:
			slot = frappe.db.get_value("Time Slot", a.time_slot, ["start_time", "end_time"], as_dict=True)
			if slot:
				st = str(slot.start_time)
				et = str(slot.end_time)
				st_fmt = st[:-3] if len(st) == 8 else st
				et_fmt = et[:-3] if len(et) == 8 else et
				slot_str = f" ({st_fmt} - {et_fmt})"

		result.append({
			"name": a.name,
			"patient": a.patient,
			"patient_name": p_name,
			"patient_age": p_age,
			"doctor": a.doctor,
			"doctor_name": d_name,
			"appointment_date": str(a.appointment_date) + slot_str,
			"reason": a.reason or "",
			"status": a.status,
			"booking_timestamp": str(a.creation)
		})
	return result


@frappe.whitelist()
def get_all_appointments():
	"""Admin query to view all clinic appointments."""
	if not is_admin():
		frappe.throw(_("Not permitted"), frappe.PermissionError)

	appointments = frappe.get_all(
		"Clinic Appointment",
		fields=["name", "patient", "doctor", "time_slot", "appointment_date", "status", "reason", "creation"],
		order_by="appointment_date desc"
	)
	
	result = []
	for a in appointments:
		p_name = frappe.db.get_value("Patient", a.patient, "full_name") or a.patient
		d_name = frappe.db.get_value("Doctor", a.doctor, "full_name") or a.doctor

		slot_str = ""
		if a.time_slot:
			slot = frappe.db.get_value("Time Slot", a.time_slot, ["start_time", "end_time"], as_dict=True)
			if slot:
				st = str(slot.start_time)
				et = str(slot.end_time)
				st_fmt = st[:-3] if len(st) == 8 else st
				et_fmt = et[:-3] if len(et) == 8 else et
				slot_str = f" ({st_fmt} - {et_fmt})"

		result.append({
			"name": a.name,
			"patient_name": p_name,
			"doctor_name": d_name,
			"appointment_date": str(a.appointment_date) + slot_str,
			"reason": a.reason or "",
			"status": a.status,
			"booking_timestamp": str(a.creation)
		})
	return result


@frappe.whitelist()
def book_appointment(patient_id, patient_name, doctor_id, appointment_date, reason, time_slot=None):
	"""Patient or Admin creates an appointment booking and automatically creates a billing transaction."""
	patient_email = frappe.db.get_value("Patient", patient_id, "email")
	if not is_admin() and frappe.session.user != patient_email:
		frappe.throw(_("Not permitted to book for this patient"), frappe.PermissionError)

	doctor = frappe.get_doc("Doctor", doctor_id)
	day_abbr = frappe.utils.get_datetime(appointment_date).strftime("%a")
	
	available_days = map_doctor(doctor)["available_days"]
	if day_abbr not in available_days:
		frappe.throw(
			_("Dr. {0} is not available on {1}. Available days: {2}").format(
				doctor.full_name, day_abbr, available_days
			)
		)

	# Handle slot-based concurrency booking
	selected_slot = None
	if time_slot:
		slot = frappe.get_doc("Time Slot", time_slot)
		if slot.status != "Available":
			frappe.throw(_("This time slot is no longer available."))
		slot.status = "Booked"
		slot.save(ignore_permissions=True)
		selected_slot = slot.name

	doc = frappe.get_doc({
		"doctype": "Clinic Appointment",
		"patient": patient_id,
		"doctor": doctor_id,
		"time_slot": selected_slot,
		"appointment_date": appointment_date,
		"reason": reason,
		"status": "Scheduled"
	})
	doc.insert(ignore_permissions=True)

	# Automatically generate Billing Transaction Ledger record
	billing = frappe.get_doc({
		"doctype": "Billing Transaction",
		"patient": patient_id,
		"appointment": doc.name,
		"amount": 150.00,
		"status": "Paid",
		"transaction_date": datetime.date.today()
	})
	billing.insert(ignore_permissions=True)

	frappe.db.commit()
	return {"name": doc.name, "status": doc.status}


@frappe.whitelist()
def cancel_appointment(appointment_id):
	"""Cancel an appointment and free up any booked time slots (RLS boundary checked)."""
	doc = frappe.get_doc("Clinic Appointment", appointment_id)
	
	patient_email = frappe.db.get_value("Patient", doc.patient, "email")
	doctor_email = frappe.db.get_value("Doctor", doc.doctor, "email")
	if not is_admin() and frappe.session.user not in (patient_email, doctor_email):
		frappe.throw(_("Not permitted to cancel this appointment"), frappe.PermissionError)

	doc.status = "Cancelled"
	doc.save(ignore_permissions=True)
	
	if doc.time_slot:
		frappe.db.set_value("Time Slot", doc.time_slot, "status", "Available")
		
	frappe.db.commit()
	return {"status": "Cancelled"}


@frappe.whitelist()
def update_appointment_status(appointment_id, status):
	"""Doctor or Admin updates an appointment status (RLS boundary checked)."""
	doc = frappe.get_doc("Clinic Appointment", appointment_id)
	doctor_email = frappe.db.get_value("Doctor", doc.doctor, "email")
	if not is_admin() and frappe.session.user != doctor_email:
		frappe.throw(_("Not permitted to update this appointment"), frappe.PermissionError)

	allowed = ["Scheduled", "Completed", "Cancelled"]
	if status not in allowed:
		frappe.throw(_("Invalid status. Allowed: {0}").format(", ".join(allowed)))
		
	doc.status = status
	doc.save(ignore_permissions=True)
	
	if status == "Cancelled" and doc.time_slot:
		frappe.db.set_value("Time Slot", doc.time_slot, "status", "Available")
		
	frappe.db.commit()
	return {"status": status}


# ─────────────────────────────────────────
#  BILLING LEDGER
# ─────────────────────────────────────────

@frappe.whitelist()
def get_billing_transactions(patient_id):
	"""Patient queries their billing ledger (RLS isolation enforced)."""
	patient_email = frappe.db.get_value("Patient", patient_id, "email")
	if not is_admin() and frappe.session.user != patient_email:
		frappe.throw(_("Not permitted to view billing history"), frappe.PermissionError)

	transactions = frappe.get_all(
		"Billing Transaction",
		filters={"patient": patient_id},
		fields=["name", "appointment", "amount", "status", "transaction_date"],
		order_by="transaction_date desc"
	)
	
	result = []
	for t in transactions:
		d_name = ""
		if t.appointment:
			doctor_id = frappe.db.get_value("Clinic Appointment", t.appointment, "doctor")
			if doctor_id:
				d_name = frappe.db.get_value("Doctor", doctor_id, "full_name") or doctor_id
				
		result.append({
			"name": t.name,
			"appointment": t.appointment,
			"doctor_name": d_name,
			"amount": t.amount,
			"status": t.status,
			"transaction_date": str(t.transaction_date)
		})
	return result


# ─────────────────────────────────────────
#  DASHBOARD STATS
# ─────────────────────────────────────────

@frappe.whitelist()
def get_dashboard_stats():
	"""Admin overview dashboard count stats."""
	if not is_admin():
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	return {
		"total_doctors": frappe.db.count("Doctor"),
		"total_patients": frappe.db.count("Patient"),
		"scheduled": frappe.db.count("Clinic Appointment", {"status": "Scheduled"}),
		"completed": frappe.db.count("Clinic Appointment", {"status": "Completed"}),
		"cancelled": frappe.db.count("Clinic Appointment", {"status": "Cancelled"}),
	}


@frappe.whitelist()
def update_patient_profile(patient_id, profile_image):
	"""Patient updates their own profile details (like profile picture)."""
	patient_email = frappe.db.get_value("Patient", patient_id, "email")
	if not is_admin() and frappe.session.user != patient_email:
		frappe.throw(_("Not permitted to modify this profile"), frappe.PermissionError)

	doc = frappe.get_doc("Patient", patient_id)
	doc.profile_image = profile_image
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return map_patient(doc)


@frappe.whitelist()
def update_doctor_profile(doctor_id, profile_image=None, bio=None):
	"""Doctor updates their profile details (like bio, profile image)."""
	doctor_email = frappe.db.get_value("Doctor", doctor_id, "email")
	if not is_admin() and frappe.session.user != doctor_email:
		frappe.throw(_("Not permitted to modify this profile"), frappe.PermissionError)

	doc = frappe.get_doc("Doctor", doctor_id)
	if profile_image is not None:
		doc.profile_image = profile_image
	if bio is not None:
		doc.bio = bio
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return map_doctor(doc)


@frappe.whitelist()
def get_patient_details(patient_id):
	"""Doctor queries full patient details (RLS verified through appointment relationship)."""
	# Check if this doctor has any appointment with this patient
	user = frappe.session.user
	doctor_name = frappe.db.get_value("Doctor", {"email": user}, "name")
	
	if not is_admin():
		if not doctor_name:
			frappe.throw(_("Not permitted"), frappe.PermissionError)
		# Verify relationship
		has_appt = frappe.db.exists("Clinic Appointment", {"doctor": doctor_name, "patient": patient_id})
		if not has_appt:
			frappe.throw(_("Not permitted to view this patient's details"), frappe.PermissionError)
			
	p_doc = frappe.get_doc("Patient", patient_id)
	return map_patient(p_doc)


@frappe.whitelist()
def add_time_slot(doctor_id, date, start_time, end_time):
	"""Doctor or Admin adds a custom time slot."""
	doctor_email = frappe.db.get_value("Doctor", doctor_id, "email")
	if not is_admin() and frappe.session.user != doctor_email:
		frappe.throw(_("Not permitted"), frappe.PermissionError)

	# Format time strings to HH:MM:SS
	if len(start_time) == 5: start_time += ":00"
	if len(end_time) == 5: end_time += ":00"

	# Check if slot already exists
	if frappe.db.exists("Time Slot", {"doctor": doctor_id, "date": date, "start_time": start_time}):
		frappe.throw(_("This time slot already exists."))

	doc = frappe.get_doc({
		"doctype": "Time Slot",
		"doctor": doctor_id,
		"date": date,
		"start_time": start_time,
		"end_time": end_time,
		"status": "Available"
	})
	doc.insert(ignore_permissions=True)
	frappe.db.commit()
	return doc.name


@frappe.whitelist()
def delete_time_slot(slot_id):
	"""Doctor or Admin deletes a time slot."""
	slot = frappe.get_doc("Time Slot", slot_id)
	doctor_email = frappe.db.get_value("Doctor", slot.doctor, "email")
	if not is_admin() and frappe.session.user != doctor_email:
		frappe.throw(_("Not permitted"), frappe.PermissionError)

	if slot.status == "Booked":
		frappe.throw(_("Cannot delete a booked time slot."))

	frappe.delete_doc("Time Slot", slot_id, ignore_permissions=True)
	frappe.db.commit()
	return {"status": "deleted"}


@frappe.whitelist()
def get_all_slots_for_doctor(doctor_id, date):
	"""Doctor queries all slots (both Available and Booked) for a specific date."""
	doctor_email = frappe.db.get_value("Doctor", doctor_id, "email")
	if not is_admin() and frappe.session.user != doctor_email:
		frappe.throw(_("Not permitted"), frappe.PermissionError)

	slots = frappe.get_all(
		"Time Slot",
		filters={"doctor": doctor_id, "date": date},
		fields=["name", "start_time", "end_time", "status"]
	)
	for s in slots:
		s["start_time"] = str(s["start_time"])[:-3] if len(str(s["start_time"])) == 8 else str(s["start_time"])
		s["end_time"] = str(s["end_time"])[:-3] if len(str(s["end_time"])) == 8 else str(s["end_time"])
	return slots
