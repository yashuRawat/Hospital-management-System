import os
import mysql.connector
from mysql.connector import pooling

# Optional: auto-load a .env file if python-dotenv is installed.
# (pip install python-dotenv). Safe to skip if not present.
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ══════════════════════════════════════════════════════
# CONNECTION CONFIG
# Reads from environment variables (with sensible local
# defaults) so you never have to hard-code credentials.
#
# Set these before running the app, e.g.:
#   export MYSQL_HOST=localhost
#   export MYSQL_USER=root
#   export MYSQL_PASSWORD=yourpassword
#   export MYSQL_DB=hospital_db
#   export MYSQL_PORT=3306
# ══════════════════════════════════════════════════════
DB_CONFIG = {
    "host":     os.environ.get("MYSQL_HOST", "localhost"),
    "user":     os.environ.get("MYSQL_USER", "root"),
    "password": os.environ.get("MYSQL_PASSWORD", "idfc"),
    "port":     int(os.environ.get("MYSQL_PORT", 3306)),
}
DB_NAME = os.environ.get("MYSQL_DB", "hospital_db")

_pool = None


def _get_pool():
    global _pool
    if _pool is None:
        _pool = pooling.MySQLConnectionPool(
            pool_name="hospital_pool",
            pool_size=5,
            database=DB_NAME,
            **DB_CONFIG,
        )
    return _pool


def get_connection():
    """Returns a live MySQL connection from the pool."""
    return _get_pool().get_connection()


