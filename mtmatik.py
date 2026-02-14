import sys
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
                             QGridLayout, QPushButton, QLabel, QComboBox, 
                             QGraphicsOpacityEffect, QListWidget, QFrame)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QKeyEvent, QFont, QColor

class ModernCalc(QWidget):
    def __init__(self):
        super().__init__()
        # Ultra Modern Renk Paletleri
        self.themes = {
            "🌌 Gece Yarısı": ["#0f172a", "#1e293b", "#334155", "#38bdf8", "#0ea5e9"],
            "🦄 Siber Neon": ["#1a1a2e", "#16213e", "#0f3460", "#e94560", "#e94560"],
            "🌿 Doğa": ["#064e3b", "#065f46", "#059669", "#10b981", "#34d399"],
            "🍎 Debian Red": ["#450a0a", "#7f1d1d", "#991b1b", "#ef4444", "#f87171"],
            "🌫️ Soft Grey": ["#1f2937", "#374151", "#4b5563", "#9ca3af", "#d1d5db"],
            "🍊 Mars": ["#431407", "#7c2d12", "#9a3412", "#f97316", "#fb923c"],
            "💎 Safir": ["#172554", "#1e3a8a", "#1e40af", "#60a5fa", "#93c5fd"],
            "🍇 Patlıcan": ["#2e1065", "#4c1d95", "#5b21b6", "#a78bfa", "#c4b5fd"],
            "❄️ Arktik": ["#f8fafc", "#f1f5f9", "#e2e8f0", "#475569", "#1e293b"],
            "⬛ Kömür": ["#000000", "#111111", "#222222", "#ffffff", "#cccccc"]
        }
        self.expression = ""
        self.initUI()
        self.apply_theme("🌌 Gece Yarısı", animate=False)

    def initUI(self):
        self.setWindowTitle('MTmatik Hesap Makinesi')
        self.setFixedSize(720, 680)
        
        # Ana Konteynır (Arka Plan için)
        self.main_layout = QHBoxLayout(self)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(20)

        # SOL: Hesap Makinesi Gövdesi
        self.calc_body = QFrame()
        self.calc_body.setObjectName("calcBody")
        calc_layout = QVBoxLayout(self.calc_body)

        # Üst Bar (Tema Seçici)
        self.theme_selector = QComboBox()
        self.theme_selector.addItems(self.themes.keys())
        self.theme_selector.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.theme_selector.currentTextChanged.connect(self.apply_theme)
        calc_layout.addWidget(self.theme_selector)

        # Ekran (Görseldeki gibi devasa ve net)
        self.display = QLabel("0")
        self.display.setObjectName("display")
        self.display.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom)
        calc_layout.addWidget(self.display)

        # Butonlar
        grid_container = QHBoxLayout()
        
        # Rakamlar (Sol taraf)
        num_grid = QGridLayout()
        num_grid.setSpacing(10)
        nums = [
            ('7', 0, 0), ('8', 0, 1), ('9', 0, 2),
            ('4', 1, 0), ('5', 1, 1), ('6', 1, 2),
            ('1', 2, 0), ('2', 2, 1), ('3', 2, 2),
            ('0', 3, 0), ('.', 3, 1), ('←', 3, 2),
            ('C', 4, 0, 1, 3)
        ]
        for b in nums:
            btn = QPushButton(b[0])
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            if b[0] == 'C': btn.setObjectName("clearBtn")
            elif b[0] == '←': btn.setObjectName("backBtn")
            
            if len(b) == 5: num_grid.addWidget(btn, b[1], b[2], b[3], b[4])
            else: num_grid.addWidget(btn, b[1], b[2])
            btn.clicked.connect(lambda ch, t=b[0]: self.handle_input(t))

        # Operatörler (Sağ taraf)
        ops_grid = QGridLayout()
        ops_grid.setSpacing(10)
        ops = [
            ('(', 0, 0), (')', 0, 1),
            ('+', 1, 0), ('-', 1, 1),
            ('*', 2, 0), ('/', 2, 1),
            ('%', 3, 0), ('√', 3, 1),
            ('^', 4, 0), ('=', 4, 1)
        ]
        for t, r, c in ops:
            btn = QPushButton(t)
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            btn.setProperty("class", "operator")
            if t == '=': btn.setObjectName("equalBtn")
            btn.clicked.connect(lambda ch, t=t: self.handle_input(t))
            ops_grid.addWidget(btn, r, c)

        grid_container.addLayout(num_grid, 3)
        grid_container.addLayout(ops_grid, 2)
        calc_layout.addLayout(grid_container)

        # SAĞ: Geçmiş Paneli
        self.side_panel = QFrame()
        self.side_panel.setObjectName("sidePanel")
        side_layout = QVBoxLayout(self.side_panel)
        side_layout.addWidget(QLabel("<b>GEÇMİŞ</b>"))
        self.history_list = QListWidget()
        self.history_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.history_list.itemClicked.connect(self.recall_history)
        side_layout.addWidget(self.history_list)

        self.main_layout.addWidget(self.calc_body, 2)
        self.main_layout.addWidget(self.side_panel, 1)

    def apply_theme(self, theme_name, animate=True):
        c = self.themes[theme_name]
        is_light = theme_name in ["❄️ Arktik"]
        txt = "#000000" if is_light else "#ffffff"
        
        style = f"""
            QWidget {{ background-color: {c[0]}; color: {txt}; font-family: 'Inter', 'Segoe UI', sans-serif; }}
            QFrame#calcBody {{ background: rgba(255, 255, 255, 0.05); border-radius: 24px; border: 1px solid rgba(255,255,255,0.1); }}
            QFrame#sidePanel {{ background: rgba(0, 0, 0, 0.1); border-radius: 24px; padding: 10px; }}
            QLabel#display {{ font-size: 42px; font-weight: bold; padding: 20px; background: transparent; color: {c[3]}; }}
            QPushButton {{ 
                background: {c[2]}; border: none; border-radius: 16px; 
                min-height: 58px; font-size: 18px; color: {txt};
            }}
            QPushButton:hover {{ background: {c[3]}; color: white; }}
            QPushButton.operator {{ background: {c[1]}; color: {c[3]}; font-weight: bold; }}
            QPushButton#equalBtn {{ background: {c[3]}; color: white; font-size: 24px; }}
            QPushButton#clearBtn {{ color: #f87171; }}
            QListWidget {{ background: transparent; border: none; font-size: 13px; color: {txt}; opacity: 0.8; }}
            QComboBox {{ background: {c[1]}; border: 1px solid {c[2]}; border-radius: 8px; padding: 5px; color: {txt}; }}
        """
        self.setStyleSheet(style)

    def handle_input(self, char):
        if char == "C": self.expression = ""; self.display.setText("0")
        elif char == "←": self.expression = self.expression[:-1]; self.display.setText(self.expression or "0")
        elif char == "=":
            try:
                res = str(eval(self.expression.replace('√', '**(0.5)').replace('^', '**')))
                self.history_list.addItem(f"{self.expression} = {res}")
                self.history_list.scrollToBottom()
                self.display.setText(res[:12]); self.expression = res
            except: self.display.setText("Hata"); self.expression = ""
        else:
            if self.display.text() == "0" and char not in "+-*/√^%()": self.expression = char
            else: self.expression += char
            self.display.setText(self.expression)

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() in [Qt.Key.Key_Return, Qt.Key.Key_Enter]: self.handle_input("=")
        elif event.key() == Qt.Key.Key_Backspace: self.handle_input("←")
        elif event.text() in "0123456789.+-*/^%()": self.handle_input(event.text())

    def recall_history(self, item):
        res = item.text().split(" = ")[1]
        self.expression = res; self.display.setText(res)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    calc = ModernCalc()
    calc.show()
    sys.exit(app.exec())
