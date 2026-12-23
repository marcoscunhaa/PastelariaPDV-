"""Componentes visuais reutilizáveis."""
from PySide6.QtCore import QLocale, Qt, QSize
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QAbstractItemView, QDialog, QDoubleSpinBox, QFrame, QGraphicsDropShadowEffect,
    QHBoxLayout, QHeaderView, QLabel, QPushButton, QTableWidget, QVBoxLayout, QWidget)
from app.ui.theme import STYLE, icon

def label(text, name=None, wrap=False):
    w = QLabel(text)
    w.setTextFormat(Qt.PlainText)  # nomes cadastrados nunca são interpretados como HTML
    if name: w.setObjectName(name)
    w.setWordWrap(wrap)
    return w

def button(text="", kind=None, icon_name=None, color="#FFFFFF"):
    b = QPushButton(text)
    if kind: b.setProperty("kind", kind)
    if icon_name:
        b.setIcon(icon(icon_name, color)); b.setIconSize(QSize(18, 18))
    b.setCursor(Qt.PointingHandCursor)
    return b

def shadow(widget, blur=28, alpha=28):
    fx = QGraphicsDropShadowEffect(widget)
    fx.setBlurRadius(blur); fx.setOffset(0, 6); fx.setColor(QColor(42, 15, 69, alpha))
    widget.setGraphicsEffect(fx)

def money(cents):
    return f"R$ {cents/100:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def money_field():
    field = QDoubleSpinBox()
    field.setLocale(QLocale(QLocale.Portuguese, QLocale.Brazil))
    field.setRange(0, 99999.99); field.setPrefix("R$ ")
    field.setButtonSymbols(QDoubleSpinBox.NoButtons)
    return field

def card():
    f = QFrame(); f.setObjectName("card")
    return f

def badge(text, color, soft):
    """Etiqueta colorida pronta para usar em célula de tabela."""
    holder = QWidget(); row = QHBoxLayout(holder); row.setContentsMargins(10, 0, 10, 0)
    tag = label(text)
    tag.setStyleSheet(f"background:{soft};color:{color};border-radius:11px;padding:4px 12px;font-weight:700;font-size:12px")
    tag.setFixedHeight(26)
    row.addWidget(tag, 0, Qt.AlignVCenter); row.addStretch()
    holder.setAttribute(Qt.WA_TransparentForMouseEvents)
    return holder

def page_header(layout, title, subtitle):
    """Adiciona título e subtítulo; devolve a linha para receber ações à direita."""
    row = QHBoxLayout(); texts = QVBoxLayout(); texts.setSpacing(0)
    texts.addWidget(label(title, "heading")); texts.addWidget(label(subtitle, "muted"))
    row.addLayout(texts); row.addStretch()
    layout.addLayout(row)
    return row

def table(headers, stretch=0):
    t = QTableWidget(0, len(headers))
    t.setHorizontalHeaderLabels(headers)
    t.setSelectionBehavior(QAbstractItemView.SelectRows)
    t.setSelectionMode(QAbstractItemView.SingleSelection)
    t.setEditTriggers(QAbstractItemView.NoEditTriggers)
    t.setAlternatingRowColors(True)
    t.verticalHeader().hide(); t.verticalHeader().setDefaultSectionSize(52)
    h = t.horizontalHeader(); h.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    h.setSectionResizeMode(QHeaderView.ResizeToContents)
    h.setSectionResizeMode(stretch, QHeaderView.Stretch)
    return t

class FormDialog(QDialog):
    """Janela de formulário com cabeçalho, campos e ações padronizados."""
    def __init__(self, parent, title, subtitle="", confirm="Salvar"):
        super().__init__(parent)
        self.setWindowTitle(title); self.setStyleSheet(STYLE); self.setMinimumWidth(430)
        root = QVBoxLayout(self); root.setContentsMargins(28, 26, 28, 24); root.setSpacing(8)
        root.addWidget(label(title, "heading"))
        if subtitle: root.addWidget(label(subtitle, "muted", True))
        root.addSpacing(8)
        self.body = QVBoxLayout(); self.body.setSpacing(6); root.addLayout(self.body)
        root.addSpacing(12)
        actions = QHBoxLayout(); actions.addStretch()
        cancel = button("Cancelar", "ghost"); cancel.clicked.connect(self.reject)
        self.ok = button(confirm, icon_name="check"); self.ok.clicked.connect(self.accept)
        self.ok.setDefault(True)
        actions.addWidget(cancel); actions.addWidget(self.ok); root.addLayout(actions)

    def add_field(self, text, widget):
        self.body.addWidget(label(text, "field")); self.body.addWidget(widget)
        return widget
