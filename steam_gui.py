# -*- coding: utf-8 -*-


import sys
import copy
import os

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem, QLabel, QTabWidget,
    QProgressBar, QMessageBox)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QIcon
import smartlogic  # your solver module
#----------search for the folder results------------------------
RESULTS_DIR = "results"
if not os.path.exists(RESULTS_DIR):
    os.makedirs(RESULTS_DIR)
#-----------start to run ----------------------------------
class SolverThread(QThread):
    progress = pyqtSignal(str)
    finished_ok = pyqtSignal(object, object)
    finished_error = pyqtSignal(str)
    def run(self):
        try:
            self.progress.emit("Running solver...")
            exp, hydro = smartlogic.run_all_cases()
            self.progress.emit("Solver finished.")
            self.finished_ok.emit(exp, hydro)
        except Exception as e:
            self.finished_error.emit(str(e))
#-----------establishing the main window---------------------------
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Steam Network Expert System")
        self.setWindowIcon(QIcon("icon.ico"))
        self.resize(1150, 700)
        self.original_nodes = copy.deepcopy(smartlogic.nodes)
        self.original_globals = self._snapshot_globals()
        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self.buildings_tab = QWidget()
        self.pipes_tab = QWidget()
        self.boilers_tab = QWidget()
        self.results_tab = QWidget()
        self.tabs.addTab(self.buildings_tab, "Buildings")
        self.tabs.addTab(self.pipes_tab, "Pipes")
        self.tabs.addTab(self.boilers_tab, "Boilers")
        self.tabs.addTab(self.results_tab, "Results / Status")
        self._build_buildings_tab()
        self._build_pipes_tab()
        self._build_boilers_tab()
        self._build_results_tab()
# ---------------- entering the data of pipes flow rate and allowbale pressure  ----------------
    def _snapshot_globals(self):
        g = {}
        names = [
            "pressureA", "pressureB",
            "pressure1", "pressure2", "pressure3", "pressure4",
            "pressure5", "pressure6", "pressure7",
            "massflowA", "massflowB",
            "massflow1", "massflow2", "massflow3", "massflow4",
            "massflow5", "massflow6", "massflow7",
            "lengthAto5", "lengthAto2", "lengthBto3", "lengthBto6",
            "length2to1", "length2to4", "length1to3", "length4to3",
            "length4to6", "length4to5", "length5to7", "length7to6",]
        for n in names:
            if hasattr(smartlogic, n):
                g[n] = getattr(smartlogic, n)
        return g
#--------in case for reset data--------------------
    def _restore_globals(self):
        for n, v in self.original_globals.items():
            setattr(smartlogic, n, v)
# ------------------- BUILDINGS TAB -------------------
    def _build_buildings_tab(self):
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Edit building flow rates and minimum pressures."))
        self.buildings_table = QTableWidget()
        buildings = [n for n, v in smartlogic.nodes.items() if v["type"] == "load"]
        self.buildings = buildings
        self.buildings_table.setRowCount(len(buildings))
        self.buildings_table.setColumnCount(3)
        self.buildings_table.setHorizontalHeaderLabels(
            ["Building", "Flow [lb/hr]", "Min Pressure [psig]"] )
        for i, name in enumerate(buildings):
            node = smartlogic.nodes[name]
            item_name = QTableWidgetItem(name)
            item_name.setFlags(Qt.ItemIsEnabled)
            self.buildings_table.setItem(i, 0, item_name)
            self.buildings_table.setItem(i, 1, QTableWidgetItem(str(node["m_dot_lb_hr"])))
            self.buildings_table.setItem(i, 2, QTableWidgetItem(str(node["P_min"])))
        self.buildings_table.resizeColumnsToContents()
        layout.addWidget(self.buildings_table)
        btns = QHBoxLayout()
        run_btn = QPushButton("Run Simulation")
        run_btn.clicked.connect(self.run_simulation)
        btns.addWidget(run_btn)
        reset_btn = QPushButton("Reset All to Defaults")
        reset_btn.clicked.connect(self.reset_defaults)
        btns.addWidget(reset_btn)
        layout.addLayout(btns)
        self.buildings_tab.setLayout(layout)
# -------------------- PIPES TAB -----------------------
    def _build_pipes_tab(self):
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Edit pipe lengths (ft)."))
        self.pipes_table = QTableWidget()
        # mapping: display name, global variable name
        self.pipes = [
            ("A-5", "lengthAto5"),
            ("A-2", "lengthAto2"),
            ("B-3", "lengthBto3"),
            ("B-6", "lengthBto6"),
            ("2-1", "length2to1"),
            ("2-4", "length2to4"),
            ("1-3", "length1to3"),
            ("4-3", "length4to3"),
            ("4-6", "length4to6"),
            ("4-5", "length4to5"),
            ("5-7", "length5to7"),
            ("7-6", "length7to6"),]
        self.pipes_table.setRowCount(len(self.pipes))
        self.pipes_table.setColumnCount(2)
        self.pipes_table.setHorizontalHeaderLabels(["Pipe", "Length [ft]"])
        for i, (pname, varname) in enumerate(self.pipes):
            item_name = QTableWidgetItem(pname)
            item_name.setFlags(Qt.ItemIsEnabled)
            self.pipes_table.setItem(i, 0, item_name)
            val = getattr(smartlogic, varname, "")
            self.pipes_table.setItem(i, 1, QTableWidgetItem(str(val)))
        self.pipes_table.resizeColumnsToContents()
        layout.addWidget(self.pipes_table)
        self.pipes_tab.setLayout(layout)
