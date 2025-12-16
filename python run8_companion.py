import json
import os
from collections import defaultdict
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QLabel,
    QLineEdit, QMessageBox, QStackedWidget, QHBoxLayout, QCheckBox,
    QComboBox, QSpinBox, QDialog, QDialogButtonBox, QFormLayout,
    QTreeWidget, QTreeWidgetItem, QTextEdit, QTextBrowser, QScrollArea,
    QGroupBox, QInputDialog
)
from PyQt6.QtCore import Qt, QTimer, QDateTime
import sys
import re
import datetime


USERS_FILE = 'users.json'
SAVED_LOGIN_FILE = 'saved_login.json'
MANIFESTS_FILE = 'manifests.json'
TRIPS_FILE = 'trips.json'
MAINT_LOGS_FILE = 'maintenance_logs.json'


def load_users():
    if not os.path.exists(USERS_FILE):
        return []
    with open(USERS_FILE, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=4)


def load_saved_login():
    if not os.path.exists(SAVED_LOGIN_FILE):
        return None
    try:
        with open(SAVED_LOGIN_FILE, 'r') as f:
            return json.load(f)
    except Exception:
        return None


def save_login(engineer_id, pin):
    with open(SAVED_LOGIN_FILE, 'w') as f:
        json.dump({'engineer_id': engineer_id, 'pin': pin}, f)


def clear_saved_login():
    if os.path.exists(SAVED_LOGIN_FILE):
        os.remove(SAVED_LOGIN_FILE)


