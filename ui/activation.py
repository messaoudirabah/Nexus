from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QLabel, QLineEdit, 
                             QPushButton, QHBoxLayout, QFrame, QMessageBox)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QIcon
import os

class ActivationScreen(QWidget):
    activation_success = pyqtSignal()

    def __init__(self, license_service):
        super().__init__()
        self.license_service = license_service
        self.init_ui()
        self.apply_anydesk_protection()

    def init_ui(self):
        self.setWindowTitle("Nexus Activation")
        self.setFixedSize(550, 600)
        
        # Main Layout
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setContentsMargins(0, 0, 0, 0)

        # Background Frame (Dark theme matching Nexus)
        bg_frame = QFrame()
        bg_frame.setStyleSheet("background-color: #0f172a;") # Midnight Blue theme color
        bg_layout = QVBoxLayout(bg_frame)
        bg_layout.setAlignment(Qt.AlignCenter)
        
        # Container Frame (Glassmorphism style)
        container = QFrame()
        container.setFixedWidth(500)
        container.setObjectName("activationContainer")
        container.setStyleSheet("""
            QFrame#activationContainer {
                background: rgba(30, 41, 59, 240);
                border: 2px solid #38bdf8;
                border-radius: 20px;
                padding: 40px;
            }
        """)
        container_layout = QVBoxLayout(container)
        container_layout.setSpacing(25)

        # Title
        title = QLabel("NEXUS PRO SUITE")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #38bdf8; font-size: 26px; font-weight: 900; letter-spacing: 3px;")
        container_layout.addWidget(title)

        # Subtitle
        info = QLabel("Veuillez activer votre suite logicielle pour continuer.")
        info.setWordWrap(True)
        info.setAlignment(Qt.AlignCenter)
        info.setStyleSheet("color: #94a3b8; font-size: 14px;")
        container_layout.addWidget(info)

        # Hardware ID Section
        hw_layout = QVBoxLayout()
        hw_label = QLabel("ID MATÉRIEL UNIQUE")
        hw_label.setStyleSheet("color: #64748b; font-size: 10px; font-weight: bold; letter-spacing: 1px;")
        hw_layout.addWidget(hw_label)

        self.hw_id_display = QLineEdit(self.license_service.get_hardware_id())
        self.hw_id_display.setReadOnly(True)
        self.hw_id_display.setStyleSheet("""
            QLineEdit {
                background: rgba(15, 23, 42, 0.5);
                border: 1px solid rgba(56, 189, 248, 0.2);
                border-radius: 10px;
                color: #f1f5f9;
                padding: 15px;
                font-family: 'Consolas', 'Monospace';
                font-size: 16px;
                font-weight: bold;
            }
        """)
        
        copy_btn = QPushButton("COPIER")
        copy_btn.setFixedWidth(80)
        copy_btn.setCursor(Qt.PointingHandCursor)
        copy_btn.setStyleSheet("""
            QPushButton {
                background: rgba(56, 189, 248, 0.1);
                color: #38bdf8;
                border: 1px solid #38bdf8;
                border-radius: 6px;
                font-size: 10px;
                font-weight: bold;
                padding: 8px;
            }
            QPushButton:hover { background: rgba(56, 189, 248, 0.2); }
        """)
        copy_btn.clicked.connect(lambda: self.hw_id_display.selectAll() or self.hw_id_display.copy())
        
        hw_id_row = QHBoxLayout()
        hw_id_row.addWidget(self.hw_id_display)
        hw_id_row.addWidget(copy_btn)
        hw_layout.addLayout(hw_id_row)
        container_layout.addLayout(hw_layout)

        # Activation Code Input
        code_layout = QVBoxLayout()
        code_label = QLabel("CODE D'ACTIVATION")
        code_label.setStyleSheet("color: #64748b; font-size: 10px; font-weight: bold; letter-spacing: 1px;")
        code_layout.addWidget(code_label)

        self.code_input = QLineEdit()
        self.code_input.setEchoMode(QLineEdit.Password)
        self.code_input.setPlaceholderText("•••••-•••••-•••••-•••••")
        self.code_input.setStyleSheet("""
            QLineEdit {
                background: rgba(255, 255, 255, 0.03);
                border: 1.5px solid rgba(56, 189, 248, 0.3);
                border-radius: 12px;
                color: #ffffff;
                padding: 16px;
                font-size: 18px;
                letter-spacing: 2px;
            }
            QLineEdit:focus {
                border: 1.5px solid #38bdf8;
                background: rgba(56, 189, 248, 0.05);
            }
        """)
        
        show_code_btn = QPushButton("👁️")
        show_code_btn.setFixedWidth(40)
        show_code_btn.setStyleSheet("background: transparent; color: #64748b; border: none; font-size: 18px;")
        show_code_btn.clicked.connect(self.toggle_echo_mode)
        
        code_row = QHBoxLayout()
        code_row.addWidget(self.code_input)
        code_row.addWidget(show_code_btn)
        code_layout.addLayout(code_row)
        container_layout.addLayout(code_layout)

        # Privacy Toggle
        self.privacy_toggle = QPushButton("🔒 Mode Confidentialité AnyDesk: ON")
        self.privacy_toggle.setCheckable(True)
        self.privacy_toggle.setChecked(True)
        self.privacy_toggle.setStyleSheet("""
            QPushButton {
                background: rgba(255, 255, 255, 0.02);
                color: #64748b;
                border: 1px solid rgba(255, 255, 255, 0.05);
                border-radius: 8px;
                padding: 10px;
                font-size: 11px;
            }
            QPushButton:checked {
                background: rgba(56, 189, 248, 0.1);
                color: #38bdf8;
                border: 1px solid #38bdf8;
            }
        """)
        self.privacy_toggle.clicked.connect(self.apply_anydesk_protection)
        container_layout.addWidget(self.privacy_toggle)

        # Activate Button
        self.activate_btn = QPushButton("DÉVERROUILLER L'ACCÈS")
        self.activate_btn.setCursor(Qt.PointingHandCursor)
        self.activate_btn.setFixedHeight(55)
        self.activate_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0ea5e9, stop:1 #0284c7);
                border: none;
                border-radius: 12px;
                color: white;
                font-weight: 900;
                font-size: 15px;
                letter-spacing: 1px;
            }
            QPushButton:hover { background: #38bdf8; }
            QPushButton:pressed { background: #0c4a6e; }
        """)
        self.activate_btn.clicked.connect(self.handle_activation)
        container_layout.addWidget(self.activate_btn)

        bg_layout.addWidget(container)
        layout.addWidget(bg_frame)

    def toggle_echo_mode(self):
        if self.code_input.echoMode() == QLineEdit.Password:
            self.code_input.setEchoMode(QLineEdit.Normal)
        else:
            self.code_input.setEchoMode(QLineEdit.Password)

    def apply_anydesk_protection(self):
        try:
            import platform
            if platform.system() == "Windows":
                import ctypes
                affinity = 1 if self.privacy_toggle.isChecked() else 0
                state_text = "ON" if affinity == 1 else "OFF"
                self.privacy_toggle.setText(f"🔒 Mode Confidentialité AnyDesk: {state_text}")
                
                hwnd = self.winId()
                ctypes.windll.user32.SetWindowDisplayAffinity(int(hwnd), affinity)
        except Exception as e:
            print(f"Protection error: {e}")

    def handle_activation(self):
        code = self.code_input.text().strip()
        if not code:
            return
        
        if self.license_service.verify_activation_code(code):
            QMessageBox.information(self, "Nexus", "Application Nexus activée avec succès !")
            self.activation_success.emit()
        else:
            QMessageBox.critical(self, "Nexus", "Code invalide pour ce poste matériel.")
