from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from database import (
    create_tables,
    add_patient, get_all_patients, get_patient_by_id,
    search_patient, update_patient_diagnosis, delete_patient,
    add_doctor, get_all_doctors, get_doctor_by_id, search_doctor, delete_doctor,
    add_staff, get_all_staff, delete_staff,
    add_appointment, get_all_appointments, get_appointments_by_patient, delete_appointment,
    add_bill, get_all_bills, get_bills_by_patient, update_bill_status,
    add_medical_record, get_records_by_patient,
    add_prescription, get_prescriptions_by_patient,
    add_room, get_all_rooms, update_room_clean,
    add_inventory_item, get_all_inventory, update_inventory_quantity, get_low_stock_items,
    get_connection,
)
from models import (
    Patient, Doctor, Staff, Appointment, Bill,
    MedicalRecord, Prescription, Room, Inventory,
    CashPayment, CardPayment, InsurancePayment,
)
from file_handler import (
    log_action, export_patients_csv, export_doctors_csv,
    export_bills_csv, export_inventory_csv,
    generate_patient_receipt, generate_low_stock_report,
)
import os

app = Flask(__name__)
app.secret_key = "hospital_secret_key_2024"


# ── Dashboard ────────────────────────────────────────────
@app.route("/")
def dashboard():
    patients   = get_all_patients()
    doctors    = get_all_doctors()
    staff      = get_all_staff()
    apps       = get_all_appointments()
    bills      = get_all_bills()
    inventory  = get_all_inventory()
    low_stock  = get_low_stock_items()

    total_revenue = sum(b[2] for b in bills if b[4] == "Paid")
    unpaid        = sum(b[2] for b in bills if b[4] == "Unpaid")
    critical      = [p for p in patients if p[10] and any(
        k in p[10].lower() for k in ["cardiac","cancer","stroke","icu","critical","coma"]
    )]

    return render_template("dashboard.html",
        total_patients=len(patients),
        total_doctors=len(doctors),
        total_staff=len(staff),
        total_appointments=len(apps),
        total_revenue=total_revenue,
        unpaid=unpaid,
        low_stock_count=len(low_stock),
        critical_count=len(critical),
        recent_patients=patients[-5:][::-1],
        recent_appointments=apps[-5:][::-1],
        low_stock_items=low_stock[:5],
    )


# ══════════════════════════════════════════════════════
# PATIENTS
# ══════════════════════════════════════════════════════
@app.route("/patients")
def patients():
    query = request.args.get("search", "")
    rows  = search_patient(query) if query else get_all_patients()
    return render_template("patients.html", patients=rows, search=query)


@app.route("/patients/add", methods=["GET", "POST"])
def add_patient_route():
    if request.method == "POST":
        try:
            p = Patient(
                request.form["name"], int(request.form["age"]),
                request.form["contact"], request.form["gender"],
                request.form["address"], request.form["blood_type"],
                float(request.form["weight"]), float(request.form["height"]),
                request.form["ward"], request.form["diagnosis"],
            )
            add_patient(p)
            log_action(f"Added patient: {p.name}")
            flash("Patient added successfully!", "success")
            return redirect(url_for("patients"))
        except Exception as e:
            flash(f"Error: {e}", "danger")
    return render_template("patient_form.html",
        blood_types=Patient.VALID_BLOOD_TYPES,
        wards=Patient.VALID_WARDS,
        action="Add", patient=None)


@app.route("/patients/<int:pid>")
def patient_detail(pid):
    patient = get_patient_by_id(pid)
    bills   = get_bills_by_patient(pid)
    apps    = get_appointments_by_patient(pid)
    records = get_records_by_patient(pid)
    rxs     = get_prescriptions_by_patient(pid)
    if not patient:
        flash("Patient not found.", "danger")
        return redirect(url_for("patients"))
    total = sum(b[2] for b in bills)
    paid  = sum(b[2] for b in bills if b[4] == "Paid")
    return render_template("patient_detail.html",
        patient=patient, bills=bills, appointments=apps,
        records=records, prescriptions=rxs,
        total=total, paid=paid, due=total-paid)


@app.route("/patients/<int:pid>/delete")
def delete_patient_route(pid):
    delete_patient(pid)
    log_action(f"Deleted patient ID: {pid}")
    flash("Patient deleted.", "warning")
    return redirect(url_for("patients"))


@app.route("/patients/<int:pid>/update_diagnosis", methods=["POST"])
def update_diagnosis(pid):
    diagnosis = request.form["diagnosis"]
    update_patient_diagnosis(pid, diagnosis)
    log_action(f"Updated diagnosis for patient {pid}")
    flash("Diagnosis updated.", "success")
    return redirect(url_for("patient_detail", pid=pid))


# ══════════════════════════════════════════════════════
# DOCTORS
# ══════════════════════════════════════════════════════
@app.route("/doctors")
def doctors():
    query = request.args.get("search", "")
    rows  = search_doctor(query) if query else get_all_doctors()
    return render_template("doctors.html", doctors=rows, search=query)


