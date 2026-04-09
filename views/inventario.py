from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QSpinBox, QDoubleSpinBox, QDateEdit, 
                               QComboBox, QPushButton, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QMessageBox, QGroupBox, QFormLayout)
from PySide6.QtCore import Qt, QDate
from PySide6 import QtSvg
from pymongo import MongoClient

url_mongo = "mongodb+srv://joelquesada2004_db_user:EEfClz94a63elDt3@clustertest.tohdx3b.mongodb.net/?appName=Clustertest"

class InventarioView(QWidget):
    def __init__(self):
        super().__init__()
        
        # Conexión a MongoDB
        try:
            self.client = MongoClient(url_mongo)
            self.db = self.client["PorkToYou"]
            self.collection = self.db["inventario"]
        except Exception as e:
            print(f"Error conectando a MongoDB: {e}")
            self.collection = None

        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        main_layout = QHBoxLayout(self)
        
        # Panel izquierdo para el formulario de registro
        form_panel = QWidget()
        form_panel.setMaximumWidth(400)
        form_layout = QVBoxLayout(form_panel)
        
        # Título
        title_label = QLabel("🐽 Registro de Lotes")
        title_label.setStyleSheet("font-size: 22px; font-weight: bold; margin-bottom: 10px; color: #ffffff;")
        form_layout.addWidget(title_label)
        
        # Grupo del Formulario
        group_box = QGroupBox("Detalles del Lote (Etapa Post-Destete)")
        group_box.setStyleSheet("QGroupBox { color: #ffffff; font-weight: bold; border: 1px solid #555; margin-top: 10px; padding-top: 15px; }")
        group_layout = QFormLayout(group_box)
        group_layout.setLabelAlignment(Qt.AlignRight)
        
        input_style = "background-color: #3b3b3b; color: white; border: 1px solid #555; padding: 5px; border-radius: 3px;"
        
        # Campos del formulario
        self.input_fecha = QDateEdit()
        self.input_fecha.setStyleSheet(input_style)
        self.input_fecha.setCalendarPopup(True)
        self.input_fecha.setDate(QDate.currentDate())
        
        self.input_lote = QLineEdit()
        self.input_lote.setStyleSheet(input_style)
        self.input_lote.setPlaceholderText("Ej: LOTE-001")
        
        self.input_edad = QSpinBox()
        self.input_edad.setStyleSheet(input_style)
        self.input_edad.setButtonSymbols(QSpinBox.NoButtons)
        self.input_edad.setSuffix(" semanas")
        self.input_edad.setRange(1, 150)
        
        self.input_peso = QDoubleSpinBox()
        self.input_peso.setStyleSheet(input_style)
        self.input_peso.setButtonSymbols(QDoubleSpinBox.NoButtons)
        self.input_peso.setSuffix(" kg")
        self.input_peso.setRange(0.1, 500.0)
        self.input_peso.setDecimals(2)
        
        self.input_etapa = QComboBox()
        self.input_etapa.setStyleSheet(input_style)
        self.input_etapa.addItems(["Destete", "Desarrollo", "Engorde", "Finalización"])
        
        # Agregar al layout
        label_style = "color: white;"
        
        lbl_fecha = QLabel("Fecha de Ingreso:")
        lbl_fecha.setStyleSheet(label_style)
        group_layout.addRow(lbl_fecha, self.input_fecha)
        
        lbl_lote = QLabel("Número de Lote:")
        lbl_lote.setStyleSheet(label_style)
        group_layout.addRow(lbl_lote, self.input_lote)
        
        lbl_edad = QLabel("Edad promedio:")
        lbl_edad.setStyleSheet(label_style)
        group_layout.addRow(lbl_edad, self.input_edad)
        
        lbl_peso = QLabel("Peso promedio:")
        lbl_peso.setStyleSheet(label_style)
        group_layout.addRow(lbl_peso, self.input_peso)
        
        lbl_etapa = QLabel("Etapa Productiva:")
        lbl_etapa.setStyleSheet(label_style)
        group_layout.addRow(lbl_etapa, self.input_etapa)
        
        form_layout.addWidget(group_box)
        
        # Botón Registrar
        self.btn_registrar = QPushButton("📝 Guardar / Actualizar Lote")
        self.btn_registrar.setStyleSheet("""
            QPushButton {
                background-color: #27ae60; 
                color: white; 
                font-weight: bold; 
                padding: 12px;
                border-radius: 5px;
                margin-top: 15px;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
        """)
        self.btn_registrar.clicked.connect(self.registrar_lote)
        form_layout.addWidget(self.btn_registrar)
        form_layout.addStretch()
        
        table_panel = QWidget()
        table_layout = QVBoxLayout(table_panel)
        
        table_title = QLabel("📋 Control de Inventario y Trazabilidad")
        table_title.setStyleSheet("font-size: 22px; font-weight: bold; margin-bottom: 10px; color: #ffffff;")
        table_layout.addWidget(table_title)
        
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Fecha", "Lote", "Edad (sem)", "Peso (kg)", "Etapa"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #3b3b3b; 
                color: white;
                gridline-color: #555;
                font-size: 14px;
            }
            QHeaderView::section {
                background-color: #2c3e50;
                color: white;
                padding: 5px;
                font-weight: bold;
                border: 1px solid #555;
            }
        """)
        table_layout.addWidget(self.table)
        
        main_layout.addWidget(form_panel)
        main_layout.addWidget(table_panel)
        
        self.setStyleSheet("background-color: #2B2A2A;")
        
    def registrar_lote(self):
        if not self.input_lote.text().strip():
            QMessageBox.warning(self, "Error", "El número de lote es obligatorio.")
            return
            
        lote_data = {
            "fecha_ingreso": self.input_fecha.date().toString(Qt.ISODate),
            "numero_lote": self.input_lote.text().strip(),
            "edad_semanas": self.input_edad.value(),
            "peso_promedio": self.input_peso.value(),
            "etapa_productiva": self.input_etapa.currentText()
        }
        
        if self.collection is not None:
            try:
                result = self.collection.update_one(
                    {"numero_lote": lote_data["numero_lote"]},
                    {"$set": lote_data},
                    upsert=True
                )
                
                if result.matched_count > 0:
                    msg = "Lote actualizado correctamente en la base de datos."
                else:
                    msg = "Nuevo lote registrado correctamente en la base de datos."
                    
                QMessageBox.information(self, "Éxito", msg)
                self.limpiar_formulario()
                self.load_data()
            except Exception as e:
                QMessageBox.critical(self, "Error BD", f"Hubo un error al guardar/actualizar en MongoDB: {e}")
        else:
            QMessageBox.warning(self, "Modo Offline", "No hay conexión a la base de datos MongoDB. Verifique su conexión a internet o sus credenciales.")

    def limpiar_formulario(self):
        self.input_fecha.setDate(QDate.currentDate())
        self.input_lote.clear()
        self.input_edad.setValue(1)
        self.input_peso.setValue(0.1)
        self.input_etapa.setCurrentIndex(0)
        
    def load_data(self):
        if self.collection is None:
            return
            
        try:
            records = list(self.collection.find())
            self.table.setRowCount(len(records))
            
            for row, record in enumerate(records):
                self.table.setItem(row, 0, QTableWidgetItem(str(record.get("fecha_ingreso", ""))))
                self.table.setItem(row, 1, QTableWidgetItem(str(record.get("numero_lote", ""))))
                self.table.setItem(row, 2, QTableWidgetItem(str(record.get("edad_semanas", ""))))
                self.table.setItem(row, 3, QTableWidgetItem(str(record.get("peso_promedio", ""))))
                self.table.setItem(row, 4, QTableWidgetItem(str(record.get("etapa_productiva", ""))))
        except Exception as e:
            print(f"Error cargando datos desde MongoDB: {e}")
