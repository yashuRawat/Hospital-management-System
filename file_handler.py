import csv
import os
from datetime import datetime

LOG_FILE    = "logs/activity.log"
REPORTS_DIR = "reports/"


def log_action(action):
    """Write every action to activity log file"""
    os.makedirs("logs", exist_ok=True)
    with open(LOG_FILE, "a") as f:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"[{timestamp}] {action}\n")


def read_log():
    """Read and display activity log"""
    if not os.path.exists(LOG_FILE):
        print("No activity log found.")
        return
    with open(LOG_FILE, "r") as f:
        content = f.read()
    print(content if content else "Log is empty.")


# ══════════════════════════════════════════════════════
# CSV EXPORT FUNCTIONS
# ══════════════════════════════════════════════════════
def export_patients_csv(patients):
    os.makedirs(REPORTS_DIR, exist_ok=True)
    filename = f"{REPORTS_DIR}patients_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ID","Name","Age","Contact","Gender","Address",
                         "Blood Type","Weight","Height","Ward","Diagnosis","Admission Date"])
        writer.writerows(patients)
    print(f"✔  Patients report saved: {filename}")
    log_action(f"Exported patients CSV → {filename}")


def export_doctors_csv(doctors):
    os.makedirs(REPORTS_DIR, exist_ok=True)
    filename = f"{REPORTS_DIR}doctors_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ID","Name","Age","Contact","Gender","Address",
                         "Specialization","Fee","Qualification","Experience","Join Date"])
        writer.writerows(doctors)
    print(f"✔  Doctors report saved: {filename}")
    log_action(f"Exported doctors CSV → {filename}")


def export_bills_csv(bills):
    os.makedirs(REPORTS_DIR, exist_ok=True)
    filename = f"{REPORTS_DIR}bills_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ID","Patient ID","Amount","Description","Status","Date"])
        writer.writerows(bills)
    print(f"✔  Bills report saved: {filename}")
    log_action(f"Exported bills CSV → {filename}")


def export_inventory_csv(items):
    os.makedirs(REPORTS_DIR, exist_ok=True)
    filename = f"{REPORTS_DIR}inventory_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ID","Item","Category","Qty","Unit Price",
                         "Supplier","Reorder Level","Last Updated"])
        writer.writerows(items)
    print(f"✔  Inventory report saved: {filename}")
    log_action(f"Exported inventory CSV → {filename}")


# ══════════════════════════════════════════════════════
# RECEIPT / TEXT FILE GENERATORS
# ══════════════════════════════════════════════════════
def generate_patient_receipt(patient_row, bills):
    os.makedirs(REPORTS_DIR, exist_ok=True)
    filename = f"{REPORTS_DIR}receipt_patient_{patient_row[0]}_{datetime.now().strftime('%Y%m%d')}.txt"
    total = sum(b[2] for b in bills)
    paid  = sum(b[2] for b in bills if b[4] == "Paid")
    due   = total - paid

    with open(filename, "w") as f:
        f.write("=" * 55 + "\n")
        f.write("         CITY HOSPITAL MANAGEMENT SYSTEM\n")
        f.write("              PATIENT RECEIPT\n")
        f.write("=" * 55 + "\n")
        f.write(f"  Patient ID   : {patient_row[0]}\n")
        f.write(f"  Name         : {patient_row[1]}\n")
        f.write(f"  Age          : {patient_row[2]}\n")
        f.write(f"  Gender       : {patient_row[4]}\n")
        f.write(f"  Blood Type   : {patient_row[6]}\n")
        f.write(f"  Ward         : {patient_row[9]}\n")
        f.write(f"  Diagnosis    : {patient_row[10]}\n")
        f.write(f"  Admitted     : {patient_row[11]}\n")
        f.write("-" * 55 + "\n")
        f.write(f"  {'DESCRIPTION':<25} {'AMOUNT':>10}  {'STATUS'}\n")
        f.write("-" * 55 + "\n")
        for b in bills:
            f.write(f"  {b[3]:<25} Rs.{b[2]:<8.2f}  {b[4]}\n")
        f.write("-" * 55 + "\n")
        f.write(f"  {'TOTAL':<25} Rs.{total:<8.2f}\n")
        f.write(f"  {'PAID':<25} Rs.{paid:<8.2f}\n")
        f.write(f"  {'BALANCE DUE':<25} Rs.{due:<8.2f}\n")
        f.write("=" * 55 + "\n")
        f.write(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 55 + "\n")

    print(f"✔  Receipt saved: {filename}")
    log_action(f"Generated receipt for patient ID {patient_row[0]}")


def generate_appointment_report(appointments):
    os.makedirs(REPORTS_DIR, exist_ok=True)
    filename = f"{REPORTS_DIR}appointments_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(filename, "w") as f:
        f.write("=" * 55 + "\n")
        f.write("         APPOINTMENT REPORT\n")
        f.write(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 55 + "\n")
        for a in appointments:
            f.write(f"\n  ID         : {a[0]}\n")
            f.write(f"  Patient ID : {a[1]}\n")
            f.write(f"  Doctor ID  : {a[2]}\n")
            f.write(f"  Date       : {a[3]}\n")
            f.write(f"  Time       : {a[4]}\n")
            f.write(f"  Reason     : {a[5]}\n")
            f.write("  " + "-" * 40 + "\n")
    print(f"✔  Appointment report saved: {filename}")
    log_action(f"Exported appointment report → {filename}")


def generate_low_stock_report(items):
    os.makedirs(REPORTS_DIR, exist_ok=True)
    filename = f"{REPORTS_DIR}low_stock_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(filename, "w") as f:
        f.write("=" * 55 + "\n")
        f.write("         ⚠  LOW STOCK ALERT REPORT\n")
        f.write(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 55 + "\n")
        if not items:
            f.write("  All items are sufficiently stocked.\n")
        for item in items:
            f.write(f"\n  Item     : {item[1]}\n")
            f.write(f"  Category : {item[2]}\n")
            f.write(f"  Qty      : {item[3]}\n")
            f.write(f"  Reorder  : {item[6]}\n")
            f.write(f"  Supplier : {item[5]}\n")
            f.write("  " + "-" * 40 + "\n")
    print(f"✔  Low stock report saved: {filename}")
    log_action(f"Generated low stock report → {filename}")
