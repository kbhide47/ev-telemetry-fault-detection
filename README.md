# EV Telemetry Fault Detection System

A Python + SQLite project that simulates real-time electric vehicle telemetry monitoring, detects faults using rule-based logic, logs data to a relational database, and generates structured Field Failure Analysis Reports — modelled on automotive Product Support Engineer (PSE) workflows.

---

## Why I Built This

Electric vehicles used in last-mile logistics generate continuous telemetry data — battery levels, motor temperatures, speed, location. A PSE in the field needs to quickly identify which vehicle has a fault, what caused it, and what action to take.

This project simulates that workflow end-to-end using only Python and SQL — no external libraries required.

---

## Features

- Real-time telemetry simulation across a 3-vehicle fleet
- Rule-based fault detection engine (4 fault types, 2 severity levels)
- Root cause analysis (RCA) mapped to each fault type
- Recommended corrective action per fault
- Normalized SQLite database with 3 relational tables
- Automated Field Failure Analysis Report generation

---

## Tech Stack

| Tool | Usage |
|------|-------|
| Python 3 | Core logic, simulation, report generation |
| SQLite3 | Telemetry and fault logging (built into Python) |
| No external libraries | Runs anywhere Python is installed |

---

## Project Structure

```
ev-telemetry-fault-detection/
│
├── ev_telemetry.py          # Main project file
├── sample_output/
│   └── field_report.txt     # Sample generated report
└── README.md
```

---

## Database Schema

### `vehicles`
| Column | Type | Description |
|--------|------|-------------|
| vehicle_id | TEXT (PK) | Unique vehicle identifier |
| model | TEXT | Vehicle model name |
| fleet_id | TEXT | Fleet group |
| city | TEXT | Operating city |

### `telemetry_log`
| Column | Type | Description |
|--------|------|-------------|
| log_id | INTEGER (PK) | Auto-incremented log ID |
| vehicle_id | TEXT (FK) | References vehicles table |
| timestamp | TEXT | Reading timestamp |
| battery_pct | REAL | Battery percentage |
| motor_temp_c | REAL | Motor temperature in °C |
| speed_kmph | REAL | Vehicle speed in km/h |
| location | TEXT | Current checkpoint/zone |

### `fault_log`
| Column | Type | Description |
|--------|------|-------------|
| fault_id | INTEGER (PK) | Auto-incremented fault ID |
| vehicle_id | TEXT (FK) | References vehicles table |
| timestamp | TEXT | Time of fault detection |
| fault_type | TEXT | Type of fault detected |
| severity | TEXT | CRITICAL or WARNING |
| parameter_value | REAL | Actual observed value |
| threshold_value | REAL | Threshold that was breached |
| probable_cause | TEXT | RCA — likely reason for fault |
| recommended_action | TEXT | Corrective action to take |
| status | TEXT | OPEN / RESOLVED |

---

## Fault Detection Rules

| Fault Type | Parameter | Threshold | Severity |
|------------|-----------|-----------|----------|
| LOW_BATTERY | Battery % | < 15% | CRITICAL |
| BATTERY_DROP | Battery % | < 25% | WARNING |
| MOTOR_OVERHEAT | Motor Temp | > 85°C | CRITICAL |
| OVERSPEED | Speed | > 55 km/h | WARNING |

Each fault includes:
- **Probable Cause** — root cause analysis statement
- **Recommended Action** — corrective step for field engineer or mechanic

---

## Sample Output

```
=================================================================
       EULER MOTORS — FIELD FAILURE ANALYSIS REPORT
=================================================================
  Report Generated : 2026-06-16 05:30:26
  Prepared By      : Kasturi Anant Bhide (PSE Intern)
=================================================================

  SECTION 1 — SUMMARY
  ---------------------------------------------
  Total Telemetry Readings : 20
  Total Faults Detected    : 16
  Critical Faults          : 7
  Affected Vehicles        : 3

  SECTION 2 — VEHICLE-WISE FAULT SUMMARY
  ---------------------------------------------
  Vehicle ID      City         Fleet      Total    Critical
  -------------------------------------------------------
  EUL-MH-002      Pune         FLEET-A    6        3
  EUL-MH-001      Mumbai       FLEET-A    4        2
  EUL-DL-001      Delhi        FLEET-B    6        2

  SECTION 3 — FAULT TYPE BREAKDOWN
  ---------------------------------------------
  Fault Type  : BATTERY_DROP  | Occurrences: 8 | Severity: WARNING
  Fault Type  : LOW_BATTERY   | Occurrences: 5 | Severity: CRITICAL
  Fault Type  : MOTOR_OVERHEAT| Occurrences: 2 | Severity: CRITICAL
  Fault Type  : OVERSPEED     | Occurrences: 1 | Severity: WARNING
```

---

## How to Run

```bash
# Clone the repo
git clone https://github.com/kbhide47/ev-telemetry-fault-detection.git
cd ev-telemetry-fault-detection

# Run the project (no installs needed)
python3 ev_telemetry.py
```

A `.txt` field report is auto-generated in the same folder after each run.

---

## Key Concepts Demonstrated

- **Relational database design** — normalized schema with foreign keys and constraints
- **SQL operations** — INSERT, SELECT, GROUP BY, JOIN, aggregate functions
- **Fault detection logic** — threshold-based rule engine with severity classification
- **Root cause analysis** — structured RCA mapped to each fault type
- **Report generation** — automated text-based field failure reports
- **Modular code design** — separate functions for DB setup, simulation, detection, logging, and reporting

---

## Author

**Kasturi Anant Bhide**
B.E. Electronics & Telecommunication Engineering
Dr. D. Y. Patil Institute of Technology, Pune

[LinkedIn](https://www.linkedin.com/in/kasturi-bhide-78334035a/) • [GitHub](https://github.com/kbhide47) • [LeetCode](https://leetcode.com/u/kasturibhide/)
