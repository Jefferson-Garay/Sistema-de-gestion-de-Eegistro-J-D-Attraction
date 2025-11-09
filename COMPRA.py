import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem, QLabel, QLineEdit, QDialog,
    QGridLayout, QMessageBox, QTabWidget
)
import pymysql


# Conexión a MySQL
def connect_db():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="123456789",
        database="peluqueria"
    )


# Ventana de selección genérica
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
class RegistroCompras(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Registro de Compras")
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
            QLineEdit, QTableWidget {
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

        # Tabs
        self.tabs = QTabWidget(self)
        self.setCentralWidget(self.tabs)

        # Tab 1: Registrar Compra
        self.tab_register = QWidget()
        self.tabs.addTab(self.tab_register, "Registrar Compra")
        self.init_register_tab()

        # Tab 2: Buscar Compra
        self.tab_search = QWidget()
        self.tabs.addTab(self.tab_search, "Buscar Compra")
        self.init_search_tab()

    def init_register_tab(self):
        layout = QVBoxLayout(self.tab_register)

        # Proveedor
        proveedor_layout = QGridLayout()
        proveedor_label = QLabel("Datos del Proveedor")
        layout.addWidget(proveedor_label)

        self.id_proveedor = QLineEdit()
        self.razon_social = QLineEdit()

        self.id_proveedor.setPlaceholderText("ID Proveedor")
        self.razon_social.setPlaceholderText("Razón Social")

        proveedor_layout.addWidget(QLabel("ID Proveedor"), 0, 0)
        proveedor_layout.addWidget(self.id_proveedor, 0, 1)
        proveedor_layout.addWidget(QLabel("Razón Social"), 1, 0)
        proveedor_layout.addWidget(self.razon_social, 1, 1)

        buscar_proveedor_btn = QPushButton("Buscar Proveedor")
        buscar_proveedor_btn.clicked.connect(self.select_proveedor)
        proveedor_layout.addWidget(buscar_proveedor_btn, 0, 2)

        layout.addLayout(proveedor_layout)

        # Productos
        producto_layout = QGridLayout()
        producto_label = QLabel("Datos del Producto")
        layout.addWidget(producto_label)

        self.id_producto = QLineEdit()
        self.nombre_producto = QLineEdit()
        self.precio_producto = QLineEdit()
        self.cantidad_producto = QLineEdit()

        self.id_producto.setPlaceholderText("ID Producto")
        self.nombre_producto.setPlaceholderText("Nombre")
        self.precio_producto.setPlaceholderText("Precio")
        self.cantidad_producto.setPlaceholderText("Cantidad")

        producto_layout.addWidget(QLabel("ID Producto"), 0, 0)
        producto_layout.addWidget(self.id_producto, 0, 1)
        producto_layout.addWidget(QLabel("Nombre"), 1, 0)
        producto_layout.addWidget(self.nombre_producto, 1, 1)
        producto_layout.addWidget(QLabel("Precio"), 2, 0)
        producto_layout.addWidget(self.precio_producto, 2, 1)
        producto_layout.addWidget(QLabel("Cantidad"), 3, 0)
        producto_layout.addWidget(self.cantidad_producto, 3, 1)

        buscar_producto_btn = QPushButton("Buscar Producto")
        buscar_producto_btn.clicked.connect(self.select_producto)
        producto_layout.addWidget(buscar_producto_btn, 0, 2)

        layout.addLayout(producto_layout)

        # Tabla dinámica
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Nombre", "Precio", "Cantidad"])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.table)

        # Botones
        buttons_layout = QHBoxLayout()

        agregar_btn = QPushButton("Agregar")
        agregar_btn.clicked.connect(self.add_producto)
        buttons_layout.addWidget(agregar_btn)

        eliminar_btn = QPushButton("Eliminar Fila")
        eliminar_btn.clicked.connect(self.delete_selected_row)
        buttons_layout.addWidget(eliminar_btn)

        limpiar_btn = QPushButton("Limpiar")
        limpiar_btn.clicked.connect(self.clear_form)
        buttons_layout.addWidget(limpiar_btn)

        grabar_btn = QPushButton("Grabar")
        grabar_btn.clicked.connect(self.save_compra)
        buttons_layout.addWidget(grabar_btn)

        layout.addLayout(buttons_layout)

    def init_search_tab(self):
        layout = QVBoxLayout(self.tab_search)

        # Tabla de proveedores
        self.provider_table = QTableWidget()
        self.provider_table.setColumnCount(2)
        self.provider_table.setHorizontalHeaderLabels(["ID Proveedor", "Razón Social"])
        self.provider_table.cellClicked.connect(self.load_provider_purchases)
        layout.addWidget(self.provider_table)

        # Tabla de productos comprados
        self.product_table = QTableWidget()
        self.product_table.setColumnCount(4)
        self.product_table.setHorizontalHeaderLabels(["ID Producto", "Nombre", "Cantidad", "Precio Unitario"])
        layout.addWidget(self.product_table)

        self.load_providers()

    def load_providers(self):
        conn = connect_db()
        cursor = conn.cursor()
        query = "SELECT id_proveedor, razon_social FROM Proveedores"
        cursor.execute(query)
        providers = cursor.fetchall()
        conn.close()

        self.provider_table.setRowCount(len(providers))
        for i, provider in enumerate(providers):
            for j, value in enumerate(provider):
                self.provider_table.setItem(i, j, QTableWidgetItem(str(value)))

    def load_provider_purchases(self, row, column):
        id_proveedor = self.provider_table.item(row, 0).text()

        conn = connect_db()
        cursor = conn.cursor()
        query = """
            SELECT P.id_producto, P.nombre, DC.cantidad, DC.precio_unitario
            FROM Detalle_Compra DC
            JOIN Productos P ON DC.id_producto = P.id_producto
            JOIN Compras C ON DC.id_compra = C.id_compra
            WHERE C.id_proveedor = %s
        """
        cursor.execute(query, (id_proveedor,))
        products = cursor.fetchall()
        conn.close()

        self.product_table.setRowCount(len(products))
        for i, product in enumerate(products):
            for j, value in enumerate(product):
                self.product_table.setItem(i, j, QTableWidgetItem(str(value)))

    def select_proveedor(self):
        dialog = GenericDialog("Proveedores", ["id_proveedor", "razon_social"], self)
        if dialog.exec():
            self.id_proveedor.setText(dialog.selected_item[0])
            self.razon_social.setText(dialog.selected_item[1])

    def select_producto(self):
        dialog = GenericDialog("Productos", ["id_producto", "nombre", "precio"], self)
        if dialog.exec():
            self.id_producto.setText(dialog.selected_item[0])
            self.nombre_producto.setText(dialog.selected_item[1])
            self.precio_producto.setText(dialog.selected_item[2])

    def add_producto(self):
        if not self.id_producto.text() or not self.cantidad_producto.text():
            QMessageBox.warning(self, "Advertencia", "Debe seleccionar un producto y especificar la cantidad.")
            return
        if not self.cantidad_producto.text().isdigit() or int(self.cantidad_producto.text()) <= 0:
            QMessageBox.warning(self, "Error", "La cantidad debe ser un número mayor a cero.")
            return

        id_producto = self.id_producto.text()
        nombre = self.nombre_producto.text()
        precio = float(self.precio_producto.text())
        cantidad = int(self.cantidad_producto.text())

        row_position = self.table.rowCount()
        self.table.insertRow(row_position)
        self.table.setItem(row_position, 0, QTableWidgetItem(id_producto))
        self.table.setItem(row_position, 1, QTableWidgetItem(nombre))
        self.table.setItem(row_position, 2, QTableWidgetItem(str(precio)))
        self.table.setItem(row_position, 3, QTableWidgetItem(str(cantidad)))

        # Limpiar los campos del producto
        self.id_producto.clear()
        self.nombre_producto.clear()
        self.precio_producto.clear()
        self.cantidad_producto.clear()

    def delete_selected_row(self):
        selected_row = self.table.currentRow()
        if selected_row >= 0:
            confirm = QMessageBox.question(
                self, "Eliminar Fila",
                "¿Está seguro de que desea eliminar esta fila?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if confirm == QMessageBox.StandardButton.Yes:
                self.table.removeRow(selected_row)
        else:
            QMessageBox.warning(self, "Advertencia", "Debe seleccionar una fila para eliminar.")

    def clear_form(self):
        self.id_proveedor.clear()
        self.razon_social.clear()
        self.id_producto.clear()
        self.nombre_producto.clear()
        self.precio_producto.clear()
        self.cantidad_producto.clear()
        self.table.setRowCount(0)

    def save_compra(self):
        if not self.id_proveedor.text():
            QMessageBox.warning(self, "Advertencia", "Debe seleccionar un proveedor antes de grabar.")
            return
        if self.table.rowCount() == 0:
            QMessageBox.warning(self, "Advertencia", "Debe agregar al menos un producto antes de grabar.")
            return

        conn = connect_db()
        cursor = conn.cursor()

        # Registrar compra
        query_compra = "INSERT INTO Compras (id_proveedor, total) VALUES (%s, %s)"
        total = sum(
            float(self.table.item(row, 2).text()) * int(self.table.item(row, 3).text())
            for row in range(self.table.rowCount())
        )
        cursor.execute(query_compra, (self.id_proveedor.text(), total))
        id_compra = cursor.lastrowid

        # Registrar detalle de compra
        query_detalle = "INSERT INTO Detalle_Compra (id_compra, id_producto, cantidad, precio_unitario) VALUES (%s, %s, %s, %s)"
        for row in range(self.table.rowCount()):
            id_producto = self.table.item(row, 0).text()
            cantidad = self.table.item(row, 3).text()
            precio = self.table.item(row, 2).text()

            cursor.execute(query_detalle, (id_compra, id_producto, cantidad, precio))

            # Actualizar stock del producto
            query_update_stock = "UPDATE Productos SET cantidad_stock = cantidad_stock + %s WHERE id_producto = %s"
            cursor.execute(query_update_stock, (cantidad, id_producto))

        conn.commit()
        conn.close()

        QMessageBox.information(self, "Éxito", "La compra se registró correctamente.")
        self.clear_form()


# Main
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RegistroCompras()
    window.show()
    sys.exit(app.exec())
