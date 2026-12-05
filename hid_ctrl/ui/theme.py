"""Light-only semantic palette, adapted from the supplied Harness UI specification."""
from pathlib import Path

ASSET_DIR = (Path(__file__).resolve().parents[1] / "assets").as_posix()

COLORS = {
    'base': '#FFFFFF', 'sidebar': '#F9FAFB', 'surface': '#FFFFFF',
    'module': '#F5F6F7', 'overlay': '#E9ECF2', 'text': '#0F1115',
    'secondary': '#61666B', 'muted': '#81858C', 'brand': '#4176E6',
    'selection': '#EDF3FE', 'border': '#E4E7EB', 'border_strong': '#CDD2D9',
    'hover': '#EEF0F3', 'pressed': '#E5E8ED', 'primary_hover': '#30343B',
    'success': '#22C55E', 'success_text': '#16733B', 'warning_text': '#946000',
    'error': '#B42318', 'error_bg': '#FFF4F3', 'error_border': '#F3D9D6',
    'error_hover': '#FCE8E6', 'error_hover_border': '#E7B9B4', 'error_pressed': '#F7D9D5', 'disabled': '#F0F1F3',
    'disabled_text': '#92979F', 'scroll': '#C8CDD5', 'scroll_hover': '#A0A7B2',
}

