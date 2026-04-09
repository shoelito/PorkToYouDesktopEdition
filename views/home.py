from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt

class HomeView(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        
        # Título
        title_label = QLabel("Bienvenido a PorkToYou Ltda")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 32px; font-weight: bold; color: #475F78; margin-bottom: 20px; background-color: transparent;")
        
        # Descripción
        desc_text = (
            "PorkToYou Ltda es una unidad de producción agropecuaria dedicada a la "
            "crianza y desarrollo de cerdos desde su etapa de destete hasta alcanzar el peso óptimo para "
            "su comercialización. Su objetivo principal es transformar insumos (alimento balanceado, "
            "agua, cuidados sanitarios) en carne de cerdo de calidad, cumpliendo con estándares de "
            "eficiencia productiva, bienestar animal y normativas sanitarias."
        )
        desc_label = QLabel(desc_text)
        desc_label.setAlignment(Qt.AlignJustify)
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("font-size: 18px; color: #ffffff; padding: 0 60px; background-color: transparent;")
        
        layout.addWidget(title_label)
        layout.addWidget(desc_label)
        
        self.setStyleSheet("background-color: #2B2A2A;")
