import csv
import json
import os

patients = {}
appointments = []

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATIENTS = os.path.join(BASE_DIR, "patients.csv")
CSV_APPOINTMENTS = os.path.join(BASE_DIR, "appointments.csv")
AUDIT_PATH = os.path.join(BASE_DIR, "audit.log")
BACKUP_PATH = os.path.join(BASE_DIR, "backup.json")

def load_patients():
    try:
        with open(CSV_PATIENTS, "r", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) != 4:
                    continue
                pid, name, diag, meds = row
                patients[int(pid.strip())] = {
                    "name": name.strip(),
                    "diagnosis": diag.strip(),
                    "medications": meds.strip().split(";")
                }
        print("\nPatients loaded successfully!\n")
        display_patients()
    except FileNotFoundError:
        print("patients.csv not found. Creating one...")
        with open(CSV_PATIENTS, "w", encoding="utf-8") as f:
            pass

def save_patients():
    with open(CSV_PATIENTS, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for pid, p in patients.items():
            writer.writerow([pid, p['name'], p['diagnosis'], ";".join(p['medications'])])

def load_appointments():
    if not os.path.exists(CSV_APPOINTMENTS):
        return
    with open(CSV_APPOINTMENTS, "r", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) != 4:
                continue
            date, time, doctor, pid = row
            appointments.append((date, time, doctor, int(pid)))

def save_appointments():
    with open(CSV_APPOINTMENTS, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for ap in appointments:
            writer.writerow([ap[0], ap[1], ap[2], ap[3]])

def display_patients():
    if not patients:
        print("No patient data available.\n")
        return
    print("========== Patient Records ==========")
    for pid, p in patients.items():
        print(
            f"ID: {pid} | Name: {p['name']} | Diagnosis: {p['diagnosis']} "
            f"| Medications: {', '.join(p['medications'])}"
        )
    print("=====================================\n")

def display_appointments():
    if not appointments:
        print("No appointments scheduled.\n")
        return
    print("========== Appointments ==========")
    for ap in appointments:
        pid = ap[3]
        print(f"{ap[0]} {ap[1]} | Dr.{ap[2]} | Patient: {patients[pid]['name']}")
    print("=================================\n")

def log(msg):
    with open(AUDIT_PATH, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

def backup():
    try:
        with open(BACKUP_PATH, "w", encoding="utf-8") as f:
            json.dump({"patients": patients, "appointments": appointments}, f, indent=4)
        print("Backup created successfully.\n")
        log("Backup created")
    except Exception:
        print("Backup failed – recovering...")
        log("Backup failed")

# ------------------- PATIENT MANAGEMENT -------------------
def add_patient():
    try:
        pid = int(input("Enter new Patient ID: "))
        if pid in patients:
            print("Patient ID already exists!\n")
            return
        name = input("Enter patient name: ").strip()
        diag = input("Enter diagnosis: ").strip()
        meds = input("Enter medications (separated by semicolon ; ): ").strip()
        patients[pid] = {
            "name": name,
            "diagnosis": diag,
            "medications": meds.split(";")
        }
        save_patients()
        print(f"Patient {name} added successfully.\n")
        log(f"New patient added: {pid} - {name}")
    except ValueError:
        print("Invalid input. Patient ID must be a number.\n")

# ------------------- APPOINTMENTS -------------------
def schedule():
    try:
        pid = int(input("Enter patient ID: "))
        if pid not in patients:
            print("Invalid Patient ID\n")
            log(f"Failed schedule for ID {pid}")
            return
    except ValueError:
        print("Patient ID must be a number.\n")
        return

    date = input("Enter appointment date (YYYY-MM-DD): ")
    time = input("Enter appointment time (HH:MM): ")
    doctor = input("Enter doctor name: ")

    for a in appointments:
        if a[0] == date and a[1] == time:
            print("Error: Time overlap, choose another time.\n")
            log("Overlap schedule failed")
            return

    ap = (date, time, doctor, pid)
    appointments.append(ap)
    save_appointments()
    print(f"Appointment scheduled for {patients[pid]['name']} with Dr.{doctor} on {date} at {time}\n")
    log(f"Appointment scheduled {ap}")

def cancel():
    try:
        pid = int(input("Enter patient ID to cancel appointment: "))
    except ValueError:
        print("Patient ID must be a number.\n")
        return

    for a in appointments:
        if a[3] == pid:
            appointments.remove(a)
            save_appointments()
            print(f"Appointment canceled for {patients[pid]['name']}\n")
            log(f"Appointment canceled {a}")
            return
    print("No appointment found for that ID.\n")

# ------------------- REPORT -------------------
def report():
    diag_group = {}
    for pid, p in patients.items():
        diag_group.setdefault(p["diagnosis"], []).append(pid)
    print("========== Treatment Report ==========")
    for diag, ids in diag_group.items():
        names = [patients[i]['name'] for i in ids]
        print(f"{diag}: {', '.join(names)}")
    print("=====================================\n")

# ------------------- ROLLBACK -------------------
def rollback():
    try:
        with open(AUDIT_PATH, "r", encoding="utf-8") as f:
            lines = f.read().strip().split("\n")
            last = lines[-3:]
    except:
        print("No logs available for rollback.\n")
        return

    for action in reversed(last):
        if "scheduled" in action:
            ap = eval(action.replace("Appointment scheduled ", ""))
            if ap in appointments:
                appointments.remove(ap)
        elif "canceled" in action:
            ap = eval(action.replace("Appointment canceled ", ""))
            appointments.append(ap)
    save_appointments()
    print("Rollback completed.\n")
    log("Rollback executed")

# ------------------- MENU -------------------
def menu():
    while True:
        print("====== Hospital Patient Management System ======")
        print("1. View Patients")
        print("2. Add New Patient")
        print("3. View Appointments")
        print("4. Schedule Appointment")
        print("5. Cancel Appointment")
        print("6. Treatment Report")
        print("7. Backup Records")
        print("8. Rollback Last 3 Actions")
        print("9. Exit")
        choice = input("Enter your choice: ")

        if choice == "1":
            display_patients()
        elif choice == "2":
            add_patient()
        elif choice == "3":
            display_appointments()
        elif choice == "4":
            schedule()
        elif choice == "5":
            cancel()
        elif choice == "6":
            report()
        elif choice == "7":
            backup()
        elif choice == "8":
            rollback()
        elif choice == "9":
            save_patients()
            save_appointments()
            print("Exiting. Patients and appointments saved.")
            break
        else:
            print("Invalid choice. Try again.\n")

# ------------------- MAIN -------------------
load_patients()
load_appointments()
menu()