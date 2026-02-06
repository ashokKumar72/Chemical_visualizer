import sys
import requests
import pandas as pd
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QListWidget,
    QFileDialog, QMessageBox, QLabel, QTableWidget, QTableWidgetItem, QHBoxLayout
)
from PyQt5.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt

API_BASE = "http://127.0.0.1:8000/api"

class DesktopApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Chemical Equipment Visualizer (Desktop)")
        self.resize(800, 600)
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        # Upload button
        self.upload_btn = QPushButton("Upload CSV")
        self.upload_btn.clicked.connect(self.upload_csv)
        self.layout.addWidget(self.upload_btn)

        # History list
        self.history_list = QListWidget()
        self.history_list.itemClicked.connect(self.select_history)
        self.layout.addWidget(QLabel("Last 5 Uploads"))
        self.layout.addWidget(self.history_list)

        # PDF download button
        self.download_pdf_btn = QPushButton("Download PDF for Selected")
        self.download_pdf_btn.clicked.connect(self.download_pdf)
        self.layout.addWidget(self.download_pdf_btn)

        # Table to show CSV data
        self.table_widget = QTableWidget()
        self.layout.addWidget(self.table_widget)

        # Charts container
        self.chart_container = QVBoxLayout()
        self.layout.addLayout(self.chart_container)

        # Load history on startup
        self.history = []
        self.selected_summary = None
        self.load_history()

    # ================= Backend Integration =================
    def load_history(self):
        """Fetch last 5 uploads from backend"""
        try:
            res = requests.get(f"{API_BASE}/history/")
            res.raise_for_status()
            self.history = res.json()
            self.history_list.clear()
            for item in self.history:
                self.history_list.addItem(f"{item['filename']} (ID: {item['id']})")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to fetch history: {str(e)}")

    def upload_csv(self):
        """Upload CSV to backend"""
        file_path, _ = QFileDialog.getOpenFileName(self, "Select CSV file", "", "CSV Files (*.csv)")
        if not file_path:
            return

        try:
            with open(file_path, "rb") as f:
                files = {"file": f}
                res = requests.post(f"{API_BASE}/upload/", files=files)
            res.raise_for_status()
            data = res.json()
            self.selected_summary = data.get("summary")
            self.display_table(data.get("data"))
            self.display_charts(self.selected_summary)
            self.load_history()
            QMessageBox.information(self, "Success", "CSV uploaded successfully")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Upload failed: {str(e)}")

    def select_history(self, item):
        """Select an item from history"""
        idx = self.history_list.currentRow()
        dataset = self.history[idx]
        self.selected_summary = dataset.get("summary")
        self.display_charts(self.selected_summary)
        self.table_widget.clear()
        self.table_widget.setRowCount(0)
        self.table_widget.setColumnCount(0)
        QMessageBox.information(self, "Info", f"Showing charts for: {dataset['filename']}")

    def download_pdf(self):
        """Download PDF for selected dataset"""
        idx = self.history_list.currentRow()
        if idx < 0:
            QMessageBox.warning(self, "Warning", "Select a dataset first")
            return

        dataset = self.history[idx]
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save PDF", f"{dataset['filename']}_summary.pdf", "PDF Files (*.pdf)"
        )
        if not save_path:
            return

        try:
            res = requests.get(f"{API_BASE}/generate_pdf/{dataset['id']}/")
            res.raise_for_status()
            with open(save_path, "wb") as f:
                f.write(res.content)
            QMessageBox.information(self, "Success", f"PDF saved to {save_path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"PDF download failed: {str(e)}")

    # ================= Display Functions =================
    def display_table(self, data):
        """Display CSV data in table"""
        if not data:
            return

        self.table_widget.clear()
        self.table_widget.setRowCount(len(data))
        self.table_widget.setColumnCount(len(data[0]))
        self.table_widget.setHorizontalHeaderLabels(list(data[0].keys()))

        for i, row in enumerate(data):
            for j, key in enumerate(row):
                self.table_widget.setItem(i, j, QTableWidgetItem(str(row[key])))

    def display_charts(self, summary):
        """Display Matplotlib charts"""
        # Clear previous charts
        for i in reversed(range(self.chart_container.count())):
            widget = self.chart_container.itemAt(i).widget()
            if widget:
                widget.setParent(None)

        if not summary:
            return

        # Equipment Type Distribution
        fig1, ax1 = plt.subplots(figsize=(5, 3))
        types = list(summary['equipment_type_distribution'].keys())
        counts = list(summary['equipment_type_distribution'].values())
        ax1.bar(types, counts, color='skyblue')
        ax1.set_title("Equipment Type Distribution")
        ax1.set_ylabel("Count")
        self.chart_container.addWidget(FigureCanvas(fig1))

        # Average metrics
        fig2, ax2 = plt.subplots(figsize=(5, 3))
        metrics = ["Flowrate", "Pressure", "Temperature"]
        values = [
            summary.get("avg_flowrate", 0),
            summary.get("avg_pressure", 0),
            summary.get("avg_temperature", 0)
        ]
        ax2.bar(metrics, values, color='lightgreen')
        ax2.set_title("Average Metrics")
        self.chart_container.addWidget(FigureCanvas(fig2))

# ================= Main =================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DesktopApp()
    window.show()
    sys.exit(app.exec_())