@app.route("/doctors/add", methods=["GET", "POST"])
def add_doctor_route():
    if request.method == "POST":
        try:
            d = Doctor(
                request.form["name"], int(request.form["age"]),
                request.form["contact"], request.form["gender"],
                request.form["address"], request.form["specialization"],
                float(request.form["fee"]), request.form["qualification"],
                int(request.form["experience"]),
            )
            add_doctor(d)
            log_action(f"Added doctor: {d.name}")
            flash("Doctor added successfully!", "success")
            return redirect(url_for("doctors"))
        except Exception as e:
            flash(f"Error: {e}", "danger")
    return render_template("doctor_form.html",
        specializations=Doctor.VALID_SPECIALIZATIONS)


@app.route("/doctors/<int:did>/delete")
def delete_doctor_route(did):
    delete_doctor(did)
    log_action(f"Deleted doctor ID: {did}")
    flash("Doctor deleted.", "warning")
    return redirect(url_for("doctors"))


# ══════════════════════════════════════════════════════
# STAFF
# ══════════════════════════════════════════════════════
@app.route("/staff")
def staff():
    rows = get_all_staff()
    return render_template("staff.html", staff=rows)


@app.route("/staff/add", methods=["GET", "POST"])
def add_staff_route():
    if request.method == "POST":
        try:
            s = Staff(
                request.form["name"], int(request.form["age"]),
                request.form["contact"], request.form["gender"],
                request.form["address"], request.form["role"],
                request.form["department"], float(request.form["salary"]),
                request.form["shift"],
            )
            add_staff(s)
            log_action(f"Added staff: {s.name}")
            flash("Staff added successfully!", "success")
            return redirect(url_for("staff"))
        except Exception as e:
            flash(f"Error: {e}", "danger")
    return render_template("staff_form.html",
        roles=Staff.VALID_ROLES, shifts=Staff.VALID_SHIFTS)


@app.route("/staff/<int:sid>/delete")
def delete_staff_route(sid):
    delete_staff(sid)
    log_action(f"Deleted staff ID: {sid}")
    flash("Staff deleted.", "warning")
    return redirect(url_for("staff"))


# ══════════════════════════════════════════════════════
# APPOINTMENTS
# ══════════════════════════════════════════════════════
@app.route("/appointments")
def appointments():
    rows = get_all_appointments()
    return render_template("appointments.html", appointments=rows)


@app.route("/appointments/add", methods=["GET", "POST"])
def add_appointment_route():
    if request.method == "POST":
        try:
            a = Appointment(
                int(request.form["patient_id"]),
                int(request.form["doctor_id"]),
                request.form["date"], request.form["time"],
                request.form["reason"],
            )
            add_appointment(a)
            log_action(f"Booked appointment: Patient {a.patient_id} → Doctor {a.doctor_id}")
            flash("Appointment booked!", "success")
            return redirect(url_for("appointments"))
        except Exception as e:
            flash(f"Error: {e}", "danger")
    return render_template("appointment_form.html",
        patients=get_all_patients(), doctors=get_all_doctors())


@app.route("/appointments/<int:aid>/delete")
def delete_appointment_route(aid):
    delete_appointment(aid)
    log_action(f"Cancelled appointment ID: {aid}")
    flash("Appointment cancelled.", "warning")
    return redirect(url_for("appointments"))


# ══════════════════════════════════════════════════════
# BILLING
# ══════════════════════════════════════════════════════
@app.route("/billing")
def billing():
    bills    = get_all_bills()
    patients = get_all_patients()
    total    = sum(b[2] for b in bills)
    paid     = sum(b[2] for b in bills if b[4] == "Paid")
    return render_template("billing.html",
        bills=bills, patients=patients,
        total=total, paid=paid, due=total-paid)


@app.route("/billing/add", methods=["GET", "POST"])
def add_bill_route():
    if request.method == "POST":
        try:
            b = Bill(
                int(request.form["patient_id"]),
                float(request.form["amount"]),
                request.form["description"],
            )
            add_bill(b)
            log_action(f"Added bill: Patient {b.patient_id} Rs.{b.amount}")
            flash("Bill added!", "success")
            return redirect(url_for("billing"))
        except Exception as e:
            flash(f"Error: {e}", "danger")
    return render_template("bill_form.html", patients=get_all_patients())


@app.route("/billing/<int:bid>/pay", methods=["POST"])
def pay_bill(bid):
    ptype = request.form.get("payment_type", "Cash")
    update_bill_status(bid, "Paid")
    log_action(f"Bill {bid} marked as Paid via {ptype}")
    flash(f"Bill paid via {ptype}!", "success")
    return redirect(url_for("billing"))


# ══════════════════════════════════════════════════════
# MEDICAL RECORDS
# ══════════════════════════════════════════════════════
@app.route("/records")
def records():
    patients = get_all_patients()
    return render_template("records.html", patients=patients)


@app.route("/records/<int:pid>")
def patient_records(pid):
    patient = get_patient_by_id(pid)
    recs    = get_records_by_patient(pid)
    return render_template("patient_records.html", patient=patient, records=recs)


