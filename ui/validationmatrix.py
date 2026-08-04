from PySide6.QtWidgets import QDialog, QTableWidget, QTableWidgetItem, QVBoxLayout


class ValidationMatrixDialog(QDialog):
    COLUMNS = ("Game", "Voertuig", "Cabine", "Chassis", "Paintjob", "Gameversie", "Assetversie", "Laatste test", "Status")

    def __init__(self, service, parent=None):
        super().__init__(parent); self.setWindowTitle("Gamevalidatiematrix"); self.resize(1200, 520)
        layout = QVBoxLayout(self); self.table = QTableWidget(); layout.addWidget(self.table); self.refresh(service)

    def refresh(self, service):
        rows = service.matrix(); self.table.setColumnCount(len(self.COLUMNS)); self.table.setHorizontalHeaderLabels(self.COLUMNS); self.table.setRowCount(len(rows))
        for row, record in enumerate(rows):
            values = (record.get("game"), record.get("vehicle_id"), record.get("cabin"), record.get("chassis"), record.get("paintjob"), record.get("game_version"), record.get("asset_version"), record.get("tested_at"), record.get("status", "Niet getest"))
            for column, value in enumerate(values): self.table.setItem(row, column, QTableWidgetItem(str(value or "")))
        self.table.resizeColumnsToContents()