# ----------------------------- BOILERS TAB ------------------
    def _build_boilers_tab(self):
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Edit boiler pressures and mass flows."))
        self.boilers_table = QTableWidget()
        self.boilers_table.setRowCount(2)
        self.boilers_table.setColumnCount(3)
        self.boilers_table.setHorizontalHeaderLabels(
            ["Boiler", "Pressure [psig]", "Mass Flow [lb/hr]"])
        # Boiler A
        itemA = QTableWidgetItem("Boiler A")
        itemA.setFlags(Qt.ItemIsEnabled)
        self.boilers_table.setItem(0, 0, itemA)
        self.boilers_table.setItem(
            0, 1, QTableWidgetItem(str(getattr(smartlogic, "pressureA", ""))))
        self.boilers_table.setItem(
            0, 2, QTableWidgetItem(str(getattr(smartlogic, "massflowA", ""))))
        # Boiler B
        itemB = QTableWidgetItem("Boiler B")
        itemB.setFlags(Qt.ItemIsEnabled)
        self.boilers_table.setItem(1, 0, itemB)
        self.boilers_table.setItem(
            1, 1, QTableWidgetItem(str(getattr(smartlogic, "pressureB", ""))))
        self.boilers_table.setItem(
            1, 2, QTableWidgetItem(str(getattr(smartlogic, "massflowB", ""))))
        self.boilers_table.resizeColumnsToContents()
        layout.addWidget(self.boilers_table)
        note = QLabel("Activation of boilers/pipes still follows your smartlogic.py case logic.")
        layout.addWidget(note)
        self.boilers_tab.setLayout(layout)
 # ----------------------- RESULTS TAB ----------------------
    def _build_results_tab(self):
        layout = QVBoxLayout()
        self.status = QLabel("Status: Idle")
        layout.addWidget(self.status)
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setVisible(False)
        layout.addWidget(self.progress)
        self.log = QLabel("")
        self.log.setAlignment(Qt.AlignTop)
        self.log.setWordWrap(True)
        self.log.setStyleSheet("background:#eee; padding:10px;")
        layout.addWidget(self.log)
        open_btn = QPushButton("Open Results Folder")
        open_btn.clicked.connect(self.open_results_folder)
        layout.addWidget(open_btn)
        self.results_tab.setLayout(layout)
# ------------------------- RESET ------------------
    def reset_defaults(self):
        smartlogic.nodes = copy.deepcopy(self.original_nodes)
        self._restore_globals()
        for i, name in enumerate(self.buildings):
            node = smartlogic.nodes[name]
            self.buildings_table.item(i, 1).setText(str(node["m_dot_lb_hr"]))
            self.buildings_table.item(i, 2).setText(str(node["P_min"]))
        for i, (pname, varname) in enumerate(self.pipes):
            val = getattr(smartlogic, varname, "")
            self.pipes_table.item(i, 1).setText(str(val))
        self.boilers_table.item(0, 1).setText(str(getattr(smartlogic, "pressureA", "")))
        self.boilers_table.item(0, 2).setText(str(getattr(smartlogic, "massflowA", "")))
        self.boilers_table.item(1, 1).setText(str(getattr(smartlogic, "pressureB", "")))
        self.boilers_table.item(1, 2).setText(str(getattr(smartlogic, "massflowB", "")))
        self.append_log("All inputs reset to original values.")
        self.status.setText("Status: Reset")
# ---------------------- RUN -------------------
    def run_simulation(self):
        try:
            # buildings
            for i, name in enumerate(self.buildings):
                smartlogic.nodes[name]["m_dot_lb_hr"] = float(
                    self.buildings_table.item(i, 1).text())
                smartlogic.nodes[name]["P_min"] = float(
                    self.buildings_table.item(i, 2).text())
            # pipes
            for i, (pname, varname) in enumerate(self.pipes):
                val = float(self.pipes_table.item(i, 1).text())
                setattr(smartlogic, varname, val)
            # boilers
            smartlogic.pressureA = float(self.boilers_table.item(0, 1).text())
            smartlogic.massflowA = float(self.boilers_table.item(0, 2).text())
            smartlogic.pressureB = float(self.boilers_table.item(1, 1).text())
            smartlogic.massflowB = float(self.boilers_table.item(1, 2).text())
        except Exception as e:
            QMessageBox.critical(self, "Input Error", f"Invalid input: {e}")
            return
        self.status.setText("Status: Running...")
        self.progress.setVisible(True)
        self.append_log("Starting solver...")
        self.thread = SolverThread()
        self.thread.progress.connect(self.append_log)
        self.thread.finished_ok.connect(self.solver_done)
        self.thread.finished_error.connect(self.solver_error)
        self.thread.start()
# ------------------------ THREAD CALLBACKS ----------------
    def solver_done(self, exp, hydro):
        self.progress.setVisible(False)
        self.status.setText("Status: Finished")
        self.append_log("Solver completed successfully.")
        self.append_log(f"Results saved in: {os.path.abspath(RESULTS_DIR)}")
    def solver_error(self, msg):
        self.progress.setVisible(False)
        self.status.setText("Status: Error")
        self.append_log("Error: " + msg)
        QMessageBox.critical(self, "Solver Error", msg)
# ------------------ LOG / RESULTS --------------
    def append_log(self, text):
        self.log.setText((self.log.text() + "\n" + text).strip())
    def open_results_folder(self):
        path = os.path.abspath(RESULTS_DIR)
        if os.path.exists(path):
            os.startfile(path)
        else:
            QMessageBox.warning(self, "Results", "Results folder does not exist.")
# ------------------ MAIN --------------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())