@app.route("/records/add", methods=["GET", "POST"])
def add_record_route():
    if request.method == "POST":
        try:
            rec = MedicalRecord(
                int(request.form["patient_id"]),
                int(request.form["doctor_id"]),
                request.form["symptoms"],
                request.form["treatment"],
            )
            meds   = request.form.getlist("medicine")
            dosages= request.form.getlist("dosage")
            for m, d in zip(meds, dosages):
                if m.strip():
                    rec.add_medicine(m, d)
            if request.form.get("followup"):
                rec.set_followup(request.form["followup"])
            add_medical_record(rec)
            log_action(f"Added medical record: Patient {rec.patient_id}")
            flash("Medical record added!", "success")
            return redirect(url_for("records"))
        except Exception as e:
            flash(f"Error: {e}", "danger")
    return render_template("record_form.html",
        patients=get_all_patients(), doctors=get_all_doctors())


# ══════════════════════════════════════════════════════
# ROOMS
# ══════════════════════════════════════════════════════
@app.route("/rooms")
def rooms():
    rows = get_all_rooms()
    return render_template("rooms.html", rooms=rows)


@app.route("/rooms/add", methods=["GET", "POST"])
def add_room_route():
    if request.method == "POST":
        try:
            r = Room(
                request.form["room_no"], request.form["room_type"],
                int(request.form["capacity"]), int(request.form["floor"]),
            )
            add_room(r)
            log_action(f"Added room: {r.room_no}")
            flash("Room added!", "success")
            return redirect(url_for("rooms"))
        except Exception as e:
            flash(f"Error: {e}", "danger")
    return render_template("room_form.html", room_types=Room.VALID_TYPES)


@app.route("/rooms/<room_no>/clean")
def mark_room_clean(room_no):
    update_room_clean(room_no, True)
    flash(f"Room {room_no} marked as clean.", "success")
    return redirect(url_for("rooms"))


# ══════════════════════════════════════════════════════
# INVENTORY
# ══════════════════════════════════════════════════════
@app.route("/inventory")
def inventory():
    items     = get_all_inventory()
    low_stock = get_low_stock_items()
    return render_template("inventory.html", items=items, low_stock=low_stock)


@app.route("/inventory/add", methods=["GET", "POST"])
def add_inventory_route():
    if request.method == "POST":
        try:
            inv = Inventory(
                request.form["item_name"], request.form["category"],
                int(request.form["quantity"]), float(request.form["unit_price"]),
                request.form["supplier"], int(request.form["reorder_level"]),
            )
            add_inventory_item(inv)
            log_action(f"Added inventory: {inv.item_name}")
            flash("Item added to inventory!", "success")
            return redirect(url_for("inventory"))
        except Exception as e:
            flash(f"Error: {e}", "danger")
    return render_template("inventory_form.html",
        categories=Inventory.VALID_CATEGORIES)


@app.route("/inventory/<int:item_id>/restock", methods=["POST"])
def restock_item(item_id):
    amount = int(request.form["amount"])
    items  = get_all_inventory()
    for item in items:
        if item[0] == item_id:
            update_inventory_quantity(item_id, item[3] + amount)
            log_action(f"Restocked item ID {item_id}: +{amount}")
            flash(f"Restocked {amount} units!", "success")
            break
    return redirect(url_for("inventory"))


# ══════════════════════════════════════════════════════
# REPORTS
# ══════════════════════════════════════════════════════
@app.route("/reports")
def reports():
    return render_template("reports.html")


@app.route("/reports/patients")
def report_patients():
    export_patients_csv(get_all_patients())
    flash("Patients CSV exported to reports/ folder.", "success")
    return redirect(url_for("reports"))


@app.route("/reports/doctors")
def report_doctors():
    export_doctors_csv(get_all_doctors())
    flash("Doctors CSV exported to reports/ folder.", "success")
    return redirect(url_for("reports"))


@app.route("/reports/bills")
def report_bills():
    export_bills_csv(get_all_bills())
    flash("Bills CSV exported to reports/ folder.", "success")
    return redirect(url_for("reports"))


@app.route("/reports/inventory")
def report_inventory():
    export_inventory_csv(get_all_inventory())
    flash("Inventory CSV exported to reports/ folder.", "success")
    return redirect(url_for("reports"))


@app.route("/reports/receipt/<int:pid>")
def report_receipt(pid):
    patient = get_patient_by_id(pid)
    bills   = get_bills_by_patient(pid)
    if patient:
        generate_patient_receipt(patient, bills)
        flash(f"Receipt generated for patient {pid}.", "success")
    return redirect(url_for("reports"))


@app.route("/reports/lowstock")
def report_lowstock():
    generate_low_stock_report(get_low_stock_items())
    flash("Low stock report generated.", "success")
    return redirect(url_for("reports"))


if __name__ == "__main__":
    create_tables()
    log_action("Flask app started.")
    app.run(debug=True)
