from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QObject, QThread, Signal, Slot
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWizard,
    QWizardPage,
)

from assets.scanner.models import ImportSource
from assets.scanner.service import AssetImportService, ImportOutcome


class ImportWorker(QObject):
    completed = Signal(object)
    failed = Signal(str)
    progress = Signal(object)

    def __init__(self, service, source_path, source, output_directory):
        super().__init__()
        self.service = service
        self.source_path = source_path
        self.source = source
        self.output_directory = output_directory

    @Slot()
    def run(self):
        try:
            outcome = self.service.import_assets(
                self.source_path, self.source, self.output_directory,
                progress=self.progress.emit,
                cancelled=lambda: QThread.currentThread().isInterruptionRequested(),
            )
            self.completed.emit(outcome)
        except Exception as error:
            self.failed.emit(str(error))


class SourcePage(QWizardPage):
    OPTIONS = (
        ("Euro Truck Simulator 2-installatie", ImportSource.ETS2),
        ("American Truck Simulator-installatie", ImportSource.ATS),
        ("Paint Job Packer-project", ImportSource.PAINT_JOB_PACKER),
        ("Uitgepakte game-assets", ImportSource.UNPACKED_ASSETS),
        ("Losse assetmap", ImportSource.ASSET_FOLDER),
    )

    def __init__(self):
        super().__init__()
        self.setTitle("Importbron")
        self.setSubTitle("Kies welk type installatie, project of assetmap je wilt analyseren.")
        layout = QVBoxLayout(self)
        self.source = QComboBox()
        for label, value in self.OPTIONS:
            self.source.addItem(label, value)
        layout.addWidget(QLabel("Type import:"))
        layout.addWidget(self.source)
        layout.addStretch()


class LocationPage(QWizardPage):
    def __init__(self):
        super().__init__()
        self.setTitle("Bronlocatie")
        self.setSubTitle("Selecteer de map of het Paint Job Packer-project.")
        layout = QVBoxLayout(self)
        row = QHBoxLayout()
        self.path = QLineEdit()
        self.path.setPlaceholderText("Selecteer een bron...")
        browse = QPushButton("Bladeren...")
        browse.clicked.connect(self._browse)
        self.path.textChanged.connect(self.completeChanged)
        row.addWidget(self.path, 1)
        row.addWidget(browse)
        layout.addLayout(row)
        layout.addStretch()

    def isComplete(self):
        value = self.path.text().strip()
        return bool(value) and Path(value).exists()

    def _browse(self):
        source = self.wizard().source_page.source.currentData()
        if source == ImportSource.PAINT_JOB_PACKER:
            value, _ = QFileDialog.getOpenFileName(
                self,
                "Paint Job Packer-project",
                "",
                "Paint Job Packer (*.pjpproject);;JSON (*.json)",
            )
        else:
            value = QFileDialog.getExistingDirectory(self, "Assetmap selecteren")
        if value:
            self.path.setText(value)


class ScanPage(QWizardPage):
    outcomeReady = Signal(object)

    def __init__(self, service: AssetImportService, output_directory: Path):
        super().__init__()
        self.service = service
        self.output_directory = output_directory
        self.outcome = None
        self.thread = None
        self.worker = None
        self.setTitle("Assets analyseren")
        self.setSubTitle("De scan draait op de achtergrond; de editor blijft responsief.")
        layout = QVBoxLayout(self)
        self.progress = QProgressBar()
        self.summary = QTextEdit()
        self.summary.setReadOnly(True)
        layout.addWidget(self.progress)
        layout.addWidget(self.summary)

    def initializePage(self):
        self.outcome = None
        self.progress.setRange(0, 0)
        self.summary.setText("Bestanden en relaties worden geanalyseerd...")
        wizard = self.wizard()
        source = wizard.source_page.source.currentData()
        path = Path(wizard.location_page.path.text())
        self.thread = QThread(self)
        self.worker = ImportWorker(self.service, path, source, self.output_directory)
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.progress.connect(self._progress)
        self.worker.completed.connect(self._completed)
        self.worker.failed.connect(self._failed)
        self.worker.completed.connect(self.thread.quit)
        self.worker.failed.connect(self.thread.quit)
        self.thread.finished.connect(self.worker.deleteLater)
        self.thread.start()

    @Slot(object)
    def _progress(self, data):
        self.summary.setText(
            f"Huidige stap: {data['step']}\n"
            f"Onderzochte bestanden: {data['files']}\n"
            f"Gevonden voertuigen: {data['vehicles']}\n"
            f"Gevonden templates: {data['templates']}\n"
            f"Waarschuwingen: {data['warnings']}\n\n"
            "Gebruik Annuleren om de scan veilig te stoppen."
        )

    def isComplete(self):
        return self.outcome is not None

    @Slot(object)
    def _completed(self, outcome: ImportOutcome):
        self.outcome = outcome
        result = outcome.result
        self.progress.setRange(0, 100)
        self.progress.setValue(100)
        cache_text = " (uit cache)" if result.from_cache else ""
        databases = "\n".join(str(path) for path in outcome.databases.values())
        self.summary.setText(
            f"Scan voltooid{cache_text}.\n\n"
            f"Bestanden: {result.files_scanned}\n"
            f"Trucks: {result.truck_count}\nTrailers: {result.trailer_count}\n"
            f"Templates: {len(result.templates)}\nPaintjobs: {len(result.paintjobs)}\n"
            f"Materialen: {len(result.materials)}\n\nDatabases:\n{databases}"
        )
        self.outcomeReady.emit(outcome)
        self.completeChanged.emit()

    @Slot(str)
    def _failed(self, message):
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.summary.setText(f"Import mislukt:\n{message}")


class ImportWizard(QWizard):
    importCompleted = Signal(object)

    def __init__(
        self,
        service: AssetImportService,
        output_directory: Path,
        parent=None,
        initial_source: ImportSource | None = None,
    ):
        super().__init__(parent)
        self.setWindowTitle("Assets importeren")
        self.setMinimumSize(720, 480)
        self.source_page = SourcePage()
        self.location_page = LocationPage()
        self.scan_page = ScanPage(service, output_directory)
        self.addPage(self.source_page)
        self.addPage(self.location_page)
        self.addPage(self.scan_page)
        self.scan_page.outcomeReady.connect(self.importCompleted)
        if initial_source is not None:
            index = self.source_page.source.findData(initial_source)
            if index >= 0:
                self.source_page.source.setCurrentIndex(index)

    def reject(self):
        thread = self.scan_page.thread
        if thread is not None and thread.isRunning():
            thread.requestInterruption()
            thread.quit()
            thread.wait(3000)
        super().reject()