def _ensure_database_exists():
    """Creates the target database if it doesn't already exist."""
    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute(
        f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` "
        "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
    )
    conn.commit()
    cur.close()
    conn.close()


def create_tables():
    _ensure_database_exists()
    conn = get_connection()
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS patients (
        id             INT AUTO_INCREMENT PRIMARY KEY,
        name           VARCHAR(255) NOT NULL,
        age            INT,
        contact        VARCHAR(50),
        gender         VARCHAR(20),
        address        VARCHAR(255),
        blood_type     VARCHAR(5),
        weight         FLOAT,
        height         FLOAT,
        ward           VARCHAR(50),
        diagnosis      TEXT,
        admission_date VARCHAR(20)
    ) ENGINE=InnoDB''')

    c.execute('''CREATE TABLE IF NOT EXISTS doctors (
        id              INT AUTO_INCREMENT PRIMARY KEY,
        name            VARCHAR(255) NOT NULL,
        age             INT,
        contact         VARCHAR(50),
        gender          VARCHAR(20),
        address         VARCHAR(255),
        specialization  VARCHAR(100),
        fee             FLOAT,
        qualification   VARCHAR(255),
        experience      INT,
        join_date       VARCHAR(20)
    ) ENGINE=InnoDB''')

    c.execute('''CREATE TABLE IF NOT EXISTS staff (
        id                INT AUTO_INCREMENT PRIMARY KEY,
        name              VARCHAR(255) NOT NULL,
        age               INT,
        contact           VARCHAR(50),
        gender            VARCHAR(20),
        address           VARCHAR(255),
        role              VARCHAR(50),
        department        VARCHAR(100),
        salary            FLOAT,
        shift             VARCHAR(20),
        hire_date         VARCHAR(20),
        emergency_contact VARCHAR(50),
        is_on_leave       TINYINT DEFAULT 0
    ) ENGINE=InnoDB''')

    c.execute('''CREATE TABLE IF NOT EXISTS appointments (
        id         INT AUTO_INCREMENT PRIMARY KEY,
        patient_id INT,
        doctor_id  INT,
        date       VARCHAR(20),
        time       VARCHAR(20),
        reason     VARCHAR(255),
        FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
        FOREIGN KEY (doctor_id)  REFERENCES doctors(id)  ON DELETE CASCADE
    ) ENGINE=InnoDB''')

    c.execute('''CREATE TABLE IF NOT EXISTS bills (
        id          INT AUTO_INCREMENT PRIMARY KEY,
        patient_id  INT,
        amount      FLOAT,
        description VARCHAR(255),
        status      VARCHAR(20) DEFAULT 'Unpaid',
        date        VARCHAR(20),
        FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE
    ) ENGINE=InnoDB''')

    c.execute('''CREATE TABLE IF NOT EXISTS medical_records (
        id           INT AUTO_INCREMENT PRIMARY KEY,
        patient_id   INT,
        doctor_id    INT,
        symptoms     TEXT,
        treatment    TEXT,
        medicines    TEXT,
        followup     VARCHAR(20),
        notes        TEXT,
        date         VARCHAR(20),
        FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
        FOREIGN KEY (doctor_id)  REFERENCES doctors(id)  ON DELETE CASCADE
    ) ENGINE=InnoDB''')

    c.execute('''CREATE TABLE IF NOT EXISTS prescriptions (
        id            INT AUTO_INCREMENT PRIMARY KEY,
        patient_id    INT,
        doctor_id     INT,
        duration_days INT,
        medicines     TEXT,
        instructions  VARCHAR(255),
        date_issued   VARCHAR(20),
        FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
        FOREIGN KEY (doctor_id)  REFERENCES doctors(id)  ON DELETE CASCADE
    ) ENGINE=InnoDB''')

    c.execute('''CREATE TABLE IF NOT EXISTS rooms (
        id        INT AUTO_INCREMENT PRIMARY KEY,
        room_no   VARCHAR(20) UNIQUE NOT NULL,
        room_type VARCHAR(50),
        capacity  INT,
        floor     INT,
        is_clean  TINYINT DEFAULT 1
    ) ENGINE=InnoDB''')

    c.execute('''CREATE TABLE IF NOT EXISTS inventory (
        id            INT AUTO_INCREMENT PRIMARY KEY,
        item_name     VARCHAR(255) NOT NULL,
        category      VARCHAR(50),
        quantity      INT,
        unit_price    FLOAT,
        supplier      VARCHAR(255),
        reorder_level INT DEFAULT 10,
        last_updated  VARCHAR(30)
    ) ENGINE=InnoDB''')

    conn.commit()
    c.close()
    conn.close()
    print("✔  Database and tables ready.")


# ══════════════════════════════════════════════════════
# PATIENT QUERIES
# ══════════════════════════════════════════════════════
def add_patient(p):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO patients (name,age,contact,gender,address,blood_type,"
        "weight,height,ward,diagnosis,admission_date) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (p.name, p.age, p.contact, p.gender, p.address,
         p.blood_type, p.weight, p.height, p.ward, p.diagnosis, p.admission_date)
    )
    conn.commit(); c.close(); conn.close()

def get_all_patients():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM patients")
    rows = c.fetchall()
    c.close(); conn.close(); return rows

def get_patient_by_id(pid):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM patients WHERE id=%s", (pid,))
    row = c.fetchone()
    c.close(); conn.close(); return row

def search_patient(name):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM patients WHERE name LIKE %s", (f"%{name}%",))
    rows = c.fetchall()
    c.close(); conn.close(); return rows

def update_patient_diagnosis(pid, diagnosis):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE patients SET diagnosis=%s WHERE id=%s", (diagnosis, pid))
    conn.commit(); c.close(); conn.close()

def delete_patient(pid):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM patients WHERE id=%s", (pid,))
    conn.commit(); c.close(); conn.close()


# ══════════════════════════════════════════════════════
# DOCTOR QUERIES
# ══════════════════════════════════════════════════════
def add_doctor(d):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO doctors (name,age,contact,gender,address,specialization,"
        "fee,qualification,experience,join_date) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (d.name, d.age, d.contact, d.gender, d.address,
         d.specialization, d.fee, d.qualification, d.experience,
         d._Doctor__join_date)
    )
    conn.commit(); c.close(); conn.close()

def get_all_doctors():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM doctors")
    rows = c.fetchall()
    c.close(); conn.close(); return rows

def get_doctor_by_id(did):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM doctors WHERE id=%s", (did,))
    row = c.fetchone()
    c.close(); conn.close(); return row

def search_doctor(name):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM doctors WHERE name LIKE %s", (f"%{name}%",))
    rows = c.fetchall()
    c.close(); conn.close(); return rows

def delete_doctor(did):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM doctors WHERE id=%s", (did,))
    conn.commit(); c.close(); conn.close()


# ══════════════════════════════════════════════════════
# STAFF QUERIES
# ══════════════════════════════════════════════════════
def add_staff(s):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO staff (name,age,contact,gender,address,role,department,"
        "salary,shift,hire_date,emergency_contact,is_on_leave) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (s.name, s.age, s.contact, s.gender, s.address,
         s.role, s.department, s.salary, s.shift, s.hire_date,
         s.emergency_contact, int(s.is_on_leave))
    )
    conn.commit(); c.close(); conn.close()

def get_all_staff():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM staff")
    rows = c.fetchall()
    c.close(); conn.close(); return rows

def delete_staff(sid):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM staff WHERE id=%s", (sid,))
    conn.commit(); c.close(); conn.close()


# ══════════════════════════════════════════════════════
# APPOINTMENT QUERIES
# ══════════════════════════════════════════════════════
def add_appointment(a):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO appointments (patient_id,doctor_id,date,time,reason) VALUES (%s,%s,%s,%s,%s)",
        (a.patient_id, a.doctor_id, a.date, a.time, a.reason)
    )
    conn.commit(); c.close(); conn.close()

def get_all_appointments():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM appointments")
    rows = c.fetchall()
    c.close(); conn.close(); return rows

def get_appointments_by_patient(pid):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM appointments WHERE patient_id=%s", (pid,))
    rows = c.fetchall()
    c.close(); conn.close(); return rows

def delete_appointment(aid):
    conn = get_connection()
    c = conn.cursor()
    c.execute("DELETE FROM appointments WHERE id=%s", (aid,))
    conn.commit(); c.close(); conn.close()


# ══════════════════════════════════════════════════════
# BILL QUERIES
# ══════════════════════════════════════════════════════
def add_bill(b):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO bills (patient_id,amount,description,status,date) VALUES (%s,%s,%s,%s,%s)",
        (b.patient_id, b.amount, b.description, b.status, b.date)
    )
    conn.commit(); c.close(); conn.close()

def get_all_bills():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM bills")
    rows = c.fetchall()
    c.close(); conn.close(); return rows

def get_bills_by_patient(pid):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM bills WHERE patient_id=%s", (pid,))
    rows = c.fetchall()
    c.close(); conn.close(); return rows

def update_bill_status(bill_id, status):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE bills SET status=%s WHERE id=%s", (status, bill_id))
    conn.commit(); c.close(); conn.close()


# ══════════════════════════════════════════════════════
# MEDICAL RECORD QUERIES
# ══════════════════════════════════════════════════════
def add_medical_record(rec):
    import json
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO medical_records (patient_id,doctor_id,symptoms,treatment,"
        "medicines,followup,notes,date) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
        (rec.patient_id, rec.doctor_id, rec.symptoms, rec.treatment,
         json.dumps(rec.medicines), rec.followup_date, "", rec.date)
    )
    conn.commit(); c.close(); conn.close()

def get_records_by_patient(pid):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM medical_records WHERE patient_id=%s", (pid,))
    rows = c.fetchall()
    c.close(); conn.close(); return rows


# ══════════════════════════════════════════════════════
# PRESCRIPTION QUERIES
# ══════════════════════════════════════════════════════
def add_prescription(rx):
    import json
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO prescriptions (patient_id,doctor_id,duration_days,"
        "medicines,instructions,date_issued) VALUES (%s,%s,%s,%s,%s,%s)",
        (rx.patient_id, rx.doctor_id, rx.duration_days,
         json.dumps(rx.medicines), "", rx.date_issued)
    )
    conn.commit(); c.close(); conn.close()

def get_prescriptions_by_patient(pid):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM prescriptions WHERE patient_id=%s", (pid,))
    rows = c.fetchall()
    c.close(); conn.close(); return rows


# ══════════════════════════════════════════════════════
# ROOM QUERIES
# ══════════════════════════════════════════════════════
def add_room(r):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT IGNORE INTO rooms (room_no,room_type,capacity,floor,is_clean) VALUES (%s,%s,%s,%s,%s)",
        (r.room_no, r.room_type, r.capacity, r.floor, int(r.is_clean))
    )
    conn.commit(); c.close(); conn.close()

def get_all_rooms():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM rooms")
    rows = c.fetchall()
    c.close(); conn.close(); return rows

def update_room_clean(room_no, is_clean):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE rooms SET is_clean=%s WHERE room_no=%s", (int(is_clean), room_no))
    conn.commit(); c.close(); conn.close()


# ══════════════════════════════════════════════════════
# INVENTORY QUERIES
# ══════════════════════════════════════════════════════
def add_inventory_item(inv):
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO inventory (item_name,category,quantity,unit_price,"
        "supplier,reorder_level,last_updated) VALUES (%s,%s,%s,%s,%s,%s,%s)",
        (inv.item_name, inv.category, inv.quantity, inv.unit_price,
         inv.supplier, inv.reorder_level,
         inv._Inventory__last_updated)
    )
    conn.commit(); c.close(); conn.close()

def get_all_inventory():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM inventory")
    rows = c.fetchall()
    c.close(); conn.close(); return rows

def update_inventory_quantity(item_id, quantity):
    from datetime import datetime
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "UPDATE inventory SET quantity=%s, last_updated=%s WHERE id=%s",
        (quantity, datetime.now().strftime("%Y-%m-%d %H:%M"), item_id)
    )
    conn.commit(); c.close(); conn.close()

def get_low_stock_items():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM inventory WHERE quantity <= reorder_level")
    rows = c.fetchall()
    c.close(); conn.close(); return rows
