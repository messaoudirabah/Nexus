import sqlite3
import sys
import csv
import os
from datetime import datetime, timedelta

from PyQt5.QtCore import QDate, Qt, QSize, pyqtSignal
from PyQt5.QtGui import QFont, QIcon, QColor, QPainter, QLinearGradient
from PyQt5.QtWidgets import (QApplication, QComboBox, QDateEdit, QHBoxLayout,
                             QHeaderView, QLabel, QLineEdit, QMainWindow,
                             QMessageBox, QPushButton, QStyleFactory,
                             QTableWidget, QTableWidgetItem, QStackedWidget,
                             QVBoxLayout, QWidget, QFrame, QGridLayout, QGraphicsDropShadowEffect,
                             QFileDialog, QScrollArea, QGroupBox)

from services.license import LicenseService
from ui.activation import ActivationScreen

# Optional dependencies
try:
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
    from matplotlib.figure import Figure
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

# Themes Definition
THEMES = {
    "Neon Pro (Dark)": {
        "bg": "#1a1a2e",
        "card_bg": "#ffffff",
        "sidebar_bg": "#1a1a2e",
        "accent": "#e94560",
        "text": "#1a1a2e",
        "sidebar_text": "#95a5a6",
        "nav_hover": "#16213e",
        "nav_active": "#0f3460"
    },
    "Light Elegance": {
        "bg": "#f0f2f5",
        "card_bg": "#ffffff",
        "sidebar_bg": "#ffffff",
        "accent": "#3498db",
        "text": "#2c3e50",
        "sidebar_text": "#7f8c8d",
        "nav_hover": "#f8f9fa",
        "nav_active": "#e3f2fd"
    },
    "Midnight Blue": {
        "bg": "#0f172a",
        "card_bg": "#1e293b",
        "sidebar_bg": "#0f172a",
        "accent": "#38bdf8",
        "text": "#f8fafc",
        "sidebar_text": "#94a3b8",
        "nav_hover": "#1e293b",
        "nav_active": "#334155"
    }
}

