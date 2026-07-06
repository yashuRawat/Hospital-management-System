from abc import ABC, abstractmethod
from datetime import datetime


# ══════════════════════════════════════════════════════
# ABSTRACT BASE CLASS — Person
# ══════════════════════════════════════════════════════
class Person(ABC):

    def __init__(self, name, age, contact, gender, address):
        self.__name    = None
        self.__age     = None
        self.__contact = None
        self.__gender  = None
        self.__address = None

        self.name    = name
        self.age     = age
        self.contact = contact
        self.gender  = gender
        self.address = address

    @property
    def name(self):    return self.__name
    @property
    def age(self):     return self.__age
    @property
    def contact(self): return self.__contact
    @property
    def gender(self):  return self.__gender
    @property
    def address(self): return self.__address

    @name.setter
    def name(self, value):
        if not value or not isinstance(value, str):
            raise ValueError("Name must be a non-empty string.")
        self.__name = value.strip().title()

    @age.setter
    def age(self, value):
        if not isinstance(value, int) or not (0 < value < 120):
            raise ValueError("Age must be between 1 and 119.")
        self.__age = value

    @contact.setter
    def contact(self, value):
        if not value or len(str(value)) < 10:
            raise ValueError("Contact must be at least 10 digits.")
        self.__contact = str(value)

    @gender.setter
    def gender(self, value):
        if value.lower() not in ["male", "female", "other"]:
            raise ValueError("Gender must be male, female, or other.")
        self.__gender = value.capitalize()

    @address.setter
    def address(self, value):
        if not value or len(value) < 5:
            raise ValueError("Address too short.")
        self.__address = value.strip()

    @abstractmethod
    def get_info(self):
        pass

    def base_info(self):
        return (f"Name: {self.__name} | Age: {self.__age} | "
                f"Gender: {self.__gender} | Contact: {self.__contact} | "
                f"Address: {self.__address}")

    def __str__(self):
        return self.get_info()


# ══════════════════════════════════════════════════════
# PATIENT CLASS
# ══════════════════════════════════════════════════════
class Patient(Person):

    VALID_BLOOD_TYPES = ["A+","A-","B+","B-","AB+","AB-","O+","O-"]
    VALID_WARDS       = ["General","ICU","Emergency","Pediatric",
                         "Maternity","Surgical","Oncology","Orthopedic"]

    def __init__(self, name, age, contact, gender, address,
                 blood_type, weight, height, ward="General", diagnosis=""):
        super().__init__(name, age, contact, gender, address)
        self.__blood_type      = None
        self.__weight          = None
        self.__height          = None
        self.__ward            = None
        self.__diagnosis       = diagnosis
        self.__admission_date  = datetime.now().strftime("%Y-%m-%d")
        self.__medical_history = []
        self.__allergies       = []
        self.__prescriptions   = []

        self.blood_type = blood_type
        self.weight     = weight
        self.height     = height
        self.ward       = ward

    @property
    def blood_type(self):      return self.__blood_type
    @property
    def weight(self):          return self.__weight
    @property
    def height(self):          return self.__height
    @property
    def ward(self):            return self.__ward
    @property
    def diagnosis(self):       return self.__diagnosis
    @property
    def admission_date(self):  return self.__admission_date
    @property
    def allergies(self):       return self.__allergies
    @property
    def medical_history(self): return self.__medical_history

    @blood_type.setter
    def blood_type(self, value):
        if value.upper() not in self.VALID_BLOOD_TYPES:
            raise ValueError(f"Blood type must be one of {self.VALID_BLOOD_TYPES}")
        self.__blood_type = value.upper()

    @weight.setter
    def weight(self, value):
        if not isinstance(value, (int, float)) or not (1 < value < 500):
            raise ValueError("Weight must be between 1 and 500 kg.")
        self.__weight = float(value)

    @height.setter
    def height(self, value):
        if not isinstance(value, (int, float)) or not (30 < value < 300):
            raise ValueError("Height must be between 30 and 300 cm.")
        self.__height = float(value)

    @ward.setter
    def ward(self, value):
        if value not in self.VALID_WARDS:
            raise ValueError(f"Ward must be one of {self.VALID_WARDS}")
        self.__ward = value

    @diagnosis.setter
    def diagnosis(self, value):
        self.__diagnosis = value.strip() if value else "Not diagnosed"

    def bmi(self):
        h_m = self.__height / 100
        bmi = self.__weight / (h_m ** 2)
        if bmi < 18.5:   category = "Underweight"
        elif bmi < 25.0: category = "Normal"
        elif bmi < 30.0: category = "Overweight"
        else:            category = "Obese"
        return round(bmi, 2), category

    def days_admitted(self):
        admission = datetime.strptime(self.__admission_date, "%Y-%m-%d")
        return (datetime.now() - admission).days

    def is_critical(self):
        keywords = ["cancer","cardiac","stroke","icu","critical","failure","coma","trauma"]
        return any(kw in self.__diagnosis.lower() for kw in keywords)

    def add_allergy(self, allergy):
        if allergy not in self.__allergies:
            self.__allergies.append(allergy)

    def add_medical_history(self, condition):
        self.__medical_history.append({
            "condition": condition,
            "date": datetime.now().strftime("%Y-%m-%d")
        })

    def add_prescription(self, prescription):
        self.__prescriptions.append(prescription)

    def get_info(self):
        bmi_val, bmi_cat = self.bmi()
        return (
            f"\n{'='*50}\n[PATIENT INFO]\n{'='*50}\n"
            f"  {self.base_info()}\n"
            f"  Blood Type  : {self.__blood_type}\n"
            f"  Ward        : {self.__ward}\n"
            f"  Diagnosis   : {self.__diagnosis}\n"
            f"  Weight      : {self.__weight} kg | Height: {self.__height} cm\n"
            f"  BMI         : {bmi_val} ({bmi_cat})\n"
            f"  Admitted    : {self.__admission_date} ({self.days_admitted()} days ago)\n"
            f"  Allergies   : {', '.join(self.__allergies) or 'None'}\n"
            f"  Critical    : {'YES ⚠' if self.is_critical() else 'No'}\n"
            f"{'='*50}"
        )


