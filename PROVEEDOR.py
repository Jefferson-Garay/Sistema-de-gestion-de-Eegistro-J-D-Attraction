import sys
import pymysql
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import QFont, QIcon


class ProveedoresWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gestión de Proveedores")
        self.setGeometry(100, 100, 700, 500)
        self.setStyleSheet("background-color: #fff;")  # Fondo blanco

        # Establecer la conexión con la base de datos
        self.connection = self.verificar_conexion()

        if self.connection:
            self.cursor = self.connection.cursor()

        # Layout principal
        self.layout = QVBoxLayout()

        # Título de la ventana
        self.title_label = QLabel("Gestión de Proveedores")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet("""
            color: #333;
            font-size: 26px;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            font-weight: bold;
            margin-bottom: 20px;
        """)
        self.layout.addWidget(self.title_label)

        # Formulario para crear/editar proveedor
        self.form_layout = QVBoxLayout()
        
        self.razon_social_input = QLineEdit(self)
        self.razon_social_input.setPlaceholderText("Razón Social")
        self.razon_social_input.setStyleSheet(self.input_style())
        self.form_layout.addWidget(self.razon_social_input)
        
        self.sector_comercial_input = QLineEdit(self)
        self.sector_comercial_input.setPlaceholderText("Sector Comercial")
        self.sector_comercial_input.setStyleSheet(self.input_style())
        self.form_layout.addWidget(self.sector_comercial_input)
        
        self.telefono_input = QLineEdit(self)
        self.telefono_input.setPlaceholderText("Teléfono")
        self.telefono_input.setStyleSheet(self.input_style())
        self.form_layout.addWidget(self.telefono_input)

        self.email_input = QLineEdit(self)
        self.email_input.setPlaceholderText("Email")
        self.email_input.setStyleSheet(self.input_style())
        self.form_layout.addWidget(self.email_input)

        self.direccion_input = QLineEdit(self)
        self.direccion_input.setPlaceholderText("Dirección")
        self.direccion_input.setStyleSheet(self.input_style())
        self.form_layout.addWidget(self.direccion_input)

        self.layout.addLayout(self.form_layout)

        # Botones para gestionar proveedores
        self.button_layout = QHBoxLayout()
        
        self.add_button = QPushButton("Registrar Proveedor", self)
        self.add_button.setStyleSheet(self.button_style())
        self.add_button.setIcon(QIcon("add_icon.png"))  # Agrega tu icono aquí
        self.add_button.clicked.connect(self.register_proveedor)
        self.button_layout.addWidget(self.add_button)

        self.edit_button = QPushButton("Editar Proveedor", self)
        self.edit_button.setStyleSheet(self.button_style())
        self.edit_button.setIcon(QIcon("edit_icon.png"))  # Agrega tu icono aquí
        self.edit_button.clicked.connect(self.edit_proveedor)
        self.button_layout.addWidget(self.edit_button)

        self.delete_button = QPushButton("Eliminar Proveedor", self)
        self.delete_button.setStyleSheet(self.button_style())
        self.delete_button.setIcon(QIcon("delete_icon.png"))  # Agrega tu icono aquí
        self.delete_button.clicked.connect(self.delete_proveedor)
        self.button_layout.addWidget(self.delete_button)

        # Botón de limpiar
        self.clear_button = QPushButton("Limpiar", self)
        self.clear_button.setStyleSheet(self.button_style())
        self.clear_button.clicked.connect(self.clear_form_fields)
        self.button_layout.addWidget(self.clear_button)

        self.layout.addLayout(self.button_layout)

        # Tabla de proveedores (para mostrar los datos registrados)
        self.table = QTableWidget(self)
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Razón Social", "Sector Comercial", "Teléfono", "Email", "Dirección"])

        # Estilo para la tabla sin fondo
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: transparent;
                border: none;
                font-size: 14px;
            }
            QHeaderView::section {
                background-color: transparent;
                padding: 8px;
                font-weight: bold;
                border: none;
            }
            QTableWidget::item {
                padding: 10px;
                border-bottom: 1px solid #ddd;
            }
            QTableWidget::item:selected {
                background-color: #e60000;
                color: white;
            }
        """)

        # Permitir selección por fila
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        # Conectar la selección de la tabla a una función
        self.table.selectionModel().selectionChanged.connect(self.on_table_selection)

        self.layout.addWidget(self.table)

        # Mostrar la interfaz
        self.setLayout(self.layout)

        # Cargar los proveedores desde la base de datos
        self.load_proveedores()

    def input_style(self):
        """Define el estilo para los campos de entrada"""
        return """
            QLineEdit {
                background-color: transparent;
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 10px;
                font-size: 14px;
                margin-bottom: 10px;
            }
            QLineEdit:focus {
                border: 1px solid #e60000;
            }
        """

    def button_style(self):
        """Estilo para los botones"""
        return """
            QPushButton {
                background-color: #e60000;
                color: white;
                padding: 10px;
                font-size: 14px;
                border-radius: 5px;
                min-width: 150px;
                margin: 0 10px;
            }
            QPushButton:hover {
                background-color: #cc0000;
            }
        """

    def verificar_conexion(self):
        """Verifica la conexión con la base de datos MySQL."""
        try:
            # Conexión a la base de datos
            conexion = pymysql.connect(
                host='localhost',
                user='root',  # Cambia esto según tu configuración
                password='123456789',  # Cambia según tu contraseña
                database='peluqueria'  # Nombre de tu base de datos
            )
            print("Conexión exitosa a la base de datos.")
            return conexion
        except pymysql.MySQLError as e:
            print(f"Error al conectar a la base de datos: {e}")
            return None

    def load_proveedores(self):
        """Cargar los datos de proveedores desde la base de datos a la tabla."""
        if self.connection:
            self.cursor.execute("SELECT razon_social, sector_comercial, telefono, email, direccion FROM proveedores")
            proveedores = self.cursor.fetchall()
            self.table.setRowCount(len(proveedores))
            for row, proveedor in enumerate(proveedores):
                for col, data in enumerate(proveedor):
                    self.table.setItem(row, col, QTableWidgetItem(str(data)))

    def on_table_selection(self):
        """Cuando se selecciona una fila, muestra los datos en los campos de texto."""
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            # Obtener los valores de la fila seleccionada
            razon_social = self.table.item(selected_row, 0).text()
            sector_comercial = self.table.item(selected_row, 1).text()
            telefono = self.table.item(selected_row, 2).text()
            email = self.table.item(selected_row, 3).text()
            direccion = self.table.item(selected_row, 4).text()

            # Colocar los valores en los campos de texto
            self.razon_social_input.setText(razon_social)
            self.sector_comercial_input.setText(sector_comercial)
            self.telefono_input.setText(telefono)
            self.email_input.setText(email)
            self.direccion_input.setText(direccion)

    def register_proveedor(self):
        """Registrar un nuevo proveedor en la base de datos."""
        razon_social = self.razon_social_input.text()
        sector_comercial = self.sector_comercial_input.text()
        telefono = self.telefono_input.text()
        email = self.email_input.text()
        direccion = self.direccion_input.text()

        if self.connection:
            query = """
            INSERT INTO proveedores (razon_social, sector_comercial, telefono, email, direccion) 
            VALUES (%s, %s, %s, %s, %s)
            """
            self.cursor.execute(query, (razon_social, sector_comercial, telefono, email, direccion))
            self.connection.commit()

        # Limpiar los campos de entrada
        self.clear_form_fields()

        # Actualizar la tabla
        self.load_proveedores()

    def edit_proveedor(self):
        """Editar un proveedor seleccionado en la tabla."""
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            razon_social = self.razon_social_input.text()
            sector_comercial = self.sector_comercial_input.text()
            telefono = self.telefono_input.text()
            email = self.email_input.text()
            direccion = self.direccion_input.text()

            if self.connection:
                query = """
                UPDATE proveedores
                SET razon_social = %s, sector_comercial = %s, telefono = %s, email = %s, direccion = %s
                WHERE razon_social = %s
                """
                self.cursor.execute(query, (razon_social, sector_comercial, telefono, email, direccion, razon_social))
                self.connection.commit()

            # Limpiar los campos de entrada
            self.clear_form_fields()

            # Actualizar la tabla
            self.load_proveedores()

    def delete_proveedor(self):
        """Eliminar un proveedor seleccionado en la tabla."""
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            razon_social = self.razon_social_input.text()

            if self.connection:
                query = "DELETE FROM proveedores WHERE razon_social = %s"
                self.cursor.execute(query, (razon_social,))
                self.connection.commit()

            # Limpiar los campos de entrada
            self.clear_form_fields()

            # Actualizar la tabla
            self.load_proveedores()

    def clear_form_fields(self):
        """Limpiar los campos de entrada."""
        self.razon_social_input.clear()
        self.sector_comercial_input.clear()
        self.telefono_input.clear()
        self.email_input.clear()
        self.direccion_input.clear()
    def show_window(self):
        """Mostrar la ventana de forma modal"""
        self.setModal(True)
        self.showMaximized()# La ventana será modal
        self.exec()  # Usamos exec() aquí porque es un QDialog
