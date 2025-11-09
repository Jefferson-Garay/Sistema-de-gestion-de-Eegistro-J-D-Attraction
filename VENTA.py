import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem, QLabel, QLineEdit, QComboBox,
    QDialog, QGridLayout, QMessageBox, QTabWidget
)
from PyQt6.QtCore import Qt
import pymysql


# Conexión a MySQL
def connect_db():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="123456789",
        database="peluqueria" 
    )

# Ventana de selección genérica (Clientes, Productos, Servicios)
class GenericDialog(QDialog):
    def __init__(self, table_name, columns, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Seleccionar {table_name}")
        self.layout = QVBoxLayout(self)

        # Tabla para mostrar datos
        self.table = QTableWidget(self)
        self.layout.addWidget(self.table)

        self.table_name = table_name
        self.columns = columns

        # Cargar datos
        self.load_data()

        self.table.cellDoubleClicked.connect(self.select_item)

    def load_data(self):
        conn = connect_db()
        cursor = conn.cursor()
        query = f"SELECT {', '.join(self.columns)} FROM {self.table_name}"
        cursor.execute(query)
        data = cursor.fetchall()
        conn.close()

        self.table.setRowCount(len(data))
        self.table.setColumnCount(len(self.columns))
        self.table.setHorizontalHeaderLabels(self.columns)

        for i, row in enumerate(data):
            for j, value in enumerate(row):
                self.table.setItem(i, j, QTableWidgetItem(str(value)))

    def select_item(self, row, column):
        self.selected_item = [
            self.table.item(row, col).text() for col in range(self.table.columnCount())
        ]
        self.accept()


# Ventana principal
class VentaWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Registro de Ventas - Attraction J&D")
        self.setGeometry(100, 100, 800, 600)
        self.setStyleSheet("""
            QMainWindow {
                background-color: white;
            }
            QLabel {
                color: red;
                font-size: 14px;
                font-weight: bold;
            }
            QLineEdit, QComboBox, QTableWidget {
                border: 1px solid red;
                border-radius: 5px;
                padding: 5px;
                font-size: 14px;
            }
            QPushButton {
                background-color: red;
                color: white;
                font-size: 14px;
                border: none;
                border-radius: 5px;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #cc0000;
            }
            QTableWidget {
                gridline-color: red;
                selection-background-color: #ffeeee;
                selection-color: black;
            }
        """)
        # Continuar con el resto del código
        
        self.tabs = QTabWidget(self)
        self.setCentralWidget(self.tabs)

        self.tab_register = QWidget()
        self.tabs.addTab(self.tab_register, "Registrar Venta")
        self.init_register_tab()

        self.tab_search = QWidget()
        self.tabs.addTab(self.tab_search, "Buscar Venta")
        self.init_search_tab()

    def init_register_tab(self):
        layout = QVBoxLayout(self.tab_register)
        cliente_layout = QGridLayout()

        cliente_label = QLabel("Datos del Cliente")
        layout.addWidget(cliente_label)

        self.id_cliente = QLineEdit()
        self.nombre_cliente = QLineEdit()
        self.apellido_cliente = QLineEdit()

        self.id_cliente.setPlaceholderText("ID Cliente")
        self.nombre_cliente.setPlaceholderText("Nombre")
        self.apellido_cliente.setPlaceholderText("Apellido")

        cliente_layout.addWidget(QLabel("ID Cliente"), 0, 0)
        cliente_layout.addWidget(self.id_cliente, 0, 1)
        cliente_layout.addWidget(QLabel("Nombre"), 1, 0)
        cliente_layout.addWidget(self.nombre_cliente, 1, 1)
        cliente_layout.addWidget(QLabel("Apellido"), 2, 0)
        cliente_layout.addWidget(self.apellido_cliente, 2, 1)

        buscar_cliente_btn = QPushButton("Seleccionar Cliente")
        buscar_cliente_btn.clicked.connect(self.select_client)
        cliente_layout.addWidget(buscar_cliente_btn, 0, 2)

        layout.addLayout(cliente_layout)

        # Productos y servicios
        producto_layout = QGridLayout()
        producto_label = QLabel("Datos del Producto/Servicio")
        layout.addWidget(producto_label)

        self.tipo_item = QComboBox()
        self.tipo_item.addItems(["Producto", "Servicio"])
        self.id_item = QLineEdit()
        self.descripcion_item = QLineEdit()
        self.precio_item = QLineEdit()
        self.cantidad_item = QLineEdit()

        self.id_item.setPlaceholderText("ID")
        self.descripcion_item.setPlaceholderText("Descripción")
        self.precio_item.setPlaceholderText("Precio")
        self.cantidad_item.setPlaceholderText("Cantidad")

        producto_layout.addWidget(QLabel("Tipo"), 0, 0)
        producto_layout.addWidget(self.tipo_item, 0, 1)
        producto_layout.addWidget(QLabel("ID"), 1, 0)
        producto_layout.addWidget(self.id_item, 1, 1)
        producto_layout.addWidget(QLabel("Descripción"), 2, 0)
        producto_layout.addWidget(self.descripcion_item, 2, 1)
        producto_layout.addWidget(QLabel("Precio"), 3, 0)
        producto_layout.addWidget(self.precio_item, 3, 1)
        producto_layout.addWidget(QLabel("Cantidad"), 4, 0)
        producto_layout.addWidget(self.cantidad_item, 4, 1)

        buscar_item_btn = QPushButton("Seleccionar Producto/Servicio")
        buscar_item_btn.clicked.connect(self.select_item)
        producto_layout.addWidget(buscar_item_btn, 0, 2)

        layout.addLayout(producto_layout)

        # Tabla dinámica
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Descripción", "Tipo", "Precio", "Cantidad"])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.table)

        # Botones
        buttons_layout = QHBoxLayout()
        
        agregar_btn = QPushButton("Agregar")
        agregar_btn.clicked.connect(self.add_item)  # Conexión al método add_item
        buttons_layout.addWidget(agregar_btn)

        eliminar_btn = QPushButton("Eliminar")
        eliminar_btn.clicked.connect(self.delete_selected_row)  # Conexión al método delete_selected_row
        buttons_layout.addWidget(eliminar_btn)

        grabar_btn = QPushButton("Grabar")
        grabar_btn.clicked.connect(self.save_sale)  # Conexión al método save_sale
        buttons_layout.addWidget(grabar_btn)

        limpiar_btn = QPushButton("Limpiar")
        limpiar_btn.clicked.connect(self.clear_form)  # Conexión al método clear_form
        buttons_layout.addWidget(limpiar_btn)

        layout.addLayout(buttons_layout)

    def delete_selected_row(self):
        """
        Elimina la fila seleccionada en la tabla dinámica.
        """
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            confirm = QMessageBox.question(
                self, "Eliminar Fila",
                "¿Estás seguro de que deseas eliminar esta fila?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if confirm == QMessageBox.StandardButton.Yes:
                self.table.removeRow(selected_row)
                QMessageBox.information(self, "Fila Eliminada", "La fila ha sido eliminada correctamente.")
        else:
            QMessageBox.warning(self, "Advertencia", "Selecciona una fila para eliminar.")
        
    
    def select_client(self):
        dialog = GenericDialog("Clientes", ["id_cliente", "nombre", "apellido", "telefono"], self)
        if dialog.exec():
            self.id_cliente.setText(dialog.selected_item[0])
            self.nombre_cliente.setText(dialog.selected_item[1])
            self.apellido_cliente.setText(dialog.selected_item[2])

    def select_item(self):
        table_name = "Productos" if self.tipo_item.currentText() == "Producto" else "Servicios"
        columns = ["id_producto", "nombre", "precio"] if table_name == "Productos" else ["id_servicio", "nombre", "precio"]
        dialog = GenericDialog(table_name, columns, self)
        if dialog.exec():
            self.id_item.setText(dialog.selected_item[0])
            self.descripcion_item.setText(dialog.selected_item[1])
            self.precio_item.setText(dialog.selected_item[2])

    def add_item(self):
        # Validar que la cantidad ingresada sea válida
        if not self.cantidad_item.text().isdigit() or int(self.cantidad_item.text()) <= 0:
            QMessageBox.warning(self, "Error", "La cantidad debe ser un número válido mayor a cero.")
            return

        # Obtener los valores del nuevo ítem
        id_item = self.id_item.text()
        tipo = self.tipo_item.currentText()
        cantidad = int(self.cantidad_item.text())
        descripcion = self.descripcion_item.text()
        precio = float(self.precio_item.text())

        # Verificar si el ítem ya está en la tabla
        for row in range(self.table.rowCount()):
            existing_id = self.table.item(row, 0).text()
            existing_tipo = self.table.item(row, 2).text()

            if existing_id == id_item and existing_tipo == tipo:
                # Si el ítem ya existe, actualizar la cantidad
                existing_cantidad = int(self.table.item(row, 4).text())
                nueva_cantidad = existing_cantidad + cantidad
                self.table.setItem(row, 4, QTableWidgetItem(str(nueva_cantidad)))
                QMessageBox.information(self, "Actualización", "La cantidad se ha actualizado correctamente.")
                self.clear_item_fields()
                return

        # Si el ítem no existe, agregarlo como nueva fila
        row_position = self.table.rowCount()
        self.table.insertRow(row_position)
        self.table.setItem(row_position, 0, QTableWidgetItem(id_item))
        self.table.setItem(row_position, 1, QTableWidgetItem(descripcion))
        self.table.setItem(row_position, 2, QTableWidgetItem(tipo))
        self.table.setItem(row_position, 3, QTableWidgetItem(str(precio)))
        self.table.setItem(row_position, 4, QTableWidgetItem(str(cantidad)))

        # Limpiar los campos después de agregar
        self.clear_item_fields()


    def save_sale(self):
        conn = connect_db()
        cursor = conn.cursor()

        # Insertar en tabla Ventas
        query_venta = "INSERT INTO Ventas (id_cliente, total) VALUES (%s, %s)"
        total = sum(
            float(self.table.item(row, 3).text()) * int(self.table.item(row, 4).text())
            for row in range(self.table.rowCount())
        )
        cursor.execute(query_venta, (self.id_cliente.text(), total))
        id_venta = cursor.lastrowid

        # Insertar en tabla Detalle_Venta
        query_detalle = "INSERT INTO Detalle_Venta (id_venta, id_producto, id_servicio, cantidad, precio_unitario) VALUES (%s, %s, %s, %s, %s)"
        for row in range(self.table.rowCount()):
            id_item = self.table.item(row, 0).text()
            tipo = self.table.item(row, 2).text()
            cantidad = self.table.item(row, 4).text()
            precio = self.table.item(row, 3).text()

            id_producto = id_item if tipo == "Producto" else None
            id_servicio = id_item if tipo == "Servicio" else None

            cursor.execute(query_detalle, (id_venta, id_producto, id_servicio, cantidad, precio))

        conn.commit()
        conn.close()

        QMessageBox.information(self, "Éxito", "La venta se registró correctamente.")
        self.clear_form()

    def clear_item_fields(self):
        self.id_item.clear()
        self.descripcion_item.clear()
        self.precio_item.clear()
        self.cantidad_item.clear()

    def clear_form(self):
        self.id_cliente.clear()
        self.nombre_cliente.clear()
        self.apellido_cliente.clear()
        self.table.setRowCount(0)

    def init_search_tab(self):
        layout = QVBoxLayout(self.tab_search)

        # Sección para buscar cliente
        search_layout = QHBoxLayout()
        search_label = QLabel("Buscar Cliente:")
        self.search_field = QLineEdit()
        self.search_field.textChanged.connect(self.search_client)  # Conectar búsqueda dinámica
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_field)
        layout.addLayout(search_layout)

        # Tabla de clientes
        self.client_table = QTableWidget()
        self.client_table.setColumnCount(3)
        self.client_table.setHorizontalHeaderLabels(["ID Cliente", "Nombre", "Apellido"])
        self.client_table.cellClicked.connect(self.load_client_purchases)
        layout.addWidget(self.client_table)

        # Tabla de compras del cliente seleccionado
        purchase_label = QLabel("Compras del Cliente")
        layout.addWidget(purchase_label)

        self.purchase_table = QTableWidget()
        self.purchase_table.setColumnCount(5)
        self.purchase_table.setHorizontalHeaderLabels(
            ["ID Venta", "Producto/Servicio", "Fecha", "Cantidad", "Precio Total"]
        )
        layout.addWidget(self.purchase_table)

    def search_client(self):
        """
        Realiza la búsqueda dinámica de clientes y los muestra en la tabla de clientes.
        """
        conn = connect_db()
        cursor = conn.cursor()
        query = "SELECT id_cliente, nombre, apellido FROM Clientes WHERE nombre LIKE %s OR apellido LIKE %s"
        search_text = f"%{self.search_field.text()}%"
        cursor.execute(query, (search_text, search_text))
        clients = cursor.fetchall()
        conn.close()

        self.client_table.setRowCount(len(clients))
        for i, client in enumerate(clients):
            for j, value in enumerate(client):
                self.client_table.setItem(i, j, QTableWidgetItem(str(value)))

    def load_client_purchases(self, row, column):
        """
        Carga las compras realizadas por el cliente seleccionado.
        """
        id_cliente = self.client_table.item(row, 0).text()  # Obtener el ID del cliente seleccionado

        conn = connect_db()
        cursor = conn.cursor()

        # Consulta para obtener las ventas realizadas por el cliente
        query = """
            SELECT V.id_venta, 
                   COALESCE(P.nombre, S.nombre) AS descripcion, 
                   V.fecha_venta, 
                   DV.cantidad, 
                   DV.precio_unitario * DV.cantidad AS total
            FROM Ventas V
            LEFT JOIN Detalle_Venta DV ON V.id_venta = DV.id_venta
            LEFT JOIN Productos P ON DV.id_producto = P.id_producto
            LEFT JOIN Servicios S ON DV.id_servicio = S.id_servicio
            WHERE V.id_cliente = %s
        """
        cursor.execute(query, (id_cliente,))
        purchases = cursor.fetchall()
        conn.close()

        self.purchase_table.setRowCount(len(purchases))
        for i, purchase in enumerate(purchases):
            for j, value in enumerate(purchase):
                self.purchase_table.setItem(i, j, QTableWidgetItem(str(value)))

    def show_window(self):
        """Mostrar la ventana de forma modal"""
        self.setModal(True)
        self.showMaximized()# La ventana será modal
        self.exec()