# ══════════════════════════════════════════════════════
# DOCTOR CLASS
# ══════════════════════════════════════════════════════
class Doctor(Person):

    VALID_SPECIALIZATIONS = [
        "Cardiology","Neurology","Orthopedics","Pediatrics",
        "Dermatology","General","Oncology","Psychiatry",
        "Gynecology","ENT","Ophthalmology","Urology"
    ]

    def __init__(self, name, age, contact, gender, address,
                 specialization, fee, qualification, experience):
        super().__init__(name, age, contact, gender, address)
        self.__specialization    = None
        self.__fee               = None
        self.__qualification     = None
        self.__experience        = None
        self.__availability      = {
            "Monday":True,"Tuesday":True,"Wednesday":True,
            "Thursday":True,"Friday":True,"Saturday":False,"Sunday":False
        }
        self.__assigned_patients = []
        self.__join_date         = datetime.now().strftime("%Y-%m-%d")

        self.specialization = specialization
        self.fee            = fee
        self.qualification  = qualification
        self.experience     = experience

    @property
    def specialization(self):    return self.__specialization
    @property
    def fee(self):               return self.__fee
    @property
    def qualification(self):     return self.__qualification
    @property
    def experience(self):        return self.__experience
    @property
    def assigned_patients(self): return self.__assigned_patients
    @property
    def availability(self):      return self.__availability

    @specialization.setter
    def specialization(self, value):
        if value not in self.VALID_SPECIALIZATIONS:
            raise ValueError(f"Must be one of {self.VALID_SPECIALIZATIONS}")
        self.__specialization = value

    @fee.setter
    def fee(self, value):
        if not isinstance(value, (int, float)) or value <= 0:
            raise ValueError("Fee must be positive.")
        self.__fee = float(value)

    @qualification.setter
    def qualification(self, value):
        if not value or len(value) < 2:
            raise ValueError("Qualification cannot be empty.")
        self.__qualification = value.strip()

    @experience.setter
    def experience(self, value):
        if not isinstance(value, int) or value < 0:
            raise ValueError("Experience must be non-negative integer.")
        self.__experience = value

    def is_available(self, day):
        return self.__availability.get(day.capitalize(), False)

    def set_availability(self, day, status: bool):
        if day.capitalize() not in self.__availability:
            raise ValueError("Invalid day.")
        self.__availability[day.capitalize()] = status

    def assign_patient(self, patient_id):
        if patient_id not in self.__assigned_patients:
            self.__assigned_patients.append(patient_id)

    def remove_patient(self, patient_id):
        if patient_id in self.__assigned_patients:
            self.__assigned_patients.remove(patient_id)

    def get_patient_count(self):
        return len(self.__assigned_patients)

    def get_summary(self):
        available_days = [d for d, v in self.__availability.items() if v]
        return (f"Dr. {self.name} | {self.__specialization} | "
                f"{self.__experience} yrs | Fee: Rs.{self.__fee:.2f} | "
                f"Patients: {len(self.__assigned_patients)}")

    def get_info(self):
        available_days = [d for d, v in self.__availability.items() if v]
        return (
            f"\n{'='*50}\n[DOCTOR INFO]\n{'='*50}\n"
            f"  {self.base_info()}\n"
            f"  Specialization : {self.__specialization}\n"
            f"  Qualification  : {self.__qualification}\n"
            f"  Experience     : {self.__experience} years\n"
            f"  Fee            : Rs.{self.__fee:.2f}\n"
            f"  Patients       : {len(self.__assigned_patients)}\n"
            f"  Available on   : {', '.join(available_days)}\n"
            f"  Joined         : {self.__join_date}\n"
            f"{'='*50}"
        )