# Qt Widgets stylesheets do not implement CSS hairlines or web shadows. Use a
# restrained 1 logical-pixel border and the specified 8/12/16/20 radius tiers.
APP_STYLE = '''
QWidget {{ color: {text}; font-family: "Segoe UI", "Microsoft YaHei UI", "Microsoft YaHei"; font-size: 13px; }}
QMainWindow, QWidget#Workspace, QScrollArea#WorkspaceScroll {{ background: {sidebar}; }}
QFrame#Panel {{ background: {surface}; border: 1px solid {border}; border-radius: 20px; }}
QFrame#StateBox {{ background: {module}; border: 1px solid {border}; border-radius: 16px; }}
QFrame#Divider {{ color: {border}; max-height: 1px; }}
QLabel {{ background: transparent; border: none; }}
QLabel#PanelTitle {{ font-size: 19px; font-weight: 600; color: {text}; padding-bottom: 4px; }}
QLabel#SectionLabel {{ font-weight: 600; color: {text}; }}
QLabel#Muted {{ color: {secondary}; font-size: 13px; }}
QLabel#StatusTitle {{ font-size: 16px; font-weight: 600; }}
QLabel#StatusDot {{ min-width: 10px; max-width: 10px; min-height: 10px; max-height: 10px; border-radius: 5px; background: {muted}; }}
QPushButton {{ background: {surface}; color: {text}; border: 1px solid {border}; border-radius: 12px; min-height: 22px; padding: 6px 10px; font-weight: 500; }}
QPushButton:hover {{ background: {hover}; border-color: {border_strong}; }}
QPushButton:pressed {{ background: {pressed}; }}
QPushButton#Primary {{ background: {text}; color: {base}; border-color: {text}; }}
QPushButton#Primary:hover {{ background: {primary_hover}; border-color: {primary_hover}; }}
QPushButton#Primary:pressed {{ background: {secondary}; border-color: {secondary}; }}
QPushButton#Danger {{ color: {error}; background: {error_bg}; border-color: {error_border}; }}
QPushButton#Danger:hover {{ background: {error_hover}; border-color: {error_hover_border}; }}
QPushButton#Danger:pressed {{ background: {error_pressed}; }}
QPushButton:focus, QPushButton#Primary:focus, QPushButton#Danger:focus {{ border: 1px solid {brand}; }}
QPushButton:disabled, QPushButton#Primary:disabled, QPushButton#Danger:disabled {{ color: {disabled_text}; background: {disabled}; border-color: {border}; }}
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {{ background: {base}; color: {text}; border: 1px solid {border_strong}; border-radius: 12px; padding: 5px 8px; min-height: 22px; selection-background-color: {selection}; selection-color: {text}; }}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {{ border-color: {brand}; }}
QLineEdit:disabled, QComboBox:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled {{ background: {disabled}; color: {disabled_text}; border-color: {border}; }}
QComboBox {{ padding-right: 24px; }}
QComboBox::drop-down {{ subcontrol-origin: padding; subcontrol-position: top right; width: 23px; border: none; }}
QComboBox QAbstractItemView {{ background: {surface}; color: {text}; border: 1px solid {border}; padding: 4px; selection-background-color: {selection}; selection-color: {text}; outline: 0; }}
QComboBox QAbstractItemView::item {{ min-height: 28px; padding: 4px; }}
QSpinBox, QDoubleSpinBox {{ padding-right: 31px; min-height: 24px; }}
QSpinBox::up-button, QDoubleSpinBox::up-button {{ subcontrol-origin: border; subcontrol-position: top right; width: 24px; height: 14px; margin: 3px 3px 0 0; background: {module}; border: none; border-top-left-radius: 6px; border-top-right-radius: 8px; }}
QSpinBox::down-button, QDoubleSpinBox::down-button {{ subcontrol-origin: border; subcontrol-position: bottom right; width: 24px; height: 14px; margin: 0 3px 3px 0; background: {module}; border: none; border-bottom-left-radius: 6px; border-bottom-right-radius: 8px; }}
QSpinBox::up-button:hover, QSpinBox::down-button:hover, QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover {{ background: {hover}; }}
QSpinBox::up-button:pressed, QSpinBox::down-button:pressed, QDoubleSpinBox::up-button:pressed, QDoubleSpinBox::down-button:pressed {{ background: {pressed}; }}
QSpinBox::up-button:disabled, QSpinBox::down-button:disabled, QDoubleSpinBox::up-button:disabled, QDoubleSpinBox::down-button:disabled, QSpinBox::up-button:off, QSpinBox::down-button:off, QDoubleSpinBox::up-button:off, QDoubleSpinBox::down-button:off {{ background: {disabled}; }}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ image: url("{asset_dir}/chevron-up.png"); width: 10px; height: 6px; }}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{ image: url("{asset_dir}/chevron-down.png"); width: 10px; height: 6px; }}
QSpinBox::up-arrow:disabled, QSpinBox::up-arrow:off, QDoubleSpinBox::up-arrow:disabled, QDoubleSpinBox::up-arrow:off {{ image: url("{asset_dir}/chevron-up-disabled.png"); }}
QSpinBox::down-arrow:disabled, QSpinBox::down-arrow:off, QDoubleSpinBox::down-arrow:disabled, QDoubleSpinBox::down-arrow:off {{ image: url("{asset_dir}/chevron-down-disabled.png"); }}
QCheckBox {{ spacing: 7px; color: {text}; background: transparent; }}
QCheckBox:disabled {{ color: {disabled_text}; }}
QCheckBox:focus {{ color: {brand}; }}
QPlainTextEdit {{ background: {sidebar}; color: {text}; border: 1px solid {border}; border-radius: 16px; padding: 8px; font-family: "Consolas", "Microsoft YaHei UI", "Microsoft YaHei"; font-size: 12px; selection-background-color: {selection}; selection-color: {text}; }}
QPlainTextEdit:focus {{ border-color: {brand}; }}
QScrollBar:vertical {{ width: 7px; background: transparent; margin: 3px 0; }}
QScrollBar:horizontal {{ height: 7px; background: transparent; margin: 0 3px; }}
QScrollBar::handle:vertical {{ min-height: 28px; background: {scroll}; border-radius: 3px; }}
QScrollBar::handle:horizontal {{ min-width: 28px; background: {scroll}; border-radius: 3px; }}
QScrollBar::handle:hover {{ background: {scroll_hover}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0px; height: 0px; background: transparent; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
QToolTip {{ color: {text}; background: {base}; border: 1px solid {border}; padding: 5px; }}
QMessageBox {{ background: {surface}; }}
'''.format(asset_dir=ASSET_DIR, **COLORS)