def load_manifests():
    if not os.path.exists(MANIFESTS_FILE):
        return {}
    with open(MANIFESTS_FILE, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def save_manifests(manifests):
    with open(MANIFESTS_FILE, 'w') as f:
        json.dump(manifests, f, indent=4)


def load_trips():
    if not os.path.exists(TRIPS_FILE):
        return []
    with open(TRIPS_FILE, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def save_trips(trips):
    with open(TRIPS_FILE, 'w') as f:
        json.dump(trips, f, indent=4)


def load_maintenance_logs():
    if not os.path.exists(MAINT_LOGS_FILE):
        return {}
    with open(MAINT_LOGS_FILE, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def save_maintenance_logs(logs):
    with open(MAINT_LOGS_FILE, 'w') as f:
        json.dump(logs, f, indent=4)


class MaintenanceLogViewerDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("View Maintenance Log")
        self.init_ui()

    def init_ui(self):
        self.layout = QVBoxLayout()

        form_layout = QFormLayout()
        self.unit_input = QLineEdit()
        self.unit_input.setPlaceholderText("Enter Unit ID")
        form_layout.addRow("Unit ID:", self.unit_input)

        self.layout.addLayout(form_layout)

        btn_layout = QHBoxLayout()
        self.load_btn = QPushButton("Load Log")
        self.load_btn.clicked.connect(self.load_log)
        btn_layout.addWidget(self.load_btn)

        self.close_btn = QPushButton("Close")
        self.close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self.close_btn)

        self.layout.addLayout(btn_layout)

        self.log_browser = QTextBrowser()
        self.layout.addWidget(self.log_browser)

        self.setLayout(self.layout)

    def load_log(self):
        unit_id = self.unit_input.text().strip()
        if not unit_id:
            QMessageBox.warning(self, "Input Error", "Please enter a Unit ID.")
            return

        logs = load_maintenance_logs()

        if unit_id not in logs or not logs[unit_id]:
            self.log_browser.setText(f"No maintenance log entries found for unit {unit_id}.")
            return

        unit_logs = logs.get(unit_id, [])
        if not isinstance(unit_logs, list):
            text = f"Current Issues for unit {unit_id}:\n- " + "\n- ".join(unit_logs)
            self.log_browser.setText(text)
            return

        sorted_logs = sorted(unit_logs, key=lambda x: x.get('date', ''), reverse=True)

        lines = [f"Maintenance Log for Unit {unit_id}:\n"]
        for entry in sorted_logs:
            date_str = entry.get('date', 'Unknown Date')
            issues = entry.get('issues', [])
            if issues:
                lines.append(f"Date: {date_str}")
                for issue in issues:
                    lines.append(f"  - {issue}")
            else:
                lines.append(f"Date: {date_str} - No issues reported.")
            lines.append("")

        self.log_browser.setText("\n".join(lines))


class CustomerCarDialog(QDialog):
    def __init__(self, parent=None, car=None):
        super().__init__(parent)
        self.setWindowTitle("Car Details")
        self.car = car or {}

        self.layout = QFormLayout(self)

        self.freight_input = QLineEdit()
        self.freight_input.setPlaceholderText("Freight Car Type")
        if 'freight' in self.car:
            self.freight_input.setText(self.car['freight'])
        self.layout.addRow("Freight Car Type:", self.freight_input)

        self.load_status = QComboBox()
        self.load_status.addItems(["Loaded", "Empty"])
        if 'load_status' in self.car:
            index = 0 if self.car['load_status'] == "Loaded" else 1
            self.load_status.setCurrentIndex(index)
        self.layout.addRow("Load Status:", self.load_status)

        self.qty_input = QSpinBox()
        self.qty_input.setMinimum(1)
        self.qty_input.setMaximum(10000)
        if 'qty' in self.car:
            self.qty_input.setValue(self.car['qty'])
        else:
            self.qty_input.setValue(1)
        self.layout.addRow("Number of Cars:", self.qty_input)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        self.layout.addWidget(buttons)

    def accept(self):
        freight = self.freight_input.text().strip()
        if not freight:
            QMessageBox.warning(self, "Validation Error", "Freight Car Type cannot be empty.")
            return
        qty = self.qty_input.value()
        load_status = self.load_status.currentText()

        self.car = {
            'freight': freight,
            'load_status': load_status,
            'qty': qty
        }
        super().accept()


class CustomerDialog(QDialog):
    def __init__(self, parent=None, customer=None):
        super().__init__(parent)
        self.setWindowTitle("Customer Details")
        self.customer = customer or {}
        self.cars = self.customer.get('cars', [])

        self.layout = QVBoxLayout(self)

        form_layout = QFormLayout()
        self.tag_input = QLineEdit()
        self.tag_input.setMaxLength(3)
        self.tag_input.setPlaceholderText("3 uppercase letters")
        if 'tag' in self.customer:
            self.tag_input.setText(self.customer['tag'])
        form_layout.addRow("Customer TAG:", self.tag_input)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Customer Name")
        if 'name' in self.customer:
            self.name_input.setText(self.customer['name'])
        form_layout.addRow("Customer Name:", self.name_input)

        self.layout.addLayout(form_layout)

        self.cars_list = QTreeWidget()
        self.cars_list.setHeaderLabels(["Freight Car Type", "Load Status", "Qty"])
        self.layout.addWidget(QLabel("Freight Cars:"))
        self.layout.addWidget(self.cars_list)

        btn_layout = QHBoxLayout()
        self.add_car_btn = QPushButton("Add Car")
        self.add_car_btn.clicked.connect(self.add_car)
        btn_layout.addWidget(self.add_car_btn)

        self.edit_car_btn = QPushButton("Edit Car")
        self.edit_car_btn.clicked.connect(self.edit_car)
        self.edit_car_btn.setEnabled(False)
        btn_layout.addWidget(self.edit_car_btn)

        self.remove_car_btn = QPushButton("Remove Car")
        self.remove_car_btn.clicked.connect(self.remove_car)
        self.remove_car_btn.setEnabled(False)
        btn_layout.addWidget(self.remove_car_btn)

        self.layout.addLayout(btn_layout)

        self.cars_list.itemSelectionChanged.connect(self.update_car_buttons_state)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        self.layout.addWidget(buttons)

        self.load_cars()

    def load_cars(self):
        self.cars_list.clear()
        for car in self.cars:
            item = QTreeWidgetItem([car['freight'], car['load_status'], str(car['qty'])])
            item.setData(0, Qt.ItemDataRole.UserRole, car)
            self.cars_list.addTopLevelItem(item)

    def add_car(self):
        dlg = CustomerCarDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            car = dlg.car
            item = QTreeWidgetItem([car['freight'], car['load_status'], str(car['qty'])])
            item.setData(0, Qt.ItemDataRole.UserRole, car)
            self.cars.append(car)
            self.cars_list.addTopLevelItem(item)

    def edit_car(self):
        selected = self.cars_list.currentItem()
        if not selected:
            return
        car = selected.data(0, Qt.ItemDataRole.UserRole)
        dlg = CustomerCarDialog(self, car)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            updated_car = dlg.car
            idx = self.cars_list.indexOfTopLevelItem(selected)
            self.cars[idx] = updated_car
            selected.setText(0, updated_car['freight'])
            selected.setText(1, updated_car['load_status'])
            selected.setText(2, str(updated_car['qty']))
            selected.setData(0, Qt.ItemDataRole.UserRole, updated_car)

    def remove_car(self):
        selected = self.cars_list.currentItem()
        if not selected:
            return
        idx = self.cars_list.indexOfTopLevelItem(selected)
        if idx >= 0:
            self.cars_list.takeTopLevelItem(idx)
            del self.cars[idx]

    def update_car_buttons_state(self):
        has_selection = self.cars_list.currentItem() is not None
        self.edit_car_btn.setEnabled(has_selection)
        self.remove_car_btn.setEnabled(has_selection)

    def accept(self):
        tag = self.tag_input.text().strip().upper()
        if not re.fullmatch(r'[A-Z]{3}', tag):
            QMessageBox.warning(self, "Validation Error", "Customer TAG must be exactly 3 uppercase letters.")
            return
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Validation Error", "Customer Name cannot be empty.")
            return
        if not self.cars:
            QMessageBox.warning(self, "Validation Error", "Add at least one freight car entry.")
            return

        cars = []
        for i in range(self.cars_list.topLevelItemCount()):
            item = self.cars_list.topLevelItem(i)
            car = {
                'freight': item.text(0),
                'load_status': item.text(1),
                'qty': int(item.text(2))
            }
            cars.append(car)

        self.customer = {
            'tag': tag,
            'name': name,
            'cars': cars
        }
        super().accept()


class PreTripInspectionBaseWidget(QDialog):
    def __init__(self, unit_number, title, inspection_items, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"{title} for Unit {unit_number}")
        self.unit_number = unit_number
        self.inspection_items = inspection_items
        self.init_ui()

    def init_ui(self):
        self.layout = QVBoxLayout()

        self.info_label = QLabel(
            "Perform inspection of the following items.\n"
            "Check any item with a defect and enter details."
        )
        self.layout.addWidget(self.info_label)

        self.issue_checkboxes = []
        self.issue_details = {}

        self.issues_group = QGroupBox("Inspection Items:")
        issues_layout = QVBoxLayout()

        for issue in self.inspection_items:
            cb = QCheckBox(issue)
            cb.stateChanged.connect(self.issue_checkbox_changed)
            self.issue_checkboxes.append(cb)
            issues_layout.addWidget(cb)

            details = QTextEdit()
            details.setPlaceholderText(f"Enter details for '{issue}' if defect found")
            details.setEnabled(False)
            details.setFixedHeight(60)
            self.issue_details[issue] = details
            issues_layout.addWidget(details)

        self.issues_group.setLayout(issues_layout)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.issues_group)
        self.layout.addWidget(scroll)

        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btn_box.accepted.connect(self.accept)
        btn_box.rejected.connect(self.reject)
        self.layout.addWidget(btn_box)

        self.setLayout(self.layout)

    def issue_checkbox_changed(self, state):
        sender = self.sender()
        issue_text = sender.text()
        enabled = sender.isChecked()
        self.issue_details[issue_text].setEnabled(enabled)
        if not enabled:
            self.issue_details[issue_text].clear()

    def accept(self):
        issues_found = []
        for cb in self.issue_checkboxes:
            if cb.isChecked():
                detail = self.issue_details[cb.text()].toPlainText().strip()
                if not detail:
                    QMessageBox.warning(self, "Missing Details", f"Please enter details for: {cb.text()}")
                    return
                issues_found.append(f"{cb.text()}: {detail}")

        logs = load_maintenance_logs()
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

        entry = {
            'date': now_str,
            'issues': issues_found
        }

        unit_log = logs.get(self.unit_number, [])
        if not isinstance(unit_log, list):
            unit_log = []

        unit_log.append(entry)
        logs[self.unit_number] = unit_log
        save_maintenance_logs(logs)

        super().accept()


class PreTripExteriorInspectionWidget(PreTripInspectionBaseWidget):
    def __init__(self, unit_number, parent=None):
        items = [
            "Train makeup",
            "Presence of restrictive operating tags",
            "Coupler assembly and draft gear",
            "Pilot/snow plow",
            "Track brake",
            "Parking brake/handbrake",
            "Headlights",
            "Taillights",
            "Brake lights",
            "Marker lights",
            "Equipment provided for the disadvantaged",
            "Directional turn signals",
            "Sander",
            "Trucks/bogies and equipment",
            "Wheels and wheel bearings (visible parts)",
            "Friction brake components (visible parts)",
            "Steps, stairs, threshold plates and anti-climbers",
            "Handholds",
            "Windows and window gaskets and seals",
            "Exterior emergency signage",
            "Status of exterior emergency indicators",
            "Electrical cables, jumpers and connectors",
            "Pantographs, current collectors or fuel level",
            "Buffers, springs, chains, and/or diaphragms between cars",
            "Automatic train control, operation and protection components",
            "Transponders",
            "Trip switches or trip cocks",
            "Air suspension system levelers",
            "Brake cutouts",
            "Hanging equipment/components",
            "Carbody damage, dragging equipment or fouling debris"
        ]
        super().__init__(unit_number, "Vehicle Pre-Departure Exterior Inspection", items, parent)


class PreTripInteriorInspectionWidget(PreTripInspectionBaseWidget):
    def __init__(self, unit_number, parent=None):
        items = [
            "Floors, passages and aisle ways",
            "Interior lighting",
            "Emergency lighting",
            "Emergency tools and equipment",
            "Emergency signs/decals",
            "Emergency window exits",
            "Emergency brake handles",
            "Seats",
            "Luggage racks",
            "ADA equipment",
            "Heating, ventilation and air conditioning",
            "Side passenger and emergency doors",
            "Circuit breakers",
            "All doors locked per RTS policy"
        ]
        super().__init__(unit_number, "Vehicle Pre-Departure Interior Inspection", items, parent)


class BrakeSystemInspectionWidget(PreTripInspectionBaseWidget):
    def __init__(self, unit_number, parent=None):
        items = [
            "Deadman or alerter feature",
            "Train operator’s emergency brake application actuation device",
            "Friction brake apply and release, normal function and indications",
            "Low-speed brake application"
        ]
        super().__init__(unit_number, "Brake System Functional Check", items, parent)


class TripWidget(QWidget):
    def __init__(self, back_to_dashboard, manifest, train_symbol):
        super().__init__()
        self.back_to_dashboard = back_to_dashboard
        self.manifest = manifest
        self.train_symbol = train_symbol

        self.current_index = -1
        self.times = {
            'departure_yard': {'location': '', 'departure_time': '', 'notes': ''},
            'customers': [],
            'final_stop': {'location': '', 'arrival_time': '', 'departure_time': '', 'notes': ''}
        }
        for _ in self.manifest:
            self.times['customers'].append({'arrival_time': '', 'departure_time': '', 'notes': ''})

        self.init_ui()

    def init_ui(self):
        self.layout = QVBoxLayout()

        self.title_label = QLabel(f"Trip for Train Symbol: {self.train_symbol}")
        self.layout.addWidget(self.title_label)

        self.info_label = QLabel("")
        self.layout.addWidget(self.info_label)

        self.location_label = QLabel("Location:")
        self.layout.addWidget(self.location_label)
        self.location_input = QLineEdit()
        self.layout.addWidget(self.location_input)

        self.arrival_label = QLabel("Arrival Time (optional for departure yard):")
        self.layout.addWidget(self.arrival_label)
        self.arrival_input = QLineEdit()
        self.arrival_input.setPlaceholderText("YYYY-MM-DD HH:MM (24h)")
        self.layout.addWidget(self.arrival_input)

        self.departure_label = QLabel("Departure Time:")
        self.layout.addWidget(self.departure_label)
        self.departure_input = QLineEdit()
        self.departure_input.setPlaceholderText("YYYY-MM-DD HH:MM (24h)")
        self.layout.addWidget(self.departure_input)

        self.notes_label = QLabel("Maint-Issues/Notes:")
        self.layout.addWidget(self.notes_label)
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Enter any maintenance issues or notes here (optional).")
        self.layout.addWidget(self.notes_input)

        btn_layout = QHBoxLayout()
        self.prev_btn = QPushButton("Previous")
        self.prev_btn.clicked.connect(self.prev_step)
        btn_layout.addWidget(self.prev_btn)

        self.next_btn = QPushButton("Next")
        self.next_btn.clicked.connect(self.next_step)
        btn_layout.addWidget(self.next_btn)

        self.finish_btn = QPushButton("Finish Trip")
        self.finish_btn.clicked.connect(self.finish_trip)
        btn_layout.addWidget(self.finish_btn)
        self.finish_btn.setEnabled(False)

        self.layout.addLayout(btn_layout)

        self.back_btn = QPushButton("Cancel and Return to Dashboard")
        self.back_btn.clicked.connect(self.cancel_trip)
        self.layout.addWidget(self.back_btn)

        self.setLayout(self.layout)

        self.reset_times()
        self.update_ui()

    def reset_times(self):
        self.times['departure_yard'].update({'location': '', 'departure_time': '', 'notes': ''})
        self.times['final_stop'].update({'location': '', 'arrival_time': '', 'departure_time': '', 'notes': ''})
        for cust in self.times['customers']:
            cust.update({'arrival_time': '', 'departure_time': '', 'notes': ''})

    def update_ui(self):
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

        if self.current_index == -1:
            self.info_label.setText("Enter departure yard location. Departure time is set automatically.")
            self.location_label.setText("Departure Yard:")
            self.location_input.setText(self.times['departure_yard']['location'])
            self.location_input.setReadOnly(False)
            self.arrival_label.hide()
            self.arrival_input.hide()
            self.departure_label.show()
            self.departure_input.show()
            self.departure_input.setReadOnly(True)

            if not self.times['departure_yard']['departure_time']:
                self.times['departure_yard']['departure_time'] = now_str
            self.departure_input.setText(self.times['departure_yard']['departure_time'])

            self.notes_label.show()
            self.notes_input.show()
            self.notes_input.setPlainText(self.times['departure_yard'].get('notes', ''))

            self.prev_btn.setEnabled(False)
            self.next_btn.setEnabled(True)
            self.finish_btn.setEnabled(False)

        elif 0 <= self.current_index < len(self.manifest):
            cust = self.manifest[self.current_index]
            self.info_label.setText(f"Customer {self.current_index + 1} of {len(self.manifest)}: {cust['tag']} - {cust['name']}")
            self.location_label.setText("Customer Location (read-only):")
            self.location_input.setText(f"{cust['tag']} - {cust['name']}")
            self.location_input.setReadOnly(True)
            self.arrival_label.show()
            self.arrival_input.show()
            self.departure_label.show()
            self.departure_input.show()
            self.departure_input.setReadOnly(False)

            cust_times = self.times['customers'][self.current_index]

            if not cust_times.get('arrival_time'):
                cust_times['arrival_time'] = now_str
            if not cust_times.get('departure_time'):
                cust_times['departure_time'] = now_str

            self.arrival_input.setText(cust_times.get('arrival_time', ''))
            self.departure_input.setText(cust_times.get('departure_time', ''))

            self.notes_label.show()
            self.notes_input.show()
            self.notes_input.setPlainText(cust_times.get('notes', ''))

            self.prev_btn.setEnabled(True)
            self.next_btn.setEnabled(True)
            self.finish_btn.setEnabled(False)

        else:
            self.info_label.setText("Final Stop: Enter location, arrival and departure times.")
            self.location_label.setText("Final Stop Location:")
            self.location_input.setReadOnly(False)
            self.location_input.setText(self.times['final_stop'].get('location', ''))
            self.arrival_label.show()
            self.arrival_input.show()
            self.departure_label.show()
            self.departure_input.show()
            self.departure_input.setReadOnly(False)

            final = self.times['final_stop']

            if not final.get('arrival_time'):
                final['arrival_time'] = now_str
            if not final.get('departure_time'):
                final['departure_time'] = now_str

            self.arrival_input.setText(final.get('arrival_time', ''))
            self.departure_input.setText(final.get('departure_time', ''))

            self.notes_label.show()
            self.notes_input.show()
            self.notes_input.setPlainText(final.get('notes', ''))

            self.prev_btn.setEnabled(True)
            self.next_btn.setEnabled(False)
            self.finish_btn.setEnabled(True)

    def save_current_times(self):
        loc = self.location_input.text().strip()
        arr = self.arrival_input.text().strip()
        dep = self.departure_input.text().strip()
        notes = self.notes_input.toPlainText().strip()

        def valid_time(t):
            if not t:
                return False
            try:
                datetime.datetime.strptime(t, "%Y-%m-%d %H:%M")
                return True
            except ValueError:
                return False

        if self.current_index == -1:
            if not loc:
                QMessageBox.warning(self, "Input Error", "Departure yard location is required.")
                return False
            if not valid_time(dep):
                QMessageBox.warning(self, "Input Error", "Departure time must be in YYYY-MM-DD HH:MM format.")
                return False
            self.times['departure_yard']['location'] = loc
            self.times['departure_yard']['departure_time'] = dep
            self.times['departure_yard']['notes'] = notes
        elif 0 <= self.current_index < len(self.manifest):
            if arr and not valid_time(arr):
                QMessageBox.warning(self, "Input Error", "Arrival time must be in YYYY-MM-DD HH:MM format or left blank.")
                return False
            if not valid_time(dep):
                QMessageBox.warning(self, "Input Error", "Departure time must be in YYYY-MM-DD HH:MM format.")
                return False
            cust_times = self.times['customers'][self.current_index]
            cust_times['arrival_time'] = arr
            cust_times['departure_time'] = dep
            cust_times['notes'] = notes
        else:
            if not loc:
                QMessageBox.warning(self, "Input Error", "Final stop location is required.")
                return False
            if not valid_time(arr):
                QMessageBox.warning(self, "Input Error", "Arrival time must be in YYYY-MM-DD HH:MM format.")
                return False
            if not valid_time(dep):
                QMessageBox.warning(self, "Input Error", "Departure time must be in YYYY-MM-DD HH:MM format.")
                return False
            final = self.times['final_stop']
            final['location'] = loc
            final['arrival_time'] = arr
            final['departure_time'] = dep
            final['notes'] = notes

        return True

    def next_step(self):
        if not self.save_current_times():
            return
        if self.current_index < len(self.manifest):
            self.current_index += 1
            self.update_ui()

    def prev_step(self):
        if not self.save_current_times():
            return
        if self.current_index > -1:
            self.current_index -= 1
            self.update_ui()

    def finish_trip(self):
        if not self.save_current_times():
            return
        trips = load_trips()
        trip_record = {
            'train_symbol': self.train_symbol,
            'manifest': self.manifest,
            'times': self.times
        }
        trips.append(trip_record)
        save_trips(trips)
        QMessageBox.information(self, "Trip Saved", "Trip information saved successfully.")
        self.back_to_dashboard()

    def cancel_trip(self):
        if QMessageBox.question(self, "Cancel Trip", "Are you sure you want to cancel this trip? All entered data will be lost.") == QMessageBox.StandardButton.Yes:
            self.back_to_dashboard()


class NewTripWidget(QWidget):
    def __init__(self, back_to_dashboard, start_trip_callback):
        super().__init__()
        self.back_to_dashboard = back_to_dashboard
        self.start_trip_callback = start_trip_callback
        self.manifests = load_manifests()
        self.current_symbol = None
        self.init_ui()

    def init_ui(self):
        self.layout = QVBoxLayout()

        self.symbol_input = QLineEdit()
        self.symbol_input.setPlaceholderText("Enter Train Symbol (e.g. B758)")
        self.layout.addWidget(self.symbol_input)

        self.check_btn = QPushButton("Check Manifest")
        self.check_btn.clicked.connect(self.check_manifest)
        self.layout.addWidget(self.check_btn)

        self.info_label = QLabel("")
        self.layout.addWidget(self.info_label)

        self.customers_tree = QTreeWidget()
        self.customers_tree.setHeaderLabels(["Customer / Freight Car Type", "Load Status", "Qty"])
        self.layout.addWidget(self.customers_tree)
        self.customers_tree.hide()

        btn_layout = QHBoxLayout()
        self.add_customer_btn = QPushButton("Add Customer")
        self.add_customer_btn.clicked.connect(self.add_customer)
        self.add_customer_btn.setEnabled(False)
        btn_layout.addWidget(self.add_customer_btn)

        self.edit_customer_btn = QPushButton("Edit Customer")
        self.edit_customer_btn.clicked.connect(self.edit_customer)
        self.edit_customer_btn.setEnabled(False)
        btn_layout.addWidget(self.edit_customer_btn)

        self.remove_customer_btn = QPushButton("Remove Customer")
        self.remove_customer_btn.clicked.connect(self.remove_customer)
        self.remove_customer_btn.setEnabled(False)
        btn_layout.addWidget(self.remove_customer_btn)

        self.move_up_btn = QPushButton("Move Up")
        self.move_up_btn.clicked.connect(self.move_up)
        self.move_up_btn.setEnabled(False)
        btn_layout.addWidget(self.move_up_btn)

        self.move_down_btn = QPushButton("Move Down")
        self.move_down_btn.clicked.connect(self.move_down)
        self.move_down_btn.setEnabled(False)
        btn_layout.addWidget(self.move_down_btn)

        self.layout.addLayout(btn_layout)

        self.save_btn = QPushButton("Save Manifest")
        self.save_btn.clicked.connect(self.save_manifest)
        self.save_btn.setEnabled(False)
        self.layout.addWidget(self.save_btn)

        self.begin_trip_btn = QPushButton("Begin Trip")
        self.begin_trip_btn.clicked.connect(self.begin_trip)
        self.begin_trip_btn.setEnabled(False)
        self.layout.addWidget(self.begin_trip_btn)

        self.back_btn = QPushButton("Back to Dashboard")
        self.back_btn.clicked.connect(self.back_to_dashboard)
        self.layout.addWidget(self.back_btn)

        self.setLayout(self.layout)

        self.customers_tree.itemSelectionChanged.connect(self.update_buttons_state)

    def check_manifest(self):
        symbol = self.symbol_input.text().strip().upper()
        if not symbol:
            QMessageBox.warning(self, "Input Error", "Please enter a train symbol.")
            return

        self.current_symbol = symbol
        if symbol in self.manifests:
            self.info_label.setText(f"Manifest for {symbol} loaded.")
            self.load_manifest(symbol)
            self.customers_tree.show()
            self.add_customer_btn.setEnabled(True)
            self.save_btn.setEnabled(True)
            self.begin_trip_btn.setEnabled(len(self.manifests[symbol]) > 0)
        else:
            ret = QMessageBox.question(self, "Manifest Not Found",
                                       f"No manifest found for {symbol}.\nWould you like to create a new manifest?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if ret == QMessageBox.StandardButton.Yes:
                self.manifests[symbol] = []
                self.info_label.setText(f"Creating new manifest for {symbol}.")
                self.customers_tree.clear()
                self.customers_tree.show()
                self.add_customer_btn.setEnabled(True)
                self.save_btn.setEnabled(True)
                self.begin_trip_btn.setEnabled(False)
            else:
                self.info_label.setText("Enter a different train symbol or return to main menu.")
                self.customers_tree.hide()
                self.add_customer_btn.setEnabled(False)
                self.save_btn.setEnabled(False)
                self.begin_trip_btn.setEnabled(False)
                self.current_symbol = None

        self.update_buttons_state()

    def load_manifest(self, symbol):
        self.customers_tree.clear()
        customers = self.manifests.get(symbol, [])
        for cust in customers:
            cust_item = QTreeWidgetItem([
                f"{cust['tag']} - {cust['name']}",
                "", ""
            ])
            cust_item.setData(0, Qt.ItemDataRole.UserRole, cust)
            for car in cust.get('cars', []):
                car_item = QTreeWidgetItem([
                    car['freight'],
                    car['load_status'],
                    str(car['qty'])
                ])
                cust_item.addChild(car_item)
            cust_item.setExpanded(False)
            self.customers_tree.addTopLevelItem(cust_item)
        self.customers_tree.setColumnCount(3)
        self.customers_tree.setHeaderLabels(["Customer / Freight Car Type", "Load Status", "Qty"])

    def add_customer(self):
        dlg = CustomerDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            cust = dlg.customer
            cust_item = QTreeWidgetItem([
                f"{cust['tag']} - {cust['name']}",
                "", ""
            ])
            cust_item.setData(0, Qt.ItemDataRole.UserRole, cust)
            for car in cust.get('cars', []):
                car_item = QTreeWidgetItem([
                    car['freight'],
                    car['load_status'],
                    str(car['qty'])
                ])
                cust_item.addChild(car_item)
            cust_item.setExpanded(False)
            self.customers_tree.addTopLevelItem(cust_item)
            self.begin_trip_btn.setEnabled(True)

    def edit_customer(self):
        selected_items = self.customers_tree.selectedItems()
        if not selected_items:
            return
        cust_item = selected_items[0]
        if cust_item.parent() is not None:
            return
        cust = cust_item.data(0, Qt.ItemDataRole.UserRole)
        dlg = CustomerDialog(self, cust)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            updated_cust = dlg.customer
            cust_item.setText(0, f"{updated_cust['tag']} - {updated_cust['name']}")
            cust_item.setData(0, Qt.ItemDataRole.UserRole, updated_cust)
            cust_item.takeChildren()
            for car in updated_cust.get('cars', []):
                car_item = QTreeWidgetItem([
                    car['freight'],
                    car['load_status'],
                    str(car['qty'])
                ])
                cust_item.addChild(car_item)
            cust_item.setExpanded(True)

    def remove_customer(self):
        selected_items = self.customers_tree.selectedItems()
        if not selected_items:
            return
        cust_item = selected_items[0]
        if cust_item.parent() is not None:
            return
        index = self.customers_tree.indexOfTopLevelItem(cust_item)
        if index >= 0:
            self.customers_tree.takeTopLevelItem(index)
        self.begin_trip_btn.setEnabled(self.customers_tree.topLevelItemCount() > 0)

    def move_up(self):
        selected_items = self.customers_tree.selectedItems()
        if not selected_items:
            return
        cust_item = selected_items[0]
        if cust_item.parent() is not None:
            return
        index = self.customers_tree.indexOfTopLevelItem(cust_item)
        if index > 0:
            self.customers_tree.takeTopLevelItem(index)
            self.customers_tree.insertTopLevelItem(index - 1, cust_item)
            self.customers_tree.setCurrentItem(cust_item)

    def move_down(self):
        selected_items = self.customers_tree.selectedItems()
        if not selected_items:
            return
        cust_item = selected_items[0]
        if cust_item.parent() is not None:
            return
        index = self.customers_tree.indexOfTopLevelItem(cust_item)
        count = self.customers_tree.topLevelItemCount()
        if index >= 0 and index < count - 1:
            self.customers_tree.takeTopLevelItem(index)
            self.customers_tree.insertTopLevelItem(index + 1, cust_item)
            self.customers_tree.setCurrentItem(cust_item)

    def save_manifest(self):
        if not self.current_symbol:
            return
        customers = []
        for i in range(self.customers_tree.topLevelItemCount()):
            cust_item = self.customers_tree.topLevelItem(i)
            cust = cust_item.data(0, Qt.ItemDataRole.UserRole)
            customers.append(cust)
        self.manifests[self.current_symbol] = customers
        save_manifests(self.manifests)
        QMessageBox.information(self, "Saved", f"Manifest for {self.current_symbol} saved successfully.")
        self.begin_trip_btn.setEnabled(len(customers) > 0)

    def update_buttons_state(self):
        selected_items = self.customers_tree.selectedItems()
        has_selection = bool(selected_items)
        top_level_selected = False
        if has_selection:
            top_level_selected = selected_items[0].parent() is None
        self.edit_customer_btn.setEnabled(top_level_selected)
        self.remove_customer_btn.setEnabled(top_level_selected)
        self.move_up_btn.setEnabled(top_level_selected and self.customers_tree.indexOfTopLevelItem(selected_items[0]) > 0)
        self.move_down_btn.setEnabled(top_level_selected and self.customers_tree.indexOfTopLevelItem(selected_items[0]) < self.customers_tree.topLevelItemCount() - 1)

    def begin_trip(self):
        if not self.current_symbol:
            QMessageBox.warning(self, "No Manifest", "Please load or create a manifest first.")
            return
        self.save_manifest()

        unit_number, ok = QInputDialog.getText(self, "Unit Number", "Enter the locomotive/unit number for Pre-Trip Inspection:")
        if not ok or not unit_number.strip():
            return
        unit_number = unit_number.strip()

        # Show Exterior Inspection
        dlg_ext = PreTripExteriorInspectionWidget(unit_number, self)
        if dlg_ext.exec() != QDialog.DialogCode.Accepted:
            return

        # Show Interior Inspection
        dlg_int = PreTripInteriorInspectionWidget(unit_number, self)
        if dlg_int.exec() != QDialog.DialogCode.Accepted:
            return

        # Show Brake System Inspection
        dlg_brake = BrakeSystemInspectionWidget(unit_number, self)
        if dlg_brake.exec() != QDialog.DialogCode.Accepted:
            return

        # All inspections passed/recorded, start trip
        manifest = self.manifests[self.current_symbol]
        self.start_trip_callback(manifest, self.current_symbol)


class PriorTripsWidget(QWidget):
    def __init__(self, back_to_dashboard):
        super().__init__()
        self.back_to_dashboard = back_to_dashboard
        self.init_ui()
        self.load_trips()

    def init_ui(self):
        self.layout = QVBoxLayout()

        self.title_label = QLabel("Prior Trips Organized by Date")
        self.layout.addWidget(self.title_label)

        self.trips_tree = QTreeWidget()
        self.trips_tree.setHeaderLabels(["Date / Train Symbol", "Details"])
        self.layout.addWidget(self.trips_tree)

        self.view_btn = QPushButton("View Trip Details")
        self.view_btn.setEnabled(False)
        self.view_btn.clicked.connect(self.view_trip_details)
        self.layout.addWidget(self.view_btn)

        self.back_btn = QPushButton("Back to Dashboard")
        self.back_btn.clicked.connect(self.back_to_dashboard)
        self.layout.addWidget(self.back_btn)

        self.setLayout(self.layout)

        self.trips_tree.itemSelectionChanged.connect(self.update_view_button_state)

    def load_trips(self):
        self.trips_tree.clear()
        trips = load_trips()
        trips_by_date = defaultdict(list)
        for trip in trips:
            dt_str = trip['times']['departure_yard']['departure_time']
            try:
                dt = datetime.datetime.strptime(dt_str, "%Y-%m-%d %H:%M")
                date_key = dt.date().isoformat()
            except Exception:
                date_key = "Unknown Date"
            trips_by_date[date_key].append(trip)

        for date_key in sorted(trips_by_date.keys(), reverse=True):
            date_item = QTreeWidgetItem([date_key])
            self.trips_tree.addTopLevelItem(date_item)
            for trip in trips_by_date[date_key]:
                train_symbol = trip['train_symbol']
                detail_summary = f"Train {train_symbol}"
                trip_item = QTreeWidgetItem([train_symbol, detail_summary])
                trip_item.setData(0, Qt.ItemDataRole.UserRole, trip)
                date_item.addChild(trip_item)
            date_item.setExpanded(True)

    def update_view_button_state(self):
        selected = self.trips_tree.selectedItems()
        if selected and selected[0].parent() is not None:
            self.view_btn.setEnabled(True)
        else:
            self.view_btn.setEnabled(False)

    def view_trip_details(self):
        selected = self.trips_tree.selectedItems()
        if not selected or selected[0].parent() is None:
            return
        trip = selected[0].data(0, Qt.ItemDataRole.UserRole)
        dlg = QDialog(self)
        dlg.setWindowTitle(f"Trip Details for Train {trip['train_symbol']}")

        layout = QVBoxLayout()

        text_browser = QTextBrowser()
        text = self.format_trip_details(trip)
        text_browser.setText(text)
        layout.addWidget(text_browser)

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(dlg.accept)
        layout.addWidget(close_btn)

        dlg.setLayout(layout)
        dlg.exec()

    def format_trip_details(self, trip):
        lines = []
        lines.append(f"Train Symbol: {trip['train_symbol']}\n")

        times = trip['times']

        lines.append("Departure Yard:")
        lines.append(f"  Location: {times['departure_yard'].get('location','')}")
        lines.append(f"  Departure Time: {times['departure_yard'].get('departure_time','')}")
        notes = times['departure_yard'].get('notes','')
        if notes:
            lines.append(f"  Notes: {notes}")
        lines.append("")

        for i, cust in enumerate(trip['manifest']):
            lines.append(f"Customer {i+1}: {cust['tag']} - {cust['name']}")
            cust_times = times['customers'][i]
            lines.append(f"  Arrival Time: {cust_times.get('arrival_time','')}")
            lines.append(f"  Departure Time: {cust_times.get('departure_time','')}")
            notes = cust_times.get('notes','')
            if notes:
                lines.append(f"  Notes: {notes}")
            lines.append("  Freight Cars:")
            for car in cust.get('cars', []):
                lines.append(f"    - {car['freight']} ({car['load_status']}), Qty: {car['qty']}")
            lines.append("")

        final = times.get('final_stop', {})
        lines.append("Final Stop:")
        lines.append(f"  Location: {final.get('location','')}")
        lines.append(f"  Arrival Time: {final.get('arrival_time','')}")
        lines.append(f"  Departure Time: {final.get('departure_time','')}")
        notes = final.get('notes','')
        if notes:
            lines.append(f"  Notes: {notes}")
        lines.append("")

        return "\n".join(lines)


class LoginWidget(QWidget):
    def __init__(self, switch_to_signup, login_success):
        super().__init__()
        self.switch_to_signup = switch_to_signup
        self.login_success = login_success
        self.init_ui()
        self.load_saved_credentials()

    def init_ui(self):
        layout = QVBoxLayout()

        self.engineer_id_input = QLineEdit()
        self.engineer_id_input.setPlaceholderText('Engineer ID')
        layout.addWidget(self.engineer_id_input)

        self.pin_input = QLineEdit()
        self.pin_input.setPlaceholderText('4-digit PIN')
        self.pin_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.pin_input)

        self.remember_checkbox = QCheckBox("Remember Me")
        layout.addWidget(self.remember_checkbox)

        self.login_btn = QPushButton('Login')
        self.login_btn.clicked.connect(self.handle_login)
        layout.addWidget(self.login_btn)

        self.signup_link = QPushButton("Don't have an account? Sign up")
        self.signup_link.setFlat(True)
        self.signup_link.clicked.connect(self.switch_to_signup)
        layout.addWidget(self.signup_link)

        self.setLayout(layout)

    def load_saved_credentials(self):
        saved = load_saved_login()
        if saved:
            self.engineer_id_input.setText(saved.get('engineer_id', ''))
            self.pin_input.setText(saved.get('pin', ''))
            self.remember_checkbox.setChecked(True)

    def set_text_color(self, color):
        style = f'color: {color};'
        self.engineer_id_input.setStyleSheet(style)
        self.pin_input.setStyleSheet(style)

    def handle_login(self):
        engineer_id = self.engineer_id_input.text().strip()
        pin = self.pin_input.text()
        if not engineer_id:
            QMessageBox.warning(self, 'Invalid Engineer ID', 'Please enter your Engineer ID.')
            return
        if not re.fullmatch(r'\d{4}', pin):
            QMessageBox.warning(self, 'Invalid PIN', 'PIN must be exactly 4 digits.')
            return

        users = load_users()
        user = next((u for u in users if u['engineer_id'] == engineer_id), None)
        if not user or user['pin'] != pin:
            QMessageBox.warning(self, 'Login Failed', 'Engineer ID or PIN is incorrect.')
            return

        if self.remember_checkbox.isChecked():
            save_login(engineer_id, pin)
        else:
            clear_saved_login()

        self.login_success(engineer_id)


class SignupWidget(QWidget):
    def __init__(self, switch_to_login, signup_success):
        super().__init__()
        self.switch_to_login = switch_to_login
        self.signup_success = signup_success
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        self.fullname_input = QLineEdit()
        self.fullname_input.setPlaceholderText('Full Name')
        layout.addWidget(self.fullname_input)

        self.engineer_id_input = QLineEdit()
        self.engineer_id_input.setPlaceholderText('Engineer ID')
        layout.addWidget(self.engineer_id_input)

        self.pin_input = QLineEdit()
        self.pin_input.setPlaceholderText('4-digit PIN')
        self.pin_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.pin_input)

        self.confirm_input = QLineEdit()
        self.confirm_input.setPlaceholderText('Confirm PIN')
        self.confirm_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.confirm_input)

        self.signup_btn = QPushButton('Create Account')
        self.signup_btn.clicked.connect(self.handle_signup)
        layout.addWidget(self.signup_btn)

        self.login_link = QPushButton('Already have an account? Login')
        self.login_link.setFlat(True)
        self.login_link.clicked.connect(self.switch_to_login)
        layout.addWidget(self.login_link)

        self.setLayout(layout)

    def set_text_color(self, color):
        style = f'color: {color};'
        self.fullname_input.setStyleSheet(style)
        self.engineer_id_input.setStyleSheet(style)
        self.pin_input.setStyleSheet(style)
        self.confirm_input.setStyleSheet(style)

    def handle_signup(self):
        fullname = self.fullname_input.text().strip()
        engineer_id = self.engineer_id_input.text().strip()
        pin = self.pin_input.text()
        confirm = self.confirm_input.text()

        if not fullname:
            QMessageBox.warning(self, 'Invalid Full Name', 'Please enter your full name.')
            return
        if not engineer_id:
            QMessageBox.warning(self, 'Invalid Engineer ID', 'Please enter your Engineer ID.')
            return
        if not re.fullmatch(r'\d{4}', pin):
            QMessageBox.warning(self, 'Invalid PIN', 'PIN must be exactly 4 digits.')
            return
        if pin != confirm:
            QMessageBox.warning(self, 'PIN Mismatch', 'PINs do not match.')
            return

        users = load_users()
        if any(u['engineer_id'] == engineer_id for u in users):
            QMessageBox.warning(self, 'Duplicate Engineer ID', 'Engineer ID already exists.')
            return

        users.append({
            'full_name': fullname,
            'engineer_id': engineer_id,
            'pin': pin
        })
        save_users(users)
        QMessageBox.information(self, 'Success', 'Account created successfully.')
        self.signup_success(engineer_id)


