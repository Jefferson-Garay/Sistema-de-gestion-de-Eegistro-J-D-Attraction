import sys
import pymysql
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QWidget, QTableWidget, QTableWidgetItem,
    QLineEdit, QPushButton, QLabel, QMessageBox, QFileDialog, QComboBox, QHBoxLayout
)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

class ProveedoresApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Reportes de Proveedores")
        self.setGeometry(100, 100, 800, 600)

        # Establecer estilos principales
        self.setStyleSheet("""
            QMainWindow {
                background-color: #FFFFFF;
            }
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #D32F2F;  /* Color rojo intenso */
            }
            QLineEdit, QComboBox {
                background-color: #F1F1F1;
                border: 2px solid #333333;
                font-size: 16px;
                padding: 5px;
            }
            QPushButton {
                background-color: #D32F2F;
                color: white;
                font-size: 16px;
                border: 2px solid #D32F2F;
                padding: 10px;
                border-radius: 8px;
                margin: 5px;
            }
            QPushButton:hover {
                background-color: #B71C1C;
            }
            QTableWidget {
                background-color: #FFFFFF;
                border: 1px solid #333333;
                font-size: 14px;
            }
        """)

        # Crear widget central y layout
        self.central_widget = QWidget(self)
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        # Etiqueta de título
        self.title_label = QLabel("REPORTE DE PROVEEDORES", self)
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setFont(QFont("Lucida Calligraphy", 36, QFont.Weight.Bold))  # Fuente caligráfica y estilizada
        self.title_label.setStyleSheet("""
            color: #8B0000;  /* Rojo oscuro para un toque elegante */
            padding: 10px;  /* Espaciado interno */
            letter-spacing: 3px;  /* Espaciado entre letras */
            text-transform: uppercase;  /* Texto en mayúsculas para más presencia */
            text-shadow: 2px 2px #FFC0CB;  /* Sombra ligera en rosa */
        """)
        self.layout.addWidget(self.title_label)

        # Layout de búsqueda
        search_layout = QHBoxLayout()
        self.search_bar = QLineEdit(self)
        self.search_bar.setPlaceholderText("Buscar por razón social o sector...")
        self.column_selector = QComboBox(self)
        self.column_selector.addItems(["Todos", "Razón Social", "Sector Comercial"])
        self.search_button = QPushButton("Buscar", self)
        self.search_button.clicked.connect(self.search_proveedores)
        search_layout.addWidget(self.column_selector)
        search_layout.addWidget(self.search_bar)
        search_layout.addWidget(self.search_button)
        self.layout.addLayout(search_layout)

        # Tabla para mostrar los resultados de proveedores
        self.table_widget = QTableWidget(self)
        self.table_widget.setColumnCount(6)
        self.table_widget.setHorizontalHeaderLabels(["ID", "Razón Social", "Sector Comercial", "Teléfono", "Email", "Dirección"])
        self.layout.addWidget(self.table_widget)

        # Botones de acción
        self.load_button = QPushButton("Cargar Todos", self)
        self.load_button.clicked.connect(self.load_all_proveedores)
        self.export_button = QPushButton("Exportar como PDF", self)
        self.export_button.clicked.connect(self.export_to_pdf)
        self.layout.addWidget(self.load_button)
        self.layout.addWidget(self.export_button)

        # Establecer la conexión a la base de datos
        self.db_connection = pymysql.connect(
            host='localhost', user='root', password='123456789', database='peluqueria'
        )

        # Cargar todos los proveedores al iniciar
        self.load_all_proveedores()

        self.show()

    def search_proveedores(self):
        """Buscar proveedores por razón social o sector comercial."""
        search_text = self.search_bar.text()
        selected_column = self.column_selector.currentText()

        # Construir consulta con JOIN para obtener los datos de los proveedores
        column_map = {
            "Razón Social": "proveedores.razon_social",
            "Sector Comercial": "proveedores.sector_comercial",
        }

        if selected_column == "Todos":
            query = f"""
            SELECT * FROM proveedores
            WHERE razon_social LIKE '%{search_text}%' 
            OR sector_comercial LIKE '%{search_text}%'
            """
        else:
            query = f"""
            SELECT * FROM proveedores
            WHERE {column_map[selected_column]} LIKE '%{search_text}%'
            """

        try:
            with self.db_connection.cursor() as cursor:
                cursor.execute(query)
                results = cursor.fetchall()
                self.update_table(results)
        except Exception as e:
            self.show_error(f"Error al realizar la búsqueda: {e}")

    def load_all_proveedores(self):
        """Cargar todos los proveedores."""
        query = "SELECT * FROM proveedores"
        try:
            with self.db_connection.cursor() as cursor:
                cursor.execute(query)
                results = cursor.fetchall()
                self.update_table(results)
        except Exception as e:
            self.show_error(f"Error al cargar los proveedores: {e}")

    def update_table(self, data):
        """Actualizar la tabla con los resultados de la base de datos."""
        self.table_widget.setRowCount(len(data))
        for row, proveedor in enumerate(data):
            for col, value in enumerate(proveedor):
                self.table_widget.setItem(row, col, QTableWidgetItem(str(value)))

    def export_to_pdf(self):
        """Exportar la tabla de proveedores como un archivo PDF bien formateado con ajuste de ancho y paginación."""
        # Obtener el nombre del archivo para guardar
        file_path, _ = QFileDialog.getSaveFileName(self, "Guardar como PDF", "", "PDF Files (*.pdf)")
        if not file_path:
            return  # Si el usuario cancela, no hacemos nada

        # Crear documento PDF
        doc = SimpleDocTemplate(file_path, pagesize=letter)
        elements = []

        # Estilo para el título
        styles = getSampleStyleSheet()
        title_style = styles["Title"]
        title_style.textColor = colors.HexColor("#8B0000")  # Rojo oscuro
        title_style.fontName = "Helvetica-Bold"
        title_style.fontSize = 18

        # Agregar título al PDF
        title = Paragraph("Reporte de Proveedores", title_style)
        elements.append(title)
        elements.append(Paragraph("<br/>"))

        # Crear los datos de la tabla
        data = []
        headers = ["ID", "Razón Social", "Sector Comercial", "Teléfono", "Email", "Dirección"]
        data.append(headers)

        for row in range(self.table_widget.rowCount()):
            row_data = []
            for col in range(self.table_widget.columnCount()):
                value = self.table_widget.item(row, col).text() if self.table_widget.item(row, col) else ""
                row_data.append(value)
            data.append(row_data)

        # Crear la tabla
        table = Table(data)

        # Estilo de la tabla
        style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.red),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
        ])
        table.setStyle(style)

        # Agregar la tabla al documento
        elements.append(table)

        # Construir el documento PDF
        doc.build(elements)

        # Mensaje de éxito
        QMessageBox.information(self, "Éxito", "PDF exportado exitosamente!")

    def show_error(self, message):
        """Mostrar un mensaje de error."""
        error_dialog = QMessageBox(self)
        error_dialog.setIcon(QMessageBox.Icon.Critical)
        error_dialog.setText(message)
        error_dialog.setWindowTitle("Error")
        error_dialog.exec()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ProveedoresApp()
    sys.exit(app.exec())