# ══════════════════════════════════════════════════════
# STAFF CLASS
# ══════════════════════════════════════════════════════
class Staff(Person):

    VALID_ROLES  = ["Nurse","Receptionist","Technician","Pharmacist",
                    "Admin","Cleaner","Security","Lab Assistant"]
    VALID_SHIFTS = ["Morning","Evening","Night"]

    def __init__(self, name, age, contact, gender, address,
                 role, department, salary, shift):
        super().__init__(name, age, contact, gender, address)
        self.__role              = None
        self.__department        = None
        self.__salary            = None
        self.__shift             = None
        self.__hire_date         = datetime.now().strftime("%Y-%m-%d")
        self.__emergency_contact = None
        self.__is_on_leave       = False

        self.role       = role
        self.department = department
        self.salary     = salary
        self.shift      = shift

    @property
    def role(self):              return self.__role
    @property
    def department(self):        return self.__department
    @property
    def salary(self):            return self.__salary
    @property
    def shift(self):             return self.__shift
    @property
    def hire_date(self):         return self.__hire_date
    @property
    def emergency_contact(self): return self.__emergency_contact
    @property
    def is_on_leave(self):       return self.__is_on_leave

    @role.setter
    def role(self, value):
        if value not in self.VALID_ROLES:
            raise ValueError(f"Role must be one of {self.VALID_ROLES}")
        self.__role = value

    @department.setter
    def department(self, value):
        if not value or not isinstance(value, str):
            raise ValueError("Department cannot be empty.")
        self.__department = value.strip()

    @salary.setter
    def salary(self, value):
        if not isinstance(value, (int, float)) or value < 0:
            raise ValueError("Salary must be non-negative.")
        self.__salary = float(value)

    @shift.setter
    def shift(self, value):
        if value not in self.VALID_SHIFTS:
            raise ValueError(f"Shift must be one of {self.VALID_SHIFTS}")
        self.__shift = value

    def annual_salary(self):
        return self.__salary * 12

    def years_of_service(self):
        hire = datetime.strptime(self.__hire_date, "%Y-%m-%d")
        return (datetime.now() - hire).days // 365

    def set_emergency_contact(self, contact):
        self.__emergency_contact = contact

    def go_on_leave(self):
        self.__is_on_leave = True

    def return_from_leave(self):
        self.__is_on_leave = False

    def get_info(self):
        return (
            f"\n{'='*50}\n[STAFF INFO]\n{'='*50}\n"
            f"  {self.base_info()}\n"
            f"  Role             : {self.__role}\n"
            f"  Department       : {self.__department}\n"
            f"  Shift            : {self.__shift}\n"
            f"  Salary           : Rs.{self.__salary:.2f}/month\n"
            f"  Annual Salary    : Rs.{self.annual_salary():.2f}\n"
            f"  Years of Service : {self.years_of_service()}\n"
            f"  On Leave         : {'Yes' if self.__is_on_leave else 'No'}\n"
            f"  Emergency Contact: {self.__emergency_contact or 'Not set'}\n"
            f"{'='*50}"
        )