class SidebarButton(QPushButton):
    def __init__(self, text, theme, icon_name=None):
        super().__init__(text)
        self.setCheckable(True)
        self.setFixedHeight(50)
        self.update_style(theme)

    def update_style(self, theme):
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: none;
                color: {theme['sidebar_text']};
                text-align: left;
                padding-left: 25px;
                font-size: 15px;
                font-weight: 500;
                border-radius: 0px;
                margin: 0px;
                border-left: 4px solid transparent;
            }}
            QPushButton:hover {{
                background-color: {theme['nav_hover']};
                color: {theme['text'] if theme['sidebar_bg'] == '#ffffff' else 'white'};
            }}
            QPushButton:checked {{
                background-color: {theme['nav_active']};
                color: {theme['accent']};
                font-weight: bold;
                border-left: 4px solid {theme['accent']};
            }}
        """)

class StatCard(QFrame):
    def __init__(self, title, value, color="#e94560", subtitle="", theme=THEMES["Neon Pro (Dark)"]):
        super().__init__()
        self.setObjectName("StatCard")
        self.update_style(theme, color)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        self.title_lbl = QLabel(title)
        self.title_lbl.setStyleSheet(f"color: #95a5a6; font-size: 11px; font-weight: 800; text-transform: uppercase;")
        
        self.value_lbl = QLabel(value)
        self.value_lbl.setStyleSheet(f"color: {color}; font-size: 28px; font-weight: 900;")
        
        self.subtitle_lbl = QLabel(subtitle)
        self.subtitle_lbl.setStyleSheet("color: #bdc3c7; font-size: 11px;")
        
        layout.addWidget(self.title_lbl)
        layout.addWidget(self.value_lbl)
        layout.addWidget(self.subtitle_lbl)
        
        self.shadow = QGraphicsDropShadowEffect()
        self.shadow.setBlurRadius(25)
        self.shadow.setXOffset(0)
        self.shadow.setYOffset(10)
        self.shadow.setColor(QColor(0, 0, 0, 15))
        self.setGraphicsEffect(self.shadow)

    def update_style(self, theme, color):
        self.setStyleSheet(f"""
            #StatCard {{
                background-color: {theme['card_bg']};
                border-radius: 20px;
                border: 1px solid {'#f1f2f6' if theme['card_bg'] == '#ffffff' else '#2d3748'};
            }}
            QLabel {{ color: {theme['text']}; }}
        """)
        if hasattr(self, 'value_lbl'):
             self.value_lbl.setStyleSheet(f"color: {color}; font-size: 28px; font-weight: 900;")

class FinanceManager(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_theme_name = "Neon Pro (Dark)"
        self.current_theme = THEMES[self.current_theme_name]
        
        self.license_service = LicenseService()
        self.init_db()
        self.apply_theme()
        
        # UI Setup
        self.stacked_main = QStackedWidget()
        self.setCentralWidget(self.stacked_main)

        # Dashboard / Sidebar logic
        self.app_shell = QWidget()
        shell_layout = QHBoxLayout(self.app_shell)
        shell_layout.setContentsMargins(0, 0, 0, 0)
        shell_layout.setSpacing(0)
        
        self.main_layout = shell_layout # Compatibility with later code
        
        self.setup_sidebar()
        
        self.container = QStackedWidget()
        self.main_layout.addWidget(self.container)
        
        self.init_pages()
        self.stacked_main.addWidget(self.app_shell)

        self.check_activation()

    def check_activation(self):
        if self.license_service.is_activated():
            self.stacked_main.setCurrentWidget(self.app_shell)
            self.show_dashboard()
        else:
            self.show_activation()

    def show_activation(self):
        self.activation_page = ActivationScreen(self.license_service)
        self.activation_page.activation_success.connect(lambda: (
            self.stacked_main.setCurrentWidget(self.app_shell),
            self.show_dashboard()
        ))
        self.stacked_main.addWidget(self.activation_page)
        self.stacked_main.setCurrentWidget(self.activation_page)

    def init_db(self):
        self.conn = sqlite3.connect("finances.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                amount REAL NOT NULL,
                date DATE NOT NULL,
                category TEXT,
                description TEXT
            )
        """)
        # Migration
        self.cursor.execute("PRAGMA table_info(transactions)")
        cols = [c[1] for c in self.cursor.fetchall()]
        if 'category' not in cols:
            self.cursor.execute("ALTER TABLE transactions ADD COLUMN category TEXT DEFAULT 'Général'")
        self.conn.commit()

    def apply_theme(self):
        t = self.current_theme
        self.setStyleSheet(f"""
            QMainWindow {{ background-color: {t['bg']}; }}
            QLabel {{ color: {t['text']}; font-family: 'Segoe UI', Arial; }}
            QLineEdit {{ 
                border: 2px solid {'#edf2f7' if t['card_bg'] == '#ffffff' else '#2d3748'}; 
                padding: 12px; 
                border-radius: 12px; 
                background: {t['card_bg']};
                font-size: 13px;
                color: {t['text']};
            }}
            QLineEdit:focus {{ border: 2px solid {t['accent']}; }}
            QComboBox, QDateEdit {{
                border: 2px solid {'#edf2f7' if t['card_bg'] == '#ffffff' else '#2d3748'};
                padding: 8px;
                border-radius: 12px;
                background: {t['card_bg']};
                color: {t['text']};
            }}
            QPushButton#ActionBtn {{ 
                background: {t['accent']}; 
                color: white; 
                border: none; 
                padding: 12px 25px; 
                border-radius: 12px; 
                font-weight: 800;
                text-transform: uppercase;
            }}
            QPushButton#ActionBtn:hover {{ opacity: 0.8; }}
            QTableWidget {{ 
                border: none; 
                background: {t['card_bg']}; 
                border-radius: 20px;
                gridline-color: {t['bg']};
                color: {t['text']};
            }}
            QHeaderView::section {{
                background-color: transparent;
                padding: 15px;
                border: none;
                font-weight: 800;
                color: #a0aec0;
                text-transform: uppercase;
                font-size: 11px;
            }}
        """)

    def setup_sidebar(self):
        self.sidebar_frame = QFrame()
        self.sidebar_frame.setFixedWidth(240)
        self.update_sidebar_style()
        self.sidebar_layout = QVBoxLayout(self.sidebar_frame)
        self.sidebar_layout.setContentsMargins(0, 30, 0, 30)
        
        logo_lbl = QLabel("NEXUS")
        logo_lbl.setAlignment(Qt.AlignCenter)
        self.logo_style = f"color: {self.current_theme['accent']}; font-size: 28px; font-weight: 900; letter-spacing: 2px;"
        logo_lbl.setStyleSheet(self.logo_style)
        self.sidebar_layout.addWidget(logo_lbl)
        self.sidebar_layout.addSpacing(40)
        
        self.nav_btns = []
        menus = [
            ("Dashboard", self.show_dashboard),
            ("Revenus (+)", lambda: self.show_page("Revenu")),
            ("Achats (-)", lambda: self.show_page("Achat")),
            ("Ventes (+)", lambda: self.show_page("Vente")),
            ("Dépenses (-)", lambda: self.show_page("Dépense")),
            ("Crédits", lambda: self.show_page("Crédit")),
            ("Versements", lambda: self.show_page("Versement")),
            ("Paramètres", self.show_settings)
        ]
        
        for text, callback in menus:
            btn = SidebarButton(text, self.current_theme)
            btn.clicked.connect(callback)
            btn.clicked.connect(lambda _, b=btn: self.update_nav(b))
            self.sidebar_layout.addWidget(btn)
            self.nav_btns.append(btn)
        
        self.sidebar_layout.addStretch()
        self.main_layout.addWidget(self.sidebar_frame)

    def update_sidebar_style(self):
         self.sidebar_frame.setStyleSheet(f"background-color: {self.current_theme['sidebar_bg']}; border-right: 1px solid {self.current_theme['nav_hover']};")

    def update_nav(self, active_btn):
        for btn in self.nav_btns:
            btn.setChecked(btn == active_btn)

    def init_pages(self):
        self.dashboard_page = QWidget(); self.setup_dashboard_ui()
        self.trans_page = QWidget(); self.setup_trans_ui()
        self.settings_page = QWidget(); self.setup_settings_ui()
        
        self.container.addWidget(self.dashboard_page)
        self.container.addWidget(self.trans_page)
        self.container.addWidget(self.settings_page)

    def setup_dashboard_ui(self):
        layout = QVBoxLayout(self.dashboard_page); layout.setContentsMargins(30, 30, 30, 30); layout.setSpacing(25)
        self.dash_header = QLabel("Aperçu Financier"); self.dash_header.setStyleSheet("font-size: 28px; font-weight: bold;")
        layout.addWidget(self.dash_header)
        
        stats_layout = QHBoxLayout()
        self.card_balance = StatCard("SOLDE TOTAL", "0.00 DA", "#2ecc71", theme=self.current_theme)
        self.card_today = StatCard("AUJOURD'HUI", "+0.00 DA", "#3498db", theme=self.current_theme)
        self.card_month = StatCard("CE MOIS", "0.00 DA", "#e67e22", theme=self.current_theme)
        stats_layout.addWidget(self.card_balance); stats_layout.addWidget(self.card_today); stats_layout.addWidget(self.card_month)
        layout.addLayout(stats_layout)
        
        content_split = QHBoxLayout()
        left_box = QFrame(); left_box.setObjectName("ContentBox")
        left_layout = QVBoxLayout(left_box); left_layout.addWidget(QLabel("DernièresOpérations", styleSheet="font-weight: bold; font-size: 16px; margin: 10px;"))
        self.dash_table = QTableWidget(); self.dash_table.setColumnCount(4); self.dash_table.setHorizontalHeaderLabels(["Type", "Montant", "Date", "Titre"])
        self.dash_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        left_layout.addWidget(self.dash_table)
        content_split.addWidget(left_box, 2)
        
        right_box = QFrame(); right_box.setObjectName("ContentBox")
        self.graph_layout = QVBoxLayout(right_box)
        if HAS_MATPLOTLIB:
            self.canvas = FigureCanvas(Figure(figsize=(5, 3)))
            self.graph_layout.addWidget(self.canvas)
        else:
            self.graph_layout.addWidget(QLabel("Graphiques non disponibles"))
        content_split.addWidget(right_box, 1)
        layout.addLayout(content_split)

    def setup_trans_ui(self):
        layout = QVBoxLayout(self.trans_page); layout.setContentsMargins(30, 30, 30, 30)
        self.trans_title = QLabel("Transaction"); self.trans_title.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(self.trans_title)
        
        # Form & Export Actions
        top_bar = QHBoxLayout()
        self.edit_amount = QLineEdit(); self.edit_amount.setPlaceholderText("Montant (DA)")
        self.edit_cat = QComboBox(); self.edit_cat.addItems(["Général", "Alimentation", "Shopping", "Salaire", "Transport", "Santé"])
        self.edit_desc = QLineEdit(); self.edit_desc.setPlaceholderText("Notes")
        btn_add = QPushButton("Enregistrer"); btn_add.setObjectName("ActionBtn"); btn_add.clicked.connect(self.save_transaction)
        
        top_bar.addWidget(self.edit_amount); top_bar.addWidget(self.edit_cat); top_bar.addWidget(self.edit_desc); top_bar.addWidget(btn_add)
        layout.addLayout(top_bar)
        
        self.trans_table = QTableWidget(); self.trans_table.setColumnCount(6)
        self.trans_table.setHorizontalHeaderLabels(["ID", "Type", "Montant", "Catégorie", "Date", "Description"])
        self.trans_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.trans_table)
        
        btn_export = QPushButton("Exporter en CSV")
        btn_export.clicked.connect(self.export_csv)
        layout.addWidget(btn_export, alignment=Qt.AlignRight)

    def setup_settings_ui(self):
        layout = QVBoxLayout(self.settings_page); layout.setContentsMargins(40, 40, 40, 40); layout.setSpacing(20)
        title = QLabel("Paramètres du Logiciel"); title.setStyleSheet("font-size: 24px; font-weight: bold;")
        layout.addWidget(title)
        
        # Theme Selection
        theme_box = QGroupBox("Personnalisation Visuelle")
        theme_layout = QVBoxLayout(theme_box)
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(list(THEMES.keys()))
        self.theme_combo.currentTextChanged.connect(self.change_theme)
        theme_layout.addWidget(QLabel("Choisissez votre style :"))
        theme_layout.addWidget(self.theme_combo)
        layout.addWidget(theme_box)
        
        # Maintenance
        maint_box = QGroupBox("Maintenance & Données")
        maint_layout = QVBoxLayout(maint_box)
        btn_reset = QPushButton("Réinitialiser le Logiciel (WIPE DATA)")
        btn_reset.setStyleSheet("background-color: #e74c3c; color: white; padding: 15px; font-weight: bold;")
        btn_reset.clicked.connect(self.reset_software)
        maint_layout.addWidget(btn_reset)
        layout.addWidget(maint_box)
        
        layout.addStretch()

    def change_theme(self, name):
        self.current_theme_name = name
        self.current_theme = THEMES[name]
        self.apply_theme()
        self.update_sidebar_style()
        for btn in self.nav_btns: btn.update_style(self.current_theme)
        self.card_balance.update_style(self.current_theme, "#2ecc71")
        self.card_today.update_style(self.current_theme, "#3498db")
        self.card_month.update_style(self.current_theme, "#e67e22")
        QMessageBox.information(self, "Style", f"Style {name} appliqué avec succès !")

    def show_dashboard(self): self.container.setCurrentWidget(self.dashboard_page); self.refresh_dashboard()
    def show_page(self, t): self.current_type = t; self.trans_title.setText(f"Gestion : {t}"); self.container.setCurrentWidget(self.trans_page); self.load_transactions(t)
    def show_settings(self): self.container.setCurrentWidget(self.settings_page)

    def refresh_dashboard(self):
        self.cursor.execute("SELECT SUM(CASE WHEN type IN ('Revenu', 'Vente', 'Crédit') THEN amount ELSE -amount END) FROM transactions")
        bal = self.cursor.fetchone()[0] or 0.0
        self.card_balance.value_lbl.setText(f"{bal:,.2f} DA")
        
        today = datetime.now().strftime('%Y-%m-%d')
        self.cursor.execute("SELECT SUM(CASE WHEN type IN ('Revenu', 'Vente', 'Crédit') THEN amount ELSE -amount END) FROM transactions WHERE date = ?", (today,))
        diff = self.cursor.fetchone()[0] or 0.0
        self.card_today.value_lbl.setText(f"{'+' if diff>=0 else ''}{diff:,.2f} DA")
        
        self.dash_table.setRowCount(0)
        self.cursor.execute("SELECT type, amount, date, description FROM transactions ORDER BY date DESC LIMIT 5")
        for row in self.cursor.fetchall():
            pos = self.dash_table.rowCount(); self.dash_table.insertRow(pos)
            for col, val in enumerate(row): self.dash_table.setItem(pos, col, QTableWidgetItem(str(val)))
        
        if HAS_MATPLOTLIB: self.update_graph()

    def update_graph(self):
        self.canvas.figure.clear()
        ax = self.canvas.figure.add_subplot(111)
        ax.set_facecolor(self.current_theme['card_bg'])
        self.canvas.figure.patch.set_facecolor(self.current_theme['card_bg'])
        
        dates, balances = [], []
        for i in range(6, -1, -1):
            d = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
            self.cursor.execute("SELECT SUM(CASE WHEN type IN ('Revenu', 'Vente', 'Crédit') THEN amount ELSE -amount END) FROM transactions WHERE date <= ?", (d,))
            dates.append(d[-5:]); balances.append(self.cursor.fetchone()[0] or 0.0)
            
        ax.plot(dates, balances, marker='o', color=self.current_theme['accent'], linewidth=2)
        ax.set_title("Evolution du Solde", color=self.current_theme['text'], fontsize=9)
        ax.tick_params(colors=self.current_theme['text'], labelsize=7)
        self.canvas.draw()

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Exporter CSV", f"Nexus_Export_{datetime.now().strftime('%Y%m%d')}.csv", "CSV (*.csv)")
        if path:
            self.cursor.execute("SELECT * FROM transactions")
            with open(path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Type", "Montant", "Date", "Categorie", "Description"])
                writer.writerows(self.cursor.fetchall())
            QMessageBox.information(self, "Export", "Données exportées avec succès !")

    def save_transaction(self):
        try:
            val = float(self.edit_amount.text())
            self.cursor.execute("INSERT INTO transactions (type, amount, date, category, description) VALUES (?, ?, ?, ?, ?)",
                                (self.current_type, val, datetime.now().strftime('%Y-%m-%d'), self.edit_cat.currentText(), self.edit_desc.text()))
            self.conn.commit()
            self.edit_amount.clear(); self.edit_desc.clear(); self.load_transactions(self.current_type)
        except: QMessageBox.critical(self, "Erreur", "Montant invalide !")

    def load_transactions(self, t):
        self.trans_table.setRowCount(0)
        self.cursor.execute("SELECT id, type, amount, category, date, description FROM transactions WHERE type = ?", (t,))
        for row in self.cursor.fetchall():
            pos = self.trans_table.rowCount(); self.trans_table.insertRow(pos)
            for c, v in enumerate(row): self.trans_table.setItem(pos, c, QTableWidgetItem(str(v)))

    def reset_software(self):
        reply = QMessageBox.warning(self, "ATTENTION", "Voulez-vous vraiment TOUT SUPPRIMER ?\nCette action est irréversible.", 
                                    QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            second_reply = QMessageBox.critical(self, "CONFIRMATION LOGICIEL", "Dernière chance : Supprimer définitivement vos données ?", 
                                                QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if second_reply == QMessageBox.Yes:
                self.cursor.execute("DELETE FROM transactions")
                self.conn.commit()
                self.show_dashboard()
                QMessageBox.information(self, "Reset", "Le logiciel a été réinitialisé.")


if __name__ == "__main__":
    app = QApplication(sys.argv); app.setFont(QFont("Segoe UI", 10))
    window = FinanceManager(); window.show(); sys.exit(app.exec_())