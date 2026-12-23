"""Identidade visual: paleta, folha de estilos e ícones vetoriais."""
from zlib import crc32
from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

INK = "#2B1640"
MUTED = "#776988"
PLUM = "#2A0F45"
PLUM_2 = "#4A1D6E"
CREAM = "#FFF7F0"
LINE = "#F0E2D8"
TANGERINE = "#FF5F1F"
GOLD = "#FFB400"
RASPBERRY = "#E62E6B"
TEAL = "#009E8E"
GREEN = "#12A150"
VIOLET = "#7B3FE4"

# (cor forte, fundo suave, ícone)
CATEGORIES = {
    "Pastéis": (TANGERINE, "#FFEBDF", "pastel"),
    "Bebidas": (TEAL, "#DCF6F2", "drink"),
    "Doces": (RASPBERRY, "#FDE3EC", "sweet"),
}
_EXTRA = [(VIOLET, "#EFE6FF"), ("#2563EB", "#E0EBFF"), ("#B45309", "#FFF0CC"),
          ("#15803D", "#DCF5E6"), ("#C026A8", "#FBE3F6")]

def category_style(name):
    """Estilo fixo para as categorias padrão; cor estável para as demais."""
    if name in CATEGORIES: return CATEGORIES[name]
    return (*_EXTRA[crc32(name.casefold().encode()) % len(_EXTRA)], "box")

ROLES = {
    "ADMINISTRADOR": (VIOLET, "#EFE6FF"),
    "SUPERVISOR": (TEAL, "#DCF6F2"),
    "VENDEDOR": ("#C2410C", "#FFEBDF"),
}

_PATHS = {
    "pastel": '<path d="M3 17a9 9 0 0 1 18 0z"/><path d="M6.5 17a5.5 5.5 0 0 1 11 0" stroke-dasharray="1.5 2"/>',
    "drink": '<path d="M6 8h12l-1.5 13h-9z"/><path d="M12 8l2-5h3"/><path d="M7 13h10"/>',
    "sweet": '<circle cx="12" cy="12" r="5"/><path d="M7 12l-4-4v8zM17 12l4-4v8z"/>',
    "cart": '<path d="M3 4h2l2.4 11h10.2L20 7H6"/><circle cx="9" cy="20" r="1.5"/><circle cx="17" cy="20" r="1.5"/>',
    "box": '<path d="M12 3l9 5v8l-9 5-9-5V8z"/><path d="M3 8l9 5 9-5M12 13v8"/>',
    "receipt": '<path d="M5 3h14v18l-2.5-2-2.5 2-2-2-2 2-2.500-2L5 21zM9 8h6M9 12h6"/>',
    "users": '<circle cx="9" cy="8" r="4"/><path d="M2 21c0-8 14-8 14 0M16 4a4 4 0 0 1 0 8M18 15c3 .5 4 3 4 6"/>',
    "logout": '<path d="M10 4H4v16h6M15 8l4 4-4 4M19 12H9"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "minus": '<path d="M5 12h14"/>',
    "trash": '<path d="M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14"/>',
    "edit": '<path d="M4 20h4L20 8l-4-4L4 16z"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "eye": '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M16 16l5 5"/>',
    "check": '<path d="M4 12l5 5L20 6"/>',
    "cash": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="3"/>',
    "pix": '<path d="M12 2l10 10-10 10L2 12z"/><path d="M8 12l4-4 4 4-4 4z"/>',
    "card": '<rect x="2" y="5" width="20" height="14" rx="3"/><path d="M2 10h20M6 15h4"/>',
}

def pixmap(name, color="#FFFFFF", size=20):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
           f'stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
           f'{_PATHS[name]}</svg>')
    pm = QPixmap(size * 2, size * 2)
    pm.fill(Qt.transparent)
    painter = QPainter(pm)
    QSvgRenderer(QByteArray(svg.encode())).render(painter)
    painter.end()
    pm.setDevicePixelRatio(2)
    return pm

def icon(name, color="#FFFFFF", size=20):
    return QIcon(pixmap(name, color, size))