# ══════════════════════════════════════════════════════
# MEDICAL RECORD CLASS
# ══════════════════════════════════════════════════════
class MedicalRecord:

    def __init__(self, patient_id, doctor_id, symptoms, treatment):
        self.__patient_id    = patient_id
        self.__doctor_id     = doctor_id
        self.__symptoms      = symptoms
        self.__treatment     = treatment
        self.__medicines     = []
        self.__date          = datetime.now().strftime("%Y-%m-%d")
        self.__followup_date = None
        self.__notes         = ""

    @property
    def patient_id(self):    return self.__patient_id
    @property
    def doctor_id(self):     return self.__doctor_id
    @property
    def symptoms(self):      return self.__symptoms
    @property
    def treatment(self):     return self.__treatment
    @property
    def medicines(self):     return self.__medicines
    @property
    def date(self):          return self.__date
    @property
    def followup_date(self): return self.__followup_date

    def add_medicine(self, medicine_name, dosage):
        self.__medicines.append({"medicine": medicine_name, "dosage": dosage})

    def set_followup(self, followup_date):
        self.__followup_date = followup_date

    def add_notes(self, notes):
        self.__notes += f"\n[{self.__date}] {notes}"

    def summary(self):
        meds = "\n    ".join(
            [f"{m['medicine']} — {m['dosage']}" for m in self.__medicines]
        ) or "None"
        return (
            f"\n{'='*50}\n[MEDICAL RECORD — {self.__date}]\n{'='*50}\n"
            f"  Patient ID   : {self.__patient_id}\n"
            f"  Doctor ID    : {self.__doctor_id}\n"
            f"  Symptoms     : {self.__symptoms}\n"
            f"  Treatment    : {self.__treatment}\n"
            f"  Medicines    :\n    {meds}\n"
            f"  Follow-up    : {self.__followup_date or 'Not scheduled'}\n"
            f"  Notes        : {self.__notes.strip() or 'None'}\n"
            f"{'='*50}"
        )

    def __str__(self):
        return self.summary()


# ══════════════════════════════════════════════════════
# PRESCRIPTION CLASS
# ══════════════════════════════════════════════════════
class Prescription:

    def __init__(self, patient_id, doctor_id, duration_days):
        self.__patient_id    = patient_id
        self.__doctor_id     = doctor_id
        self.__duration_days = duration_days
        self.__medicines     = []
        self.__date_issued   = datetime.now().strftime("%Y-%m-%d")
        self.__instructions  = ""

    @property
    def patient_id(self):    return self.__patient_id
    @property
    def doctor_id(self):     return self.__doctor_id
    @property
    def medicines(self):     return self.__medicines
    @property
    def date_issued(self):   return self.__date_issued
    @property
    def duration_days(self): return self.__duration_days

    def add_medicine(self, name, dosage, frequency, meal_time="After meal"):
        self.__medicines.append({
            "name": name, "dosage": dosage,
            "frequency": frequency, "meal_time": meal_time
        })

    def add_instructions(self, text):
        self.__instructions = text

    def display(self):
        lines = "\n    ".join([
            f"{m['name']} | {m['dosage']} | {m['frequency']} | {m['meal_time']}"
            for m in self.__medicines
        ]) or "No medicines added."
        return (
            f"\n{'='*50}\n[PRESCRIPTION — {self.__date_issued}]\n{'='*50}\n"
            f"  Patient ID   : {self.__patient_id}\n"
            f"  Doctor ID    : {self.__doctor_id}\n"
            f"  Duration     : {self.__duration_days} days\n"
            f"  Medicines    :\n    {lines}\n"
            f"  Instructions : {self.__instructions or 'None'}\n"
            f"{'='*50}"
        )

    def __str__(self):
        return self.display()


