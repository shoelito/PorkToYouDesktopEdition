from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QSpinBox, QDoubleSpinBox, QDateEdit, 
                               QComboBox, QPushButton, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QMessageBox, QGroupBox, QFormLayout, 
                               QTabWidget, QTextEdit)
from PySide6.QtCore import Qt, QDate
from pymongo import MongoClient

url_mongo = "mongodb+srv://joelquesada2004_db_user:EEfClz94a63elDt3@clustertest.tohdx3b.mongodb.net/?appName=Clustertest"

class FoodView(QWidget):
    def __init__(self):
        super().__init__()
        
        # Conexión a MongoDB
        try:
            self.client = MongoClient(url_mongo)
            self.db = self.client["PorkToYou"]
            self.col_food = self.db["alimentacion"]
            self.col_health = self.db["sanidad"]
            self.col_inventario = self.db["inventario"]
        except Exception as e:
            print(f"Error conectando a MongoDB en FoodView: {e}")
            self.col_food = None
            self.col_health = None
            self.col_inventario = None

        self.setup_ui()
        
    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: 1px solid #555; background: #2B2A2A; border-radius: 4px; }
            QTabBar::tab { background: #3b3b3b; color: white; padding: 10px 20px; border: 1px solid #555; border-top-left-radius: 4px; border-top-right-radius: 4px;}
            QTabBar::tab:selected { background: #27ae60; font-weight: bold; border-bottom-color: #27ae60; }
            QTabBar::tab:hover:!selected { background: #444; }
        """)
        
        self.tab_alimentacion = QWidget()
        self.tab_sanidad = QWidget()
        
        self.tabs.addTab(self.tab_alimentacion, "🌾 Plan de Alimentación")
        self.tabs.addTab(self.tab_sanidad, "💉 Sanidad y Bioseguridad")
        
        self.build_alimentacion_tab()
        self.build_sanidad_tab()
        
        main_layout.addWidget(self.tabs)
        self.setStyleSheet("background-color: #2B2A2A; color: white;")
        
    def build_alimentacion_tab(self):
        layout = QHBoxLayout(self.tab_alimentacion)
        
        # ====== Panel Izquierdo - Cuestionario y Cálculo ======
        calc_panel = QWidget()
        calc_panel.setMaximumWidth(450)
        calc_layout = QVBoxLayout(calc_panel)
        
        title = QLabel("Cálculo Automático de Dieta")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #ffffff;")
        calc_layout.addWidget(title)
        
        group_box = QGroupBox("Calculadora Nutricional (Consultando DB)")
        group_box.setStyleSheet("QGroupBox { border: 1px solid #555; margin-top: 15px; padding-top: 15px; font-weight: bold; }")
        glayout = QFormLayout(group_box)
        glayout.setSpacing(12)
        
        input_style = "background-color: #3b3b3b; color: white; border: 1px solid #555; padding: 6px; border-radius: 3px;"
        readonly_style = "background-color: #222; color: #aaa; border: 1px solid #444; padding: 6px; border-radius: 3px;"
        
        self.food_lote = QComboBox()
        self.food_lote.setStyleSheet(input_style)
        self.food_lote.currentIndexChanged.connect(self.actualizar_datos_lote)
        
        self.food_edad = QSpinBox()
        self.food_edad.setSuffix(" semanas")
        self.food_edad.setRange(1, 150)
        self.food_edad.setStyleSheet(readonly_style)
        self.food_edad.setReadOnly(True)
        self.food_edad.setButtonSymbols(QSpinBox.NoButtons)
        
        self.food_peso = QDoubleSpinBox()
        self.food_peso.setSuffix(" kg")
        self.food_peso.setRange(0.1, 500.0)
        self.food_peso.setStyleSheet(readonly_style)
        self.food_peso.setReadOnly(True)
        self.food_peso.setButtonSymbols(QDoubleSpinBox.NoButtons)
        
        self.food_ganancia = QDoubleSpinBox()
        self.food_ganancia.setSuffix(" kg/día")
        self.food_ganancia.setRange(0.1, 2.0)
        self.food_ganancia.setSingleStep(0.1)
        self.food_ganancia.setValue(0.8) # default esperado
        self.food_ganancia.setStyleSheet(input_style)
        self.food_ganancia.setButtonSymbols(QDoubleSpinBox.NoButtons)
        
        glayout.addRow("Seleccionar Lote:", self.food_lote)
        glayout.addRow("Edad act. (Inv.):", self.food_edad)
        glayout.addRow("Peso act. (Inv.):", self.food_peso)
        glayout.addRow("Ganancia Diaria Obj:", self.food_ganancia)
        
        self.btn_calcular = QPushButton("🧮 Calcular Ración Diaria")
        self.btn_calcular.setStyleSheet("background-color: #2980b9; color: white; padding: 10px; font-weight: bold; border-radius: 4px;")
        self.btn_calcular.clicked.connect(self.calcular_dieta)
        glayout.addRow(self.btn_calcular)
        
        calc_layout.addWidget(group_box)
        
        # Resultado de Dieta
        self.res_dieta = QTextEdit()
        self.res_dieta.setReadOnly(True)
        self.res_dieta.setStyleSheet(input_style + "font-family: monospace; font-size: 13px;")
        self.res_dieta.setPlaceholderText("Presione 'Calcular Ración Diaria' para generar el plan basado en fórmulas predefinidas de conversión alimenticia...")
        
        lbl_res = QLabel("Ración Sugerida (Fórmula generada):")
        lbl_res.setStyleSheet("font-weight:bold;")
        calc_layout.addWidget(lbl_res)
        calc_layout.addWidget(self.res_dieta)
        
        self.btn_save_food = QPushButton("💾 Registrar Plan de Alimentación")
        self.btn_save_food.setStyleSheet("background-color: #27ae60; color: white; padding: 12px; font-weight: bold; border-radius: 4px; margin-top: 5px;")
        self.btn_save_food.clicked.connect(self.save_food_plan)
        calc_layout.addWidget(self.btn_save_food)
        
        # ====== Panel Derecho - Historial ======
        hist_panel = QWidget()
        hist_layout = QVBoxLayout(hist_panel)
        
        hist_lbl = QLabel("Historial de Planes Registrados")
        hist_lbl.setStyleSheet("font-size: 20px; font-weight: bold; color: #ffffff;")
        hist_layout.addWidget(hist_lbl)
        
        self.table_food = QTableWidget()
        self.table_food.setColumnCount(4)
        self.table_food.setHorizontalHeaderLabels(["Fecha", "Lote", "Ración (kg/día)", "Proteína %"])
        self.table_food.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_food.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_food.setStyleSheet("""
            QTableWidget { background-color: #3b3b3b; color: white; gridline-color: #555; }
            QHeaderView::section { background-color: #2c3e50; color: white; padding: 5px; font-weight: bold; border: 1px solid #555; }
        """)
        hist_layout.addWidget(self.table_food)
        
        layout.addWidget(calc_panel)
        layout.addWidget(hist_panel)

    def build_sanidad_tab(self):
        layout = QHBoxLayout(self.tab_sanidad)
        
        form_panel = QWidget()
        form_panel.setMaximumWidth(450)
        f_layout = QVBoxLayout(form_panel)
        
        title = QLabel("Registro Veterinario y Bioseguridad")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #ffffff;")
        f_layout.addWidget(title)
        
        group_box = QGroupBox("Nuevo Tratamiento o Programa")
        group_box.setStyleSheet("QGroupBox { border: 1px solid #555; margin-top: 15px; padding-top: 15px; font-weight: bold; }")
        glayout = QFormLayout(group_box)
        glayout.setSpacing(12)
        
        input_style = "background-color: #3b3b3b; color: white; border: 1px solid #555; padding: 6px; border-radius: 3px;"
        
        self.san_fecha = QDateEdit()
        self.san_fecha.setCalendarPopup(True)
        self.san_fecha.setDate(QDate.currentDate())
        self.san_fecha.setStyleSheet(input_style)
        
        self.san_lote = QComboBox()
        self.san_lote.setStyleSheet(input_style)
        
        self.san_tipo = QComboBox()
        self.san_tipo.addItems(["Vacunación Preventiva", "Desparasitación", "Tratamiento Médico", "Bioseguridad de Instalación"])
        self.san_tipo.setStyleSheet(input_style)
        
        self.san_producto = QLineEdit()
        self.san_producto.setStyleSheet(input_style)
        
        self.san_dosis = QLineEdit()
        self.san_dosis.setStyleSheet(input_style)
        
        glayout.addRow("Fecha Aplicación:", self.san_fecha)
        glayout.addRow("Seleccionar Lote:", self.san_lote)
        glayout.addRow("Tipo de Acción:", self.san_tipo)
        glayout.addRow("Producto Aplicado:", self.san_producto)
        glayout.addRow("Dosis / Observación:", self.san_dosis)
        
        self.btn_save_sanidad = QPushButton("💾 Registrar Acción Sanitaria")
        self.btn_save_sanidad.setStyleSheet("background-color: #27ae60; color: white; padding: 12px; font-weight: bold; border-radius: 4px; margin-top: 10px;")
        self.btn_save_sanidad.clicked.connect(self.save_sanidad_plan)
        glayout.addRow(self.btn_save_sanidad)
        
        f_layout.addWidget(group_box)
        f_layout.addStretch()
        
        hist_panel = QWidget()
        hist_layout = QVBoxLayout(hist_panel)
        
        hist_lbl = QLabel("Historial Sanitario")
        hist_lbl.setStyleSheet("font-size: 20px; font-weight: bold; color: #ffffff;")
        hist_layout.addWidget(hist_lbl)
        
        self.table_sanidad = QTableWidget()
        self.table_sanidad.setColumnCount(5)
        self.table_sanidad.setHorizontalHeaderLabels(["Fecha", "Lote", "Tipo", "Producto", "Dosis"])
        self.table_sanidad.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_sanidad.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_sanidad.setStyleSheet("""
            QTableWidget { background-color: #3b3b3b; color: white; gridline-color: #555; }
            QHeaderView::section { background-color: #2c3e50; color: white; padding: 5px; font-weight: bold; border: 1px solid #555; }
        """)
        hist_layout.addWidget(self.table_sanidad)
        
        layout.addWidget(form_panel)
        layout.addWidget(hist_panel)
        
    def load_lotes_desde_inventario(self):
        if self.col_inventario is None: return
        self.food_lote.blockSignals(True)
        self.san_lote.blockSignals(True)
        
        self.food_lote.clear()
        self.san_lote.clear()
        
        try:
            lotes = self.col_inventario.find({}, {"numero_lote": 1, "_id": 0})
            lotes_nombres = [l.get("numero_lote", "") for l in lotes if l.get("numero_lote")]
            self.food_lote.addItems(lotes_nombres)
            self.san_lote.addItems(lotes_nombres)
        except Exception as e:
            print("Error cargando lotes del inventario:", e)
            
        self.food_lote.blockSignals(False)
        self.san_lote.blockSignals(False)
        self.actualizar_datos_lote()

    def actualizar_datos_lote(self):
        lote_seleccionado = self.food_lote.currentText()
        if not lote_seleccionado or self.col_inventario is None: return
        
        try:
            doc = self.col_inventario.find_one({"numero_lote": lote_seleccionado})
            if doc:
                self.food_edad.setValue(int(doc.get("edad_semanas", 1)))
                self.food_peso.setValue(float(doc.get("peso_promedio", 1.0)))
        except Exception as e:
            print("Error consultando datos del lote:", e)

    def calcular_dieta(self):
        edad = self.food_edad.value()
        peso = self.food_peso.value()
        ganancia = self.food_ganancia.value()
        
        if peso <= 0: return

        factor_consumo = 0.045
        fase = "Pre-Destete / Destete"
        proteina = 22
        energia = 3400
        
        if peso > 25:
            factor_consumo = 0.040
            fase = "Desarrollo"
            proteina = 18
            energia = 3250
        if peso > 60:
            factor_consumo = 0.035
            fase = "Engorde / Finalización"
            proteina = 15
            energia = 3150
            
        racion_diaria = peso * factor_consumo + (ganancia * 1.5)
        
        res = (
            f"=== CONSULTA TABLA NUTRICIONAL ===\n\n"
            f"▶ Fase identificada: {fase}\n"
            f"▶ Lote Objetivo: {self.food_lote.currentText()}\n"
            f"▶ Ración requerida: {racion_diaria:.2f} Kg diarios por animal\n"
            f"-----------------------------------\n"
            f"Fórmulas Predefinidas Ideales:\n"
            f"  - Proteína Bruta: {proteina} %\n"
            f"  - Energía (Mcal): {energia/1000:.2f} Mcal/Kg\n"
            f"  - Inclusión Vitamínica: Completo\n\n"
            f"Recomendación Dieta: Asegurar agua libitum para maximizar conversión."
        )
        
        self.res_dieta.setText(res)
        
        # Almacenamos temporalmente los valores calculados
        self.current_dieta_racion = round(racion_diaria, 2)
        self.current_dieta_proteina = proteina
        
    def save_food_plan(self):
        if not self.food_lote.currentText().strip():
            QMessageBox.warning(self, "Error", "Debe seleccionar un lote registrado para registrar el plan.")
            return
        if not self.res_dieta.toPlainText():
            QMessageBox.warning(self, "Error", "Debe consultar la tabla nutricional dando click en 'Calcular'.")
            return
            
        data = {
            "fecha": QDate.currentDate().toString(Qt.ISODate),
            "lote": self.food_lote.currentText().strip(),
            "edad_sem": self.food_edad.value(),
            "peso_kg": self.food_peso.value(),
            "ganancia_obj": self.food_ganancia.value(),
            "racion_recomendada_kg": getattr(self, 'current_dieta_racion', 0),
            "proteina_pct": getattr(self, 'current_dieta_proteina', 0),
            "detalle_formula": self.res_dieta.toPlainText()
        }
        
        if self.col_food is not None:
            try:
                self.col_food.insert_one(data)
                QMessageBox.information(self, "Plan Guardado", "El plan de alimentación fue guardado en el seguimiento.")
                self.load_food_data()
            except Exception as e:
                QMessageBox.critical(self, "Error BD", f"Error guardando en MongoDB: {e}")
        else:
            QMessageBox.warning(self, "Offline", "No conectado a DB.")
            
    def save_sanidad_plan(self):
        if not self.san_lote.currentText().strip() or not self.san_producto.text().strip():
            QMessageBox.warning(self, "Campos Incompletos", "Debe completar lote y producto aplicado al menos.")
            return
            
        data = {
            "fecha": self.san_fecha.date().toString(Qt.ISODate),
            "lote": self.san_lote.currentText().strip(),
            "tipo": self.san_tipo.currentText(),
            "producto": self.san_producto.text().strip(),
            "dosis": self.san_dosis.text().strip()
        }
        
        if self.col_health is not None:
            try:
                self.col_health.insert_one(data)
                QMessageBox.information(self, "Registro Exitoso", "El registro veterinario / bioseguridad ha sido añadido.")
                self.san_producto.clear()
                self.san_dosis.clear()
                self.load_health_data()
            except Exception as e:
                QMessageBox.critical(self, "Error BD", f"Error guardando en MongoDB: {e}")
        else:
            QMessageBox.warning(self, "Offline", "No conectado a DB.")
            
    def load_food_data(self):
        if self.col_food is None: return
        try:
            records = list(self.col_food.find())
            self.table_food.setRowCount(len(records))
            for i, r in enumerate(records):
                self.table_food.setItem(i, 0, QTableWidgetItem(str(r.get("fecha", ""))))
                self.table_food.setItem(i, 1, QTableWidgetItem(str(r.get("lote", ""))))
                self.table_food.setItem(i, 2, QTableWidgetItem(f"{r.get('racion_recomendada_kg', 0)} kg"))
                self.table_food.setItem(i, 3, QTableWidgetItem(f"{r.get('proteina_pct', 0)}%"))
        except Exception as e:
            print("Error cargando tabla food:", e)

    def load_health_data(self):
        if self.col_health is None: return
        try:
            records = list(self.col_health.find())
            self.table_sanidad.setRowCount(len(records))
            for i, r in enumerate(records):
                self.table_sanidad.setItem(i, 0, QTableWidgetItem(str(r.get("fecha", ""))))
                self.table_sanidad.setItem(i, 1, QTableWidgetItem(str(r.get("lote", ""))))
                self.table_sanidad.setItem(i, 2, QTableWidgetItem(str(r.get("tipo", ""))))
                self.table_sanidad.setItem(i, 3, QTableWidgetItem(str(r.get("producto", ""))))
                self.table_sanidad.setItem(i, 4, QTableWidgetItem(str(r.get("dosis", ""))))
        except Exception as e:
            print("Error cargando tabla sanidad:", e)

    def showEvent(self, event):
        # Recargar bases de datos al mostrar la pestaña
        super().showEvent(event)
        self.load_lotes_desde_inventario()
        self.load_food_data()
        self.load_health_data()