class DashboardWidget(QWidget):
    def __init__(self, logout_callback, show_new_trip, show_prior_trips, show_maintenance_log):
        super().__init__()
        self.logout_callback = logout_callback
        self.show_new_trip = show_new_trip
        self.show_prior_trips = show_prior_trips
        self.show_maintenance_log = show_maintenance_log
        self.init_ui()

    def init_ui(self):
        self.layout = QVBoxLayout()

        self.welcome_label = QLabel('')
        self.welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.welcome_label)

        self.datetime_label = QLabel('')
        self.datetime_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.datetime_label)

        menu_layout = QHBoxLayout()

        self.new_trip_btn = QPushButton('New Trip')
        self.new_trip_btn.clicked.connect(self.show_new_trip)
        menu_layout.addWidget(self.new_trip_btn)

        self.prior_trips_btn = QPushButton('Prior Trips')
        self.prior_trips_btn.clicked.connect(self.show_prior_trips)
        menu_layout.addWidget(self.prior_trips_btn)

        self.maintenance_logs_btn = QPushButton('Maintenance Logs')
        self.maintenance_logs_btn.clicked.connect(self.show_maintenance_log)
        menu_layout.addWidget(self.maintenance_logs_btn)

        self.layout.addLayout(menu_layout)

        self.logout_btn = QPushButton('Logout')
        self.logout_btn.clicked.connect(self.logout_callback)
        self.layout.addWidget(self.logout_btn)

        self.setLayout(self.layout)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_datetime)
        self.timer.start(1000)

    def update_datetime(self):
        now = QDateTime.currentDateTime().toString('dddd, MMMM d, yyyy hh:mm:ss AP')
        self.datetime_label.setText(now)

    def set_user(self, engineer_id):
        users = load_users()
        user = next((u for u in users if u['engineer_id'] == engineer_id), None)
        if user:
            self.welcome_label.setText(f'Welcome, {user["full_name"]} (Engineer {engineer_id})!')
        else:
            self.welcome_label.setText(f'Welcome, Engineer {engineer_id}!')


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Run8 Companion App')
        self.resize(700, 500)

        self.theme = 'night'

        self.toggle_theme_btn = QPushButton('Switch to Day Mode')
        self.toggle_theme_btn.clicked.connect(self.toggle_theme)

        self.stack = QStackedWidget()

        self.login_widget = LoginWidget(self.show_signup, self.login_success)
        self.signup_widget = SignupWidget(self.show_login, self.signup_success)
        self.dashboard_widget = DashboardWidget(self.logout, self.show_new_trip, self.show_prior_trips, self.show_maintenance_log)
        self.new_trip_widget = NewTripWidget(self.show_dashboard, self.start_trip)
        self.prior_trips_widget = PriorTripsWidget(self.show_dashboard)

        self.stack.addWidget(self.login_widget)
        self.stack.addWidget(self.signup_widget)
        self.stack.addWidget(self.dashboard_widget)
        self.stack.addWidget(self.new_trip_widget)
        self.stack.addWidget(self.prior_trips_widget)

        layout = QVBoxLayout()
        layout.addWidget(self.toggle_theme_btn)
        layout.addWidget(self.stack)
        self.setLayout(layout)

        self.show_login()
        self.apply_theme()

    def toggle_theme(self):
        if self.theme == 'day':
            self.theme = 'night'
            self.toggle_theme_btn.setText('Switch to Day Mode')
        else:
            self.theme = 'day'
            self.toggle_theme_btn.setText('Switch to Night Mode')
        self.apply_theme()

    def apply_theme(self):
        if self.theme == 'day':
            self.setStyleSheet('background-color: white; color: black;')
            self.toggle_theme_btn.setStyleSheet(
                'background-color: #007bff; color: white; padding: 6px; border-radius: 4px;'
            )
            text_color = 'black'
        else:
            self.setStyleSheet('background-color: #121212; color: #eeeeee;')
            self.toggle_theme_btn.setStyleSheet(
                'background-color: #0056b3; color: white; padding: 6px; border-radius: 4px;'
            )
            text_color = 'red'

        self.login_widget.set_text_color(text_color)
        self.signup_widget.set_text_color(text_color)

    def show_login(self):
        self.stack.setCurrentWidget(self.login_widget)

    def show_signup(self):
        self.stack.setCurrentWidget(self.signup_widget)

    def login_success(self, engineer_id):
        self.dashboard_widget.set_user(engineer_id)
        self.stack.setCurrentWidget(self.dashboard_widget)

    def signup_success(self, engineer_id):
        self.dashboard_widget.set_user(engineer_id)
        self.stack.setCurrentWidget(self.dashboard_widget)

    def logout(self):
        self.show_login()

    def show_dashboard(self):
        self.stack.setCurrentWidget(self.dashboard_widget)

    def show_new_trip(self):
        self.stack.setCurrentWidget(self.new_trip_widget)

    def show_prior_trips(self):
        self.prior_trips_widget.load_trips()
        self.stack.setCurrentWidget(self.prior_trips_widget)

    def show_maintenance_log(self):
        dlg = MaintenanceLogViewerDialog(self)
        dlg.exec()

    def start_trip(self, manifest, train_symbol):
        trip_widget = TripWidget(self.show_dashboard, manifest, train_symbol)
        trip_widget.train_symbol = train_symbol
        self.stack.addWidget(trip_widget)
        self.stack.setCurrentWidget(trip_widget)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