# ══════════════════════════════════════════════════════
# ROOM CLASS
# ══════════════════════════════════════════════════════
class Room:

    VALID_TYPES = ["General","Private","ICU","Emergency","Operation Theater","Lab"]

    def __init__(self, room_no, room_type, capacity, floor):
        self.__room_no   = room_no
        self.__room_type = None
        self.__capacity  = None
        self.__floor     = floor
        self.__patients  = []
        self.__is_clean  = True

        self.room_type = room_type
        self.capacity  = capacity

    @property
    def room_no(self):   return self.__room_no
    @property
    def room_type(self): return self.__room_type
    @property
    def capacity(self):  return self.__capacity
    @property
    def floor(self):     return self.__floor
    @property
    def patients(self):  return self.__patients
    @property
    def is_clean(self):  return self.__is_clean

    @room_type.setter
    def room_type(self, value):
        if value not in self.VALID_TYPES:
            raise ValueError(f"Room type must be one of {self.VALID_TYPES}")
        self.__room_type = value

    @capacity.setter
    def capacity(self, value):
        if not isinstance(value, int) or value <= 0:
            raise ValueError("Capacity must be a positive integer.")
        self.__capacity = value

    def is_full(self):
        return len(self.__patients) >= self.__capacity

    def admit_patient(self, patient_id):
        if self.is_full():
            raise Exception(f"Room {self.__room_no} is full!")
        if patient_id in self.__patients:
            raise Exception("Patient already in this room.")
        self.__patients.append(patient_id)
        self.__is_clean = False

    def discharge_patient(self, patient_id):
        if patient_id not in self.__patients:
            raise Exception("Patient not found in this room.")
        self.__patients.remove(patient_id)

    def mark_clean(self):
        self.__is_clean = True

    def available_beds(self):
        return self.__capacity - len(self.__patients)

    def get_info(self):
        return (
            f"\n{'='*50}\n[ROOM {self.__room_no}]\n{'='*50}\n"
            f"  Type           : {self.__room_type}\n"
            f"  Floor          : {self.__floor}\n"
            f"  Capacity       : {self.__capacity}\n"
            f"  Occupied       : {len(self.__patients)}\n"
            f"  Available beds : {self.available_beds()}\n"
            f"  Patients       : {self.__patients or 'Empty'}\n"
            f"  Clean          : {'Yes' if self.__is_clean else 'No'}\n"
            f"{'='*50}"
        )

    def __str__(self):
        return self.get_info()


# ══════════════════════════════════════════════════════
# INVENTORY CLASS
# ══════════════════════════════════════════════════════
class Inventory:

    VALID_CATEGORIES = ["Medicine","Equipment","Surgical",
                        "Lab Supplies","PPE","Stationery"]

    def __init__(self, item_name, category, quantity,
                 unit_price, supplier, reorder_level=10):
        self.__item_name     = None
        self.__category      = None
        self.__quantity      = None
        self.__unit_price    = None
        self.__supplier      = supplier
        self.__reorder_level = reorder_level
        self.__last_updated  = datetime.now().strftime("%Y-%m-%d %H:%M")

        self.item_name  = item_name
        self.category   = category
        self.quantity   = quantity
        self.unit_price = unit_price

    @property
    def item_name(self):     return self.__item_name
    @property
    def category(self):      return self.__category
    @property
    def quantity(self):      return self.__quantity
    @property
    def unit_price(self):    return self.__unit_price
    @property
    def supplier(self):      return self.__supplier
    @property
    def reorder_level(self): return self.__reorder_level

    @item_name.setter
    def item_name(self, value):
        if not value or not isinstance(value, str):
            raise ValueError("Item name cannot be empty.")
        self.__item_name = value.strip()

    @category.setter
    def category(self, value):
        if value not in self.VALID_CATEGORIES:
            raise ValueError(f"Category must be one of {self.VALID_CATEGORIES}")
        self.__category = value

    @quantity.setter
    def quantity(self, value):
        if not isinstance(value, int) or value < 0:
            raise ValueError("Quantity must be a non-negative integer.")
        self.__quantity = value
        self.__last_updated = datetime.now().strftime("%Y-%m-%d %H:%M")

    @unit_price.setter
    def unit_price(self, value):
        if not isinstance(value, (int, float)) or value < 0:
            raise ValueError("Unit price must be non-negative.")
        self.__unit_price = float(value)

    def total_value(self):
        return self.__quantity * self.__unit_price

    def restock(self, amount):
        if amount <= 0:
            raise ValueError("Restock amount must be positive.")
        self.__quantity += amount
        self.__last_updated = datetime.now().strftime("%Y-%m-%d %H:%M")
        print(f"Restocked {amount} units of '{self.__item_name}'. New qty: {self.__quantity}")

    def use_item(self, amount):
        if amount > self.__quantity:
            raise Exception(f"Not enough stock! Available: {self.__quantity}")
        self.__quantity -= amount
        self.__last_updated = datetime.now().strftime("%Y-%m-%d %H:%M")
        if self.needs_reorder():
            print(f"⚠  LOW STOCK: '{self.__item_name}' has only {self.__quantity} units left!")

    def needs_reorder(self):
        return self.__quantity <= self.__reorder_level

    def get_info(self):
        return (
            f"\n{'='*50}\n[INVENTORY]\n{'='*50}\n"
            f"  Item          : {self.__item_name}\n"
            f"  Category      : {self.__category}\n"
            f"  Quantity      : {self.__quantity}\n"
            f"  Unit Price    : Rs.{self.__unit_price:.2f}\n"
            f"  Total Value   : Rs.{self.total_value():.2f}\n"
            f"  Supplier      : {self.__supplier}\n"
            f"  Reorder Level : {self.__reorder_level}\n"
            f"  Needs Reorder : {'YES ⚠' if self.needs_reorder() else 'No'}\n"
            f"  Last Updated  : {self.__last_updated}\n"
            f"{'='*50}"
        )

    def __str__(self):
        return self.get_info()


