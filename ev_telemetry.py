"""
EV Telemetry Fault Detection & Field Report System
Author: Kasturi Anant Bhide
Tech Stack: Python, SQLite (no external libraries)

Simulates real-time vehicle telemetry, detects faults,
logs to SQL database, and generates structured field reports.
"""

import sqlite3
import random
import datetime
import os

DB_FILE = "ev_telemetry.db"

# ─────────────────────────────────────────────
# 1. DATABASE SETUP
# ─────────────────────────────────────────────

def setup_database():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS vehicles (
            vehicle_id   TEXT PRIMARY KEY,
            model        TEXT,
            fleet_id     TEXT,
            city         TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS telemetry_log (
            log_id          INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_id      TEXT,
            timestamp       TEXT,
            battery_pct     REAL,
            motor_temp_c    REAL,
            speed_kmph      REAL,
            location        TEXT,
            FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS fault_log (
            fault_id        INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_id      TEXT,
            timestamp       TEXT,
            fault_type      TEXT,
            severity        TEXT,
            parameter_value REAL,
            threshold_value REAL,
            probable_cause  TEXT,
            recommended_action TEXT,
            status          TEXT DEFAULT 'OPEN'
        )
    """)

    # Seed some vehicles
    vehicles = [
        ("EUL-MH-001", "HiLoad EV", "FLEET-A", "Mumbai"),
        ("EUL-MH-002", "HiLoad EV", "FLEET-A", "Pune"),
        ("EUL-DL-001", "HiLoad EV", "FLEET-B", "Delhi"),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO vehicles VALUES (?,?,?,?)", vehicles
    )

    conn.commit()
    conn.close()
    print("[DB] Database initialized successfully.\n")


# ─────────────────────────────────────────────
# 2. TELEMETRY SIMULATOR
# ─────────────────────────────────────────────

LOCATIONS = [
    "Andheri East", "Kurla Depot", "Thane Hub",
    "Vashi Gate", "Dadar Checkpoint", "Powai Zone"
]

FAULT_RULES = {
    "LOW_BATTERY": {
        "threshold": 15.0,
        "check": lambda v: v < 15.0,
        "severity": "CRITICAL",
        "probable_cause": "Battery not charged before dispatch or excessive load draining charge",
        "recommended_action": "Immediately return vehicle to charging station. Check battery health report and inspect BMS logs."
    },
    "MOTOR_OVERHEAT": {
        "threshold": 85.0,
        "check": lambda v: v > 85.0,
        "severity": "CRITICAL",
        "probable_cause": "Prolonged high-speed operation or motor cooling system failure",
        "recommended_action": "Stop vehicle and allow motor to cool. Inspect cooling fins and thermal sensors. Escalate to R&D if recurring."
    },
    "OVERSPEED": {
        "threshold": 55.0,
        "check": lambda v: v > 55.0,
        "severity": "WARNING",
        "probable_cause": "Driver exceeding speed limit or throttle sensor malfunction",
        "recommended_action": "Issue driver advisory. Check throttle response and speed limiter calibration."
    },
    "BATTERY_DROP": {
        "threshold": 25.0,
        "check": lambda v: v < 25.0,
        "severity": "WARNING",
        "probable_cause": "Battery approaching low charge or higher-than-expected consumption",
        "recommended_action": "Route vehicle to nearest charging point. Monitor discharge rate over next 3 trips."
    },
}


def simulate_telemetry(vehicle_id, inject_fault=None):
    """Generate one telemetry reading. Optionally inject a fault."""
    battery = random.uniform(10, 95)
    motor_temp = random.uniform(30, 75)
    speed = random.uniform(5, 50)

    # Deliberately inject faults for demo
    if inject_fault == "LOW_BATTERY":
        battery = random.uniform(5, 14)
    elif inject_fault == "MOTOR_OVERHEAT":
        motor_temp = random.uniform(86, 105)
    elif inject_fault == "OVERSPEED":
        speed = random.uniform(56, 70)

    return {
        "vehicle_id": vehicle_id,
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "battery_pct": round(battery, 2),
        "motor_temp_c": round(motor_temp, 2),
        "speed_kmph": round(speed, 2),
        "location": random.choice(LOCATIONS),
    }


# ─────────────────────────────────────────────
# 3. FAULT DETECTION ENGINE
# ─────────────────────────────────────────────

def detect_faults(reading):
    """Check a telemetry reading against all fault rules."""
    faults = []

    checks = {
        "LOW_BATTERY":    reading["battery_pct"],
        "BATTERY_DROP":   reading["battery_pct"],
        "MOTOR_OVERHEAT": reading["motor_temp_c"],
        "OVERSPEED":      reading["speed_kmph"],
    }

    for fault_type, value in checks.items():
        rule = FAULT_RULES[fault_type]
        if rule["check"](value):
            faults.append({
                "vehicle_id":        reading["vehicle_id"],
                "timestamp":         reading["timestamp"],
                "fault_type":        fault_type,
                "severity":          rule["severity"],
                "parameter_value":   value,
                "threshold_value":   rule["threshold"],
                "probable_cause":    rule["probable_cause"],
                "recommended_action": rule["recommended_action"],
            })

    return faults


# ─────────────────────────────────────────────
# 4. DATABASE WRITE OPERATIONS
# ─────────────────────────────────────────────

def log_telemetry(reading):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO telemetry_log
        (vehicle_id, timestamp, battery_pct, motor_temp_c, speed_kmph, location)
        VALUES (:vehicle_id, :timestamp, :battery_pct, :motor_temp_c, :speed_kmph, :location)
    """, reading)
    conn.commit()
    conn.close()


def log_fault(fault):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO fault_log
        (vehicle_id, timestamp, fault_type, severity, parameter_value,
         threshold_value, probable_cause, recommended_action)
        VALUES (:vehicle_id, :timestamp, :fault_type, :severity, :parameter_value,
                :threshold_value, :probable_cause, :recommended_action)
    """, fault)
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
# 5. REPORT GENERATOR
# ─────────────────────────────────────────────

def generate_report():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    report_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    report_filename = f"field_failure_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

    lines = []
    lines.append("=" * 65)
    lines.append("       EULER MOTORS — FIELD FAILURE ANALYSIS REPORT")
    lines.append("=" * 65)
    lines.append(f"  Report Generated : {report_date}")
    lines.append(f"  Prepared By      : Kasturi Anant Bhide (PSE Intern)")
    lines.append("=" * 65)

    # ── Summary stats ──
    cur.execute("SELECT COUNT(*) FROM telemetry_log")
    total_readings = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM fault_log")
    total_faults = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM fault_log WHERE severity='CRITICAL'")
    critical_faults = cur.fetchone()[0]

    cur.execute("SELECT COUNT(DISTINCT vehicle_id) FROM fault_log")
    affected_vehicles = cur.fetchone()[0]

    lines.append("\n  SECTION 1 — SUMMARY")
    lines.append("  " + "-" * 45)
    lines.append(f"  Total Telemetry Readings : {total_readings}")
    lines.append(f"  Total Faults Detected    : {total_faults}")
    lines.append(f"  Critical Faults          : {critical_faults}")
    lines.append(f"  Affected Vehicles        : {affected_vehicles}")

    # ── Per-vehicle summary ──
    lines.append("\n  SECTION 2 — VEHICLE-WISE FAULT SUMMARY")
    lines.append("  " + "-" * 45)

    cur.execute("""
        SELECT f.vehicle_id, v.city, v.fleet_id,
               COUNT(*) as total,
               SUM(CASE WHEN f.severity='CRITICAL' THEN 1 ELSE 0 END) as critical
        FROM fault_log f
        JOIN vehicles v ON f.vehicle_id = v.vehicle_id
        GROUP BY f.vehicle_id
        ORDER BY critical DESC
    """)
    vehicle_rows = cur.fetchall()

    if vehicle_rows:
        lines.append(f"  {'Vehicle ID':<15} {'City':<12} {'Fleet':<10} {'Total':<8} {'Critical'}")
        lines.append("  " + "-" * 55)
        for row in vehicle_rows:
            lines.append(f"  {row[0]:<15} {row[1]:<12} {row[2]:<10} {row[3]:<8} {row[4]}")
    else:
        lines.append("  No faults recorded.")

    # ── Fault breakdown ──
    lines.append("\n  SECTION 3 — FAULT TYPE BREAKDOWN")
    lines.append("  " + "-" * 45)

    cur.execute("""
        SELECT fault_type, severity, COUNT(*) as count,
               ROUND(AVG(parameter_value), 2) as avg_val,
               ROUND(MAX(parameter_value), 2) as max_val
        FROM fault_log
        GROUP BY fault_type
        ORDER BY count DESC
    """)
    fault_rows = cur.fetchall()

    for row in fault_rows:
        lines.append(f"\n  Fault Type  : {row[0]}")
        lines.append(f"  Severity    : {row[1]}")
        lines.append(f"  Occurrences : {row[2]}")
        lines.append(f"  Avg Value   : {row[3]}  |  Max Value : {row[4]}")

    # ── Detailed fault log ──
    lines.append("\n\n  SECTION 4 — DETAILED FAULT LOG (Latest 10)")
    lines.append("  " + "-" * 45)

    cur.execute("""
        SELECT fault_id, vehicle_id, timestamp, fault_type, severity,
               parameter_value, threshold_value, probable_cause, recommended_action
        FROM fault_log
        ORDER BY fault_id DESC
        LIMIT 10
    """)
    detail_rows = cur.fetchall()

    for row in detail_rows:
        lines.append(f"\n  ── Fault #{row[0]} ──────────────────────────────────")
        lines.append(f"  Vehicle         : {row[1]}")
        lines.append(f"  Timestamp       : {row[2]}")
        lines.append(f"  Fault Type      : {row[3]}  [{row[4]}]")
        lines.append(f"  Observed Value  : {row[5]}  (Threshold: {row[6]})")
        lines.append(f"  Probable Cause  : {row[7]}")
        lines.append(f"  Recommended Action: {row[8]}")

    lines.append("\n" + "=" * 65)
    lines.append("  END OF REPORT")
    lines.append("=" * 65)

    conn.close()

    report_text = "\n".join(lines)
    with open(report_filename, "w") as f:
        f.write(report_text)

    print(report_text)
    print(f"\n[REPORT] Saved to: {report_filename}")
    return report_filename


# ─────────────────────────────────────────────
# 6. MAIN — SIMULATE A SESSION
# ─────────────────────────────────────────────

def run_simulation():
    vehicles = ["EUL-MH-001", "EUL-MH-002", "EUL-DL-001"]

    # Inject specific faults for realistic demo
    fault_schedule = {
        3:  ("EUL-MH-001", "LOW_BATTERY"),
        7:  ("EUL-MH-002", "MOTOR_OVERHEAT"),
        11: ("EUL-DL-001", "OVERSPEED"),
        15: ("EUL-MH-001", "MOTOR_OVERHEAT"),
        18: ("EUL-MH-002", "LOW_BATTERY"),
    }

    print("=" * 55)
    print("   EV TELEMETRY FAULT DETECTION SYSTEM")
    print("   Euler Motors — Field Simulation")
    print("=" * 55)
    print(f"   Simulating {20} telemetry readings...\n")

    for i in range(1, 21):
        if i in fault_schedule:
            vid, fault = fault_schedule[i]
            reading = simulate_telemetry(vid, inject_fault=fault)
        else:
            vid = random.choice(vehicles)
            reading = simulate_telemetry(vid)

        log_telemetry(reading)
        faults = detect_faults(reading)

        status = "OK"
        if faults:
            for fault in faults:
                log_fault(fault)
            status = f"⚠  {', '.join(f['fault_type'] for f in faults)}"

        print(
            f"  [{i:02d}] {reading['vehicle_id']} | "
            f"Bat:{reading['battery_pct']:5.1f}% | "
            f"Temp:{reading['motor_temp_c']:5.1f}°C | "
            f"Speed:{reading['speed_kmph']:4.1f}km/h | "
            f"{reading['location']:<20} | {status}"
        )

    print("\n[SIM] Simulation complete. Generating field report...\n")


if __name__ == "__main__":
    # Clean slate for demo
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)

    setup_database()
    run_simulation()
    generate_report()
