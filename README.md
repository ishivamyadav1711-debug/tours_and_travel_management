# 🌍 Tour & Travel Management System

A **complete, production-quality Python desktop application** for travel agencies, demonstrating all core OOP concepts, Tkinter GUI, SQLite3 database integration, file handling, and advanced Python features.

---

## 📸 Features at a Glance

| Module | Capabilities |
|--------|-------------|
| **Dashboard** | Live stats, recent bookings, quick actions |
| **Customer Management** | CRUD, search, booking history viewer |
| **Tour Packages** | CRUD, fare calculator, category filter, seasonal offers |
| **Bookings** | Create, confirm, cancel, complete, status filter |
| **Hotel Management** | CRUD, star ratings, room availability |
| **Transportation** | Flights, trains, buses, cabs — with seat tracking |
| **Payments** | Process, refund, invoice generation, live preview |
| **Schedules** | Itinerary CRUD, guide tracking, status updates |
| **Reports** | 5 CSV exports (Booking, Revenue, Customer, Package, Cancellation) |
| **Settings** | JSON backup/restore, DB stats, system info |

---

## 🚀 Quick Start

### Requirements
- Python 3.12+
- No external packages needed (stdlib only: `tkinter`, `sqlite3`, `json`, `csv`, `uuid`, `abc`)

### Run

```bash
cd python_project
python main.py
```

The application will:
1. Auto-create `travel_management.db` with schema
2. Seed 8 customers, 8 packages, 8 hotels, 8 transports, 8 bookings, 8 payments, 3 schedules
3. Print OOP concept demonstration in the console
4. Launch the full Tkinter GUI

---

## 📁 Project Structure

```
python_project/
├── main.py                         # Entry point + OOP demo
├── travel_management.db            # SQLite3 database (auto-created)
├── README.md
│
├── database/
│   ├── __init__.py
│   └── db_manager.py               # DatabaseManager (singleton, all CRUD)
│
├── models/                         # OOP domain classes
│   ├── __init__.py
│   ├── person.py                   # Abstract base class (ABC)
│   ├── customer.py                 # Inherits Person
│   ├── travel_agent.py             # Inherits Person (polymorphism)
│   ├── tour_package.py             # Static methods (discount, tax, fare)
│   ├── hotel.py                    # Hotel with availability tracking
│   ├── transport.py                # Transport with seat management
│   ├── booking.py                  # Booking lifecycle
│   ├── payment.py                  # Payment with encapsulation + invoice
│   ├── schedule.py                 # TravelSchedule
│   └── travel_system.py            # Composition root (singleton)
│
├── services/                       # Business logic layer (MVC Controller)
│   ├── __init__.py
│   ├── customer_service.py
│   ├── package_service.py
│   ├── booking_service.py
│   ├── hotel_service.py
│   ├── transport_service.py
│   ├── payment_service.py
│   └── schedule_service.py
│
├── gui/                            # Tkinter GUI (MVC View)
│   ├── __init__.py
│   ├── app.py                      # Main window + sidebar
│   ├── widgets.py                  # Shared reusable widgets
│   ├── dashboard_frame.py
│   ├── customer_frame.py
│   ├── package_frame.py
│   ├── booking_frame.py
│   ├── hotel_frame.py
│   ├── transport_frame.py
│   ├── payment_frame.py
│   ├── schedule_frame.py
│   ├── reports_frame.py
│   └── settings_frame.py
│
├── reports/
│   ├── __init__.py
│   ├── report_generator.py         # CSV generator (uses Python generators)
│   └── exports/                    # Generated CSV files land here
│
├── backups/                        # JSON backup files land here
│   └── __init__.py
│
├── utils/
│   ├── __init__.py
│   ├── decorators.py               # @log_action decorator
│   ├── helpers.py                  # Lambda, generators, recursion, list comprehension
│   ├── validators.py               # Input validation
│   └── file_handler.py             # JSON backup / restore
│
├── logs/                           # Auto-created: travel_system.log
└── assets/
    └── __init__.py
```

---

## 🎓 OOP Concepts Demonstrated

| Concept | Location |
|---------|----------|
| **Abstraction** (ABC) | `models/person.py` — `Person` with `@abstractmethod` |
| **Inheritance** | `models/customer.py`, `models/travel_agent.py` |
| **Encapsulation** | Private `__loyalty_points`, `__payment_id`, etc. with properties |
| **Polymorphism** | `display_details()` differs in `Customer` vs `TravelAgent` |
| **Composition** | `TravelManagementSystem` composes DatabaseManager + all services |
| **Class Methods** | `Customer.get_total_customers()`, `TravelAgent.get_total_agents()` |
| **Static Methods** | `TourPackage.calculate_total_fare()`, `calculate_discount()`, `calculate_tax()` |
| **Magic Methods** | `__str__`, `__repr__`, `__lt__`, `__eq__`, `__hash__` on all models |
| **Decorators** | `@log_action("Booking Confirmation")` in all service methods |
| **Generators** | `Helpers.generate_report_records()` for streaming CSV data |
| **Lambda Functions** | Sort helpers in `Helpers` class |
| **Recursion** | `Helpers.recursive_search()` |
| **List Comprehension** | `Helpers.filter_available_packages()` |

---

## 🗄️ Database Schema

| Table | Key Fields |
|-------|-----------|
| `customers` | customer_id, name, email, mobile_number, passport_no, nationality |
| `packages` | package_id, package_name, destination, price, duration_days, seasonal_offer |
| `hotels` | hotel_id, hotel_name, location, star_rating, price_per_night, available_rooms |
| `transports` | transport_id, transport_type, operator, route_from, route_to, price |
| `bookings` | booking_id, customer_id (FK), package_id (FK), hotel_id (FK), status |
| `payments` | payment_id, booking_id (FK), amount, tax_amount, net_amount, payment_method |
| `schedules` | schedule_id, booking_id (FK), itinerary_title, departure_date, guide_name |

---

## 🎨 UI Theme

| Element | Color |
|---------|-------|
| Background | `#121212` |
| Sidebar | `#1E1E1E` |
| Cards | `#252525` |
| Primary Accent | `#00C896` |
| Text | `#FFFFFF` |
| Secondary Text | `#BDBDBD` |

---

## 📊 Reports (CSV Export)

All reports are saved to `reports/exports/` with timestamped filenames.

1. **Booking Report** — All bookings with customer, package, status
2. **Revenue Report** — Payments with tax/discount breakdown
3. **Customer Report** — Customers sorted by booking count + spending
4. **Package Popularity Report** — Packages sorted by booking count
5. **Cancellation Report** — Cancelled bookings with refund info

---

## 💾 Backup & Restore

- **Full Backup**: Exports all 7 tables to a single JSON file in `backups/`
- **Import Backup**: Restores from JSON without overwriting existing records
- **Auto Backup**: Triggered manually from Settings page

---

## 🏗️ Architecture

```
MVC Pattern:
  Model   → models/          (OOP domain classes)
  View    → gui/             (Tkinter frames)
  Controller → services/     (business logic)
  
  Database → database/       (DatabaseManager)
  Utils    → utils/          (decorators, validators, helpers, file handler)
  Reports  → reports/        (CSV generator)
```