# ══════════════════════════════════════════════════════
# ABSTRACT PAYMENT + 3 SUBCLASSES (Polymorphism)
# ══════════════════════════════════════════════════════
class Payment(ABC):

    def __init__(self, amount, patient_id):
        self._amount     = amount
        self._patient_id = patient_id
        self._date       = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._status     = "Pending"

    @abstractmethod
    def process(self): pass

    @abstractmethod
    def get_receipt(self): pass

    def get_status(self): return self._status


class CashPayment(Payment):
    def process(self):
        self._status = "Paid"
        print(f"Cash payment of Rs.{self._amount} processed successfully.")

    def get_receipt(self):
        return (f"[CASH RECEIPT] Patient:{self._patient_id} | "
                f"Rs.{self._amount} | {self._date} | Status:{self._status}")


class CardPayment(Payment):
    def __init__(self, amount, patient_id, card_last4):
        super().__init__(amount, patient_id)
        self.__card_last4 = card_last4

    def process(self):
        self._status = "Paid"
        print(f"Card payment of Rs.{self._amount} processed (****{self.__card_last4}).")

    def get_receipt(self):
        return (f"[CARD RECEIPT] Patient:{self._patient_id} | "
                f"Rs.{self._amount} | Card:****{self.__card_last4} | "
                f"{self._date} | Status:{self._status}")


class InsurancePayment(Payment):
    def __init__(self, amount, patient_id, provider, policy_no):
        super().__init__(amount, patient_id)
        self.__provider  = provider
        self.__policy_no = policy_no

    def process(self):
        self._status = "Claimed"
        print(f"Insurance claim of Rs.{self._amount} filed with {self.__provider}.")

    def get_receipt(self):
        return (f"[INSURANCE RECEIPT] Patient:{self._patient_id} | "
                f"Rs.{self._amount} | Provider:{self.__provider} | "
                f"Policy:{self.__policy_no} | {self._date} | Status:{self._status}")


# ══════════════════════════════════════════════════════
# APPOINTMENT CLASS
# ══════════════════════════════════════════════════════
class Appointment:
    def __init__(self, patient_id, doctor_id, date, time, reason):
        self.patient_id = patient_id
        self.doctor_id  = doctor_id
        self.date       = date
        self.time       = time
        self.reason     = reason

    def __str__(self):
        return (f"Appointment | Patient:{self.patient_id} | "
                f"Doctor:{self.doctor_id} | {self.date} {self.time} | {self.reason}")


# ══════════════════════════════════════════════════════
# BILL CLASS
# ══════════════════════════════════════════════════════
class Bill:
    def __init__(self, patient_id, amount, description, status="Unpaid"):
        self.__patient_id  = patient_id
        self.__amount      = amount
        self.__description = description
        self.__status      = status
        self.__date        = datetime.now().strftime("%Y-%m-%d")

    @property
    def patient_id(self):  return self.__patient_id
    @property
    def amount(self):      return self.__amount
    @property
    def description(self): return self.__description
    @property
    def status(self):      return self.__status
    @property
    def date(self):        return self.__date

    def __str__(self):
        return (f"Bill | Patient:{self.__patient_id} | "
                f"Rs.{self.__amount} | {self.__description} | {self.__status}")