STYLE = f"""
QWidget {{ font-family: 'Segoe UI', 'Inter', 'Noto Sans', sans-serif; font-size: 14px; color: {INK}; }}
QMainWindow, QDialog, QMessageBox, QWidget#page {{ background: {CREAM}; }}
QLabel {{ background: transparent; }}
QLabel#heading {{ font-size: 28px; font-weight: 800; color: {PLUM}; }}
QLabel#title {{ font-size: 18px; font-weight: 800; color: {PLUM}; }}
QLabel#muted {{ color: {MUTED}; }}
QLabel#field {{ font-weight: 700; font-size: 13px; }}
QLabel#error {{ color: {RASPBERRY}; font-weight: 600; }}
QFrame#card {{ background: white; border: 1px solid {LINE}; border-radius: 18px; }}

QLineEdit, QComboBox, QDoubleSpinBox, QDateEdit {{ background: white; border: 2px solid {LINE};
    border-radius: 12px; padding: 9px 12px; min-height: 22px; selection-background-color: {VIOLET}; }}
QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus, QDateEdit:focus {{ border-color: {VIOLET}; }}
QComboBox::drop-down, QDateEdit::drop-down {{ border: 0; width: 28px; }}
QCalendarWidget QWidget {{ background: white; alternate-background-color: {CREAM}; }}
QCalendarWidget QToolButton {{ background: white; color: {PLUM}; font-weight: 700; padding: 6px 10px; }}
QCalendarWidget QAbstractItemView {{ selection-background-color: {VIOLET}; selection-color: white; }}
QComboBox QAbstractItemView {{ background: white; border: 1px solid {LINE};
    selection-background-color: #EFE6FF; selection-color: {INK}; outline: 0; }}

QPushButton {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {TANGERINE}, stop:1 {RASPBERRY});
    color: white; border: 0; border-radius: 12px; padding: 11px 20px; font-weight: 700; }}
QPushButton:hover {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #FF7A40, stop:1 #F24A82); }}
QPushButton:pressed {{ background: #C92A5C; }}
QPushButton:disabled {{ background: #D9CFDF; color: white; }}
QPushButton[kind="ghost"] {{ background: white; color: {PLUM}; border: 2px solid {LINE}; }}
QPushButton[kind="ghost"]:hover {{ border-color: {VIOLET}; }}
QPushButton[kind="danger"] {{ background: #FDE3EC; color: #B4184B; }}
QPushButton[kind="danger"]:hover {{ background: #FBCFDD; }}
QPushButton[kind="success"] {{ background: {GREEN}; font-size: 17px; padding: 16px; }}
QPushButton[kind="success"]:hover {{ background: #0E8C45; }}
QPushButton[kind="success"]:disabled {{ background: #D9CFDF; }}
QPushButton[kind="chip"] {{ background: white; color: {PLUM}; border: 2px solid {LINE}; border-radius: 20px; }}
QPushButton[kind="chip"]:checked {{ background: {PLUM}; color: white; border-color: {PLUM}; }}
QPushButton[kind="step"] {{ background: #EFE6FF; border-radius: 9px; padding: 0; }}
QPushButton[kind="step"]:hover {{ background: #DFCFFF; }}

QFrame#sidebar {{ background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 {PLUM}, stop:1 {PLUM_2}); }}
QFrame#sidebar QLabel {{ color: white; }}
QPushButton[kind="nav"] {{ background: transparent; color: #E9DDF5; text-align: left; padding: 13px 16px; }}
QPushButton[kind="nav"]:hover {{ background: rgba(255,255,255,0.10); }}
QPushButton[kind="nav"]:checked {{ background: {TANGERINE}; color: white; }}

QTableWidget {{ background: white; alternate-background-color: #FFFBF8; border: 1px solid {LINE};
    border-radius: 16px; gridline-color: transparent; outline: 0; }}
QTableWidget::item {{ padding: 0 12px; border-bottom: 1px solid {LINE}; }}
QTableWidget::item:selected {{ background: #EFE6FF; color: {INK}; }}
QHeaderView {{ background: transparent; }}
QHeaderView::section {{ background: white; color: {MUTED}; padding: 14px 12px; border: 0;
    border-bottom: 2px solid {LINE}; font-weight: 700; }}

QScrollArea {{ background: transparent; border: 0; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #D9C9E6; border-radius: 4px; min-height: 30px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{ background: transparent; height: 8px; }}
QScrollBar::handle:horizontal {{ background: #D9C9E6; border-radius: 4px; min-width: 30px; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}
"""
