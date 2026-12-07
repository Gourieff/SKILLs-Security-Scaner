import os
import re
import sys
import json
import subprocess
from pathlib import Path
import ctypes

from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QIcon, QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QComboBox, QCheckBox, QTextBrowser,
    QTextEdit, QFileDialog, QFrame, QTabWidget, QProgressBar, QMessageBox,
    QGridLayout, QGroupBox
)

from importlib.metadata import version, PackageNotFoundError

__VERSION__ = "0.1 [Alpha]"

BASE_DIR = Path(__file__).absolute().parent
PYTHON_EXE = BASE_DIR / "python_embeded" / "python.exe"
SETTINGS_FILE = BASE_DIR / "gui_settings.json"
try:
    CORE_VERSION = version("skillspector")
except PackageNotFoundError:
    CORE_VERSION = "[not installed]"

# Словари локализации (Русский / Английский)
LANG = {
    "ru": {
        "drop_hint": "🛡️ <b>NVIDIA SkillSpector</b> — перетащите папку со скиллом (или каталог скиллов), <b>.zip</b> архив, файл <b>SKILL.md</b> или вставьте GitHub URL",
        "target_group": "Цель для проверки (Target)",
        "target_placeholder": "Путь к папке скилла, каталогу, SKILL.md, .zip или GitHub URL...",
        "btn_folder": "📁 Папка",
        "btn_file": "📄 Файл / ZIP",
        "scan_btn": "🚀 Запустить проверку",
        "recursive_cb": "Рекурсивный поиск (--recursive) — проверять все подпапки со скиллами по отдельности (до 500 шт.)",
        "llm_group": "Параметры анализа и семантического LLM-аудита",
        "use_llm_cb": "Включить второй этап: семантический анализ через LLM (без флага --no-llm)",
        "ru_lang_cb": "Ответы LLM на русском (SKILLSPECTOR_OUTPUT_LANGUAGE=Russian)",
        "lbl_provider": "Провайдер:",
        "lbl_model": "Модель:",
        "lbl_base_url": "Base URL:",
        "lbl_api_key": "API Ключ:",
        "lbl_exclude": "Исключить (--exclude):",
        "exclude_placeholder": "Только для одиночного скилла, через запятую: tests/*, fixtures/*.json",
        "status_idle": "Статус: Ожидание запуска проверки...",
        "status_scanning": "⏳ Выполняется сканирование... Пожалуйста, подождите.",
        "status_error": "❌ Ошибка выполнения анализа (Exit Code 2). Проверьте вкладку «Консоль».",
        "btn_save_md": "💾 Сохранить .MD",
        "btn_save_json": "📦 Сохранить .JSON",
        "tab_report": "📊 Отчёт безопасности (Markdown)",
        "tab_console": "🖥 Консоль / Технический лог",
        "msg_warning_title": "Внимание",
        "msg_warning_text": "Укажите папку, файл или GitHub URL для проверки!",
        "msg_json_title": "JSON",
        "msg_json_text": "JSON-данные доступны после завершения проверки.",
        "api_key_placeholder": "Не нужен для Ollama",
        "providers": [
            "Ollama (локальный, без ключа)",
            "LM Studio / vLLM (OpenAI-совместимый)",
            "NVIDIA NIM API (build.nvidia.com)",
            "OpenAI API",
            "Anthropic API"
        ]
    },
    "en": {
        "drop_hint": "🛡️ <b>NVIDIA SkillSpector</b> — drop a skill folder (or skills catalog), <b>.zip</b> archive, <b>SKILL.md</b> file or paste GitHub URL here",
        "target_group": "Scan Target",
        "target_placeholder": "Path to skill folder, catalog, SKILL.md, .zip or GitHub URL...",
        "btn_folder": "📁 Folder",
        "btn_file": "📄 File / ZIP",
        "scan_btn": "🚀 Start Scan",
        "recursive_cb": "Recursive search (--recursive) — check all subfolders with skills individually (up to 500)",
        "llm_group": "Analysis Parameters & Semantic LLM Audit",
        "use_llm_cb": "Enable second stage: semantic LLM analysis (omit --no-llm flag)",
        "ru_lang_cb": "LLM answers in Russian (SKILLSPECTOR_OUTPUT_LANGUAGE=Russian)",
        "lbl_provider": "Provider:",
        "lbl_model": "Model:",
        "lbl_base_url": "Base URL:",
        "lbl_api_key": "API Key:",
        "lbl_exclude": "Exclude (--exclude):",
        "exclude_placeholder": "For single skill only, comma separated: tests/*, fixtures/*.json",
        "status_idle": "Status: Waiting to start scan...",
        "status_scanning": "⏳ Scanning in progress... Please wait.",
        "status_error": "❌ Analysis execution error (Exit Code 2). Check the 'Console' tab.",
        "btn_save_md": "💾 Save .MD",
        "btn_save_json": "📦 Save .JSON",
        "tab_report": "📊 Security Report (Markdown)",
        "tab_console": "🖥 Console / Technical Log",
        "msg_warning_title": "Warning",
        "msg_warning_text": "Please specify a folder, file, or GitHub URL to scan!",
        "msg_json_title": "JSON",
        "msg_json_text": "JSON data is available after the scan completes.",
        "api_key_placeholder": "Not required for Ollama",
        "providers": [
            "Ollama (local, no key required)",
            "LM Studio / vLLM (OpenAI-compatible)",
            "NVIDIA NIM API (build.nvidia.com)",
            "OpenAI API",
            "Anthropic API"
        ]
    }
}

NVIDIA_DARK_QSS = """
QMainWindow, QWidget {
    background-color: #0D120E;
    color: #A8C2AE;
    font-family: 'Segoe UI', sans-serif;
    font-size: 13px;
}
QGroupBox {
    border: 1px solid #202E23;
    border-radius: 8px;
    margin-top: 10px;
    padding-top: 12px;
    font-weight: bold;
    color: #52B765;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
}
QLineEdit, QComboBox {
    background-color: #131B15;
    border: 1px solid #243628;
    border-radius: 6px;
    padding: 7px 10px;
    color: #B6CEBC;
}
QLineEdit:focus, QComboBox:focus {
    border: 1px solid #489E59;
}
QLineEdit:disabled, QComboBox:disabled {
    background-color: #101611;
    color: #4E6353;
    border-color: #1A261D;
}
QComboBox QAbstractItemView {
    background-color: #131B15;
    color: #B6CEBC;
    selection-background-color: #213826;
    selection-color: #D2E8D6;
}
QPushButton {
    background-color: #17221A;
    border: 1px solid #273B2C;
    border-radius: 6px;
    padding: 8px 14px;
    font-weight: 600;
    color: #B0C9B6;
}
QPushButton:hover {
    background-color: #1F2E23;
    border-color: #395941;
}
QPushButton#scanBtn {
    background-color: #256133;
    border: 1px solid #358246;
    color: #D5EBD9;
    font-size: 14px;
    font-weight: bold;
    padding: 10px 22px;
}
QPushButton#scanBtn:hover {
    background-color: #2E753E;
    border-color: #459E58;
}
QPushButton#scanBtn:disabled {
    background-color: #17241A;
    border-color: #223326;
    color: #526656;
}
QTabWidget::pane {
    border: 1px solid #202E23;
    border-radius: 6px;
    background-color: #101712;
}
QTabBar::tab {
    background-color: #131B15;
    border: 1px solid #202E23;
    padding: 8px 16px;
    margin-right: 4px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    color: #637D69;
}
QTabBar::tab:selected {
    background-color: #101712;
    border-bottom-color: #101712;
    color: #52B765;
    font-weight: bold;
}
QTextBrowser, QTextEdit {
    background-color: #101712;
    border: none;
    padding: 10px;
    color: #A8C2AE;
    font-size: 13px;
}
QProgressBar {
    border: 1px solid #202E23;
    border-radius: 5px;
    background-color: #131B15;
    text-align: center;
    height: 10px;
}
QProgressBar::chunk {
    background-color: #3B8F4C;
    border-radius: 4px;
}
"""

NVIDIA_LIGHT_QSS = """
QMainWindow, QWidget {
    background-color: #F4F6F8;
    color: #1E293B;
    font-family: 'Segoe UI', sans-serif;
    font-size: 13px;
}
QGroupBox {
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    margin-top: 10px;
    padding-top: 12px;
    font-weight: bold;
    color: #4D7C0F;
    background-color: #FFFFFF;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    background-color: transparent;
}
QLabel, QCheckBox {
    background-color: transparent;
    color: #1E293B;
}
QLineEdit, QComboBox {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 7px 10px;
    color: #0F172A;
}
QLineEdit:focus, QComboBox:focus {
    border: 1px solid #65A30D;
}
QLineEdit:disabled, QComboBox:disabled {
    background-color: #F1F5F9;
    color: #94A3B8;
}
QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    color: #0F172A;
    selection-background-color: #E2E8F0;
    selection-color: #0F172A;
}
QPushButton {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 8px 14px;
    font-weight: 600;
    color: #1E293B;
}
QPushButton:hover {
    background-color: #E2E8F0;
    border-color: #94A3B8;
}
QPushButton#scanBtn {
    background-color: #76B900;
    border: 1px solid #65A30D;
    color: #0B0D0F;
    font-size: 14px;
    font-weight: bold;
    padding: 10px 22px;
}
QPushButton#scanBtn:hover {
    background-color: #84CE00;
}
QPushButton#scanBtn:disabled {
    background-color: #D9E6C3;
    border-color: #C5D9A7;
    color: #64748B;
}
QTabWidget::pane {
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    background-color: #FFFFFF;
}
QTabBar::tab {
    background-color: #E2E8F0;
    border: 1px solid #CBD5E1;
    padding: 8px 16px;
    margin-right: 4px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    color: #475569;
}
QTabBar::tab:selected {
    background-color: #FFFFFF;
    border-bottom-color: #FFFFFF;
    color: #4D7C0F;
    font-weight: bold;
}
QTextBrowser, QTextEdit {
    background-color: #FFFFFF;
    border: none;
    padding: 10px;
    color: #1E293B;
    font-size: 13px;
}
QProgressBar {
    border: 1px solid #CBD5E1;
    border-radius: 5px;
    background-color: #E2E8F0;
    text-align: center;
    height: 10px;
}
QProgressBar::chunk {
    background-color: #65A30D;
    border-radius: 4px;
}
"""

BANNER_STYLES = {
    "dark": {
        "idle": ("#131B15", "1px solid #202E23", "#A8C2AE"),
        "scanning": ("#13221C", "1px solid #2E6F5E", "#7CC4B2"),
        "error": ("#291618", "1px solid #993D45", "#D48A90"),
        "danger": ("#2E1418", "2px solid #B03A48", "#DF949C"),
        "caution": ("#292313", "2px solid #A67C2E", "#D6BC7C"),
        "safe": ("#122618", "2px solid #2E7D44", "#7BC98E"),
    },
    "light": {
        "idle": ("#FFFFFF", "1px solid #CBD5E1", "#1E293B"),
        "scanning": ("#EFF6FF", "1px solid #3B82F6", "#1D4ED8"),
        "error": ("#FEF2F2", "1px solid #EF4444", "#B91C1C"),
        "danger": ("#FFF1F2", "2px solid #E11D48", "#9F1239"),
        "caution": ("#FFFBEB", "2px solid #D97706", "#92400E"),
        "safe": ("#F0FDF4", "2px solid #16A34A", "#166534"),
    }
}

ANSI_ESCAPE_RE = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")


def strip_ansi(text: str) -> str:
    return ANSI_ESCAPE_RE.sub("", text)


def extract_json_from_stdout(stdout_text: str) -> dict:
    """Безопасно извлекает JSON-объект из stdout, даже если перед ним были сообщения прогресса."""
    clean = strip_ansi(stdout_text).strip()
    start = clean.find("{")
    end = clean.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(clean[start:end + 1])
        except Exception:
            pass
    return {}


def format_multi_skill_markdown(json_data: dict, fallback_text: str) -> str:
    """Формирует красивый Markdown-отчёт для мульти-скана (--recursive) из JSON."""
    if not json_data.get("multi_skill"):
        return fallback_text

    lines = [
        "# 📦 Сводный отчёт по каталогу скиллов (`--recursive`)",
        "",
        f"- **Всего найдено скиллов:** `{json_data.get('skill_count', '—')}`",
        f"- **Проверено:** `{json_data.get('skills_scanned', '—')}` (пропущено: `{json_data.get('skills_omitted', 0)}`)",
        f"- **Максимальный балл риска:** **{json_data.get('max_risk_score', 0)} / 100**",
        f"- **Общий вердикт:** **{json_data.get('risk_recommendation', '—')}**",
        "",
    ]

    skills_list = (
        json_data.get("skills")
        or json_data.get("results")
        or json_data.get("skill_results")
        or []
    )
    if isinstance(skills_list, list) and skills_list:
        lines.extend([
            "## Результаты по каждому скиллу",
            "",
            "| Скилл / Папка | Балл риска | Уровень | Находок | Вердикт |",
            "|---|---|---|---|---|"
        ])
        for item in skills_list:
            if not isinstance(item, dict):
                continue
            name = item.get("skill_name") or item.get("name") or item.get("path") or "unknown"
            score = item.get("risk_score", item.get("score", 0))
            sev = item.get("risk_severity") or item.get("severity") or "LOW"
            findings = item.get("findings_count", item.get("findings", 0))
            if isinstance(findings, list):
                findings = len(findings)
            rec = item.get("risk_recommendation") or item.get("recommendation") or "—"
            lines.append(f"| **{name}** | `{score}/100` | `{sev}` | {findings} | **{rec}** |")
        lines.append("")

    if fallback_text.strip():
        lines.extend([
            "---",
            "### Детальный вывод сканера",
            "```text",
            fallback_text.strip(),
            "```"
        ])
    return "\n".join(lines)


class ScanWorker(QThread):
    finished_signal = pyqtSignal(int, str, str, dict)

    def __init__(self, target: str, recursive: bool, use_llm: bool, llm_cfg: dict, exclude_pat: str):
        super().__init__()
        self.target = target
        self.recursive = recursive
        self.use_llm = use_llm
        self.llm_cfg = llm_cfg
        self.exclude_pat = exclude_pat

    def run(self):
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env["NO_COLOR"] = "1"
        env["TERM"] = "dumb"

        scripts_dir = str(BASE_DIR / "python_embeded" / "Scripts")
        py_dir = str(BASE_DIR / "python_embeded")
        env["PATH"] = f"{py_dir};{scripts_dir};{env.get('PATH', '')}"

        if self.use_llm:
            provider = self.llm_cfg.get("provider", "ollama")
            model = self.llm_cfg.get("model", "").strip()
            api_key = self.llm_cfg.get("api_key", "").strip()
            base_url = self.llm_cfg.get("base_url", "").strip()
            ru_lang = self.llm_cfg.get("ru_lang", True)

            env["SKILLSPECTOR_PROVIDER"] = provider
            if model:
                env["SKILLSPECTOR_MODEL"] = model
            if ru_lang:
                env["SKILLSPECTOR_OUTPUT_LANGUAGE"] = "Russian"

            if provider == "ollama":
                env["OLLAMA_BASE_URL"] = base_url or "http://localhost:11434/v1"
            elif provider == "openai_compatible":
                env["SKILLSPECTOR_COMPAT_BASE_URL"] = base_url or "http://localhost:1234/v1"
                env["SKILLSPECTOR_COMPAT_API_KEY"] = api_key or "local-key"
            elif provider == "openai":
                env["OPENAI_API_KEY"] = api_key
                if base_url:
                    env["OPENAI_BASE_URL"] = base_url
            elif provider == "nv_build":
                env["NVIDIA_INFERENCE_KEY"] = api_key
            elif provider == "anthropic":
                env["ANTHROPIC_API_KEY"] = api_key

        py_exec = str(PYTHON_EXE if PYTHON_EXE.exists() else sys.executable)

        bootstrap_code = (
            "import sys; from skillspector import cli; "
            "setattr(cli, '_MULTI_SKILL_MAX_SKILLS', 500); "
            "sys.exit(cli.app())"
        )

        use_recursive = self.recursive
        target_path = Path(self.target)
        if target_path.is_dir():
            has_root_skill = (target_path / "SKILL.md").exists() or (target_path / "skill.md").exists()
            if not has_root_skill:
                use_recursive = True

        base_cmd = [py_exec, "-c", bootstrap_code, "scan", self.target]
        if use_recursive:
            base_cmd.append("--recursive")
        if not self.use_llm:
            base_cmd.append("--no-llm")

        if self.exclude_pat and not use_recursive:
            for pat in [p.strip() for p in self.exclude_pat.split(",") if p.strip()]:
                base_cmd.extend(["--exclude", pat])

        creation_flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0

        try:
            cmd_md = base_cmd + ["--format", "markdown"]
            proc_md = subprocess.run(
                cmd_md, env=env, capture_output=True, text=True,
                encoding="utf-8", errors="replace", creationflags=creation_flags
            )
            md_stdout = strip_ansi(proc_md.stdout or "")
            md_stderr = strip_ansi(proc_md.stderr or "")

            json_data = {}
            if not self.use_llm or use_recursive:
                cmd_json = base_cmd + ["--format", "json"]
                proc_json = subprocess.run(
                    cmd_json, env=env, capture_output=True, text=True,
                    encoding="utf-8", errors="replace", creationflags=creation_flags
                )
                json_data = extract_json_from_stdout(proc_json.stdout or "")

            if json_data.get("multi_skill"):
                md_content = format_multi_skill_markdown(json_data, md_stdout)
            else:
                md_content = md_stdout.strip()
                if not md_content and json_data:
                    md_content = "```json\n" + json.dumps(json_data, indent=2, ensure_ascii=False) + "\n```"
                elif not md_content:
                    md_content = md_stderr or "Отчёт пуст. Проверьте вкладку «Консоль / Технический лог»."

            raw_log = (
                f"=== Команда ===\n{' '.join(cmd_md)}\n\n"
                f"=== Режим ===\n{'Рекурсивный мульти-скан (--recursive)' if use_recursive else 'Одиночный скилл'}\n\n"
                f"=== Код возврата: {proc_md.returncode} ===\n"
                f"(0 = SAFE/CAUTION, 1 = DO_NOT_INSTALL, 2 = Ошибка выполнения)\n\n"
                f"=== STDERR (Прогресс и диагностика) ===\n{md_stderr}\n\n"
                f"=== STDOUT ===\n{md_stdout}"
            )

            self.finished_signal.emit(proc_md.returncode, md_content, raw_log, json_data)
        except Exception as e:
            self.finished_signal.emit(2, f"### Ошибка запуска\n\n`{e}`", str(e), {})


class SkillSpectorGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"SKILLs Security Scanner {__VERSION__} by ArtGourieff | Core: NVIDIA SkillSpector {CORE_VERSION}")
        # self.resize(1020, 780)
        self.setAcceptDrops(True)
        self.last_md = ""
        self.last_json = {}
        self.current_theme = "light"
        self.banner_state = "idle"
        self.current_lang = "ru"

        self._init_ui()
        self._load_settings()
        self.apply_theme()
        self.apply_lang()

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(16, 14, 16, 14)
        main_layout.setSpacing(10)

        # Заголовок + Drag & Drop подсказка + Кнопка переключения темы и языка
        self.header_frame = QFrame()
        header_layout = QHBoxLayout(self.header_frame)
        header_layout.setContentsMargins(12, 8, 12, 8)

        self.title_lbl = QLabel()
        self.title_lbl.setWordWrap(True)
        header_layout.addWidget(self.title_lbl, stretch=1)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(6)

        self.lang_btn = QPushButton()
        self.lang_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.lang_btn.clicked.connect(self.toggle_lang)
        btn_layout.addWidget(self.lang_btn)

        self.theme_btn = QPushButton()
        self.theme_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_btn.clicked.connect(self.toggle_theme)
        btn_layout.addWidget(self.theme_btn)

        header_layout.addLayout(btn_layout)
        main_layout.addWidget(self.header_frame)

        # Блок выбора цели
        self.target_group = QGroupBox()
        target_vlayout = QVBoxLayout(self.target_group)

        target_hlayout = QHBoxLayout()
        self.target_input = QLineEdit()
        self.btn_dir = QPushButton()
        self.btn_dir.clicked.connect(self.browse_folder)
        self.btn_file = QPushButton()
        self.btn_file.clicked.connect(self.browse_file)
        self.scan_btn = QPushButton()
        self.scan_btn.setObjectName("scanBtn")
        self.scan_btn.clicked.connect(self.start_scan)

        target_hlayout.addWidget(self.target_input, stretch=1)
        target_hlayout.addWidget(self.btn_dir)
        target_hlayout.addWidget(self.btn_file)
        target_hlayout.addWidget(self.scan_btn)
        target_vlayout.addLayout(target_hlayout)

        self.recursive_cb = QCheckBox()
        self.recursive_cb.setChecked(False)
        target_vlayout.addWidget(self.recursive_cb)
        main_layout.addWidget(self.target_group)

        # Блок настроек анализа и LLM
        self.llm_group = QGroupBox()
        llm_grid = QGridLayout(self.llm_group)

        self.use_llm_cb = QCheckBox()
        self.use_llm_cb.toggled.connect(self._toggle_llm_fields)
        llm_grid.addWidget(self.use_llm_cb, 0, 0, 1, 2)

        self.ru_lang_cb = QCheckBox()
        self.ru_lang_cb.setChecked(True)
        llm_grid.addWidget(self.ru_lang_cb, 0, 2, 1, 2)

        self.lbl_provider = QLabel()
        llm_grid.addWidget(self.lbl_provider, 1, 0)
        self.provider_combo = QComboBox()
        self.provider_combo.addItems(LANG[self.current_lang]["providers"])
        self.provider_combo.currentIndexChanged.connect(self._on_preset_changed)
        llm_grid.addWidget(self.provider_combo, 1, 1)

        self.lbl_model = QLabel()
        llm_grid.addWidget(self.lbl_model, 1, 2)
        self.model_input = QLineEdit("llama3.1:8b")
        llm_grid.addWidget(self.model_input, 1, 3)

        self.lbl_base_url = QLabel()
        llm_grid.addWidget(self.lbl_base_url, 2, 0)
        self.base_url_input = QLineEdit("http://localhost:11434/v1")
        llm_grid.addWidget(self.base_url_input, 2, 1)

        self.lbl_api_key = QLabel()
        llm_grid.addWidget(self.lbl_api_key, 2, 2)
        self.api_key_input = QLineEdit()
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        llm_grid.addWidget(self.api_key_input, 2, 3)

        self.lbl_exclude = QLabel()
        llm_grid.addWidget(self.lbl_exclude, 3, 0)
        self.exclude_input = QLineEdit()
        llm_grid.addWidget(self.exclude_input, 3, 1, 1, 3)

        main_layout.addWidget(self.llm_group)
        self._toggle_llm_fields(False)

        # Индикатор прогресса и карточка вердикта
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.hide()
        main_layout.addWidget(self.progress)

        self.verdict_banner = QFrame()
        vb_layout = QHBoxLayout(self.verdict_banner)
        self.verdict_label = QLabel()
        vb_layout.addWidget(self.verdict_label)
        vb_layout.addStretch()

        self.btn_save_md = QPushButton()
        self.btn_save_md.clicked.connect(self.save_markdown)
        self.btn_save_json = QPushButton()
        self.btn_save_json.clicked.connect(self.save_json)
        vb_layout.addWidget(self.btn_save_md)
        vb_layout.addWidget(self.btn_save_json)
        main_layout.addWidget(self.verdict_banner)

        # Вкладки с отчётом и логом
        self.tabs = QTabWidget()
        self.report_viewer = QTextBrowser()
        self.report_viewer.setOpenExternalLinks(True)
        self.log_viewer = QTextEdit()
        self.log_viewer.setReadOnly(True)
        self.log_viewer.setFont(QFont("Consolas", 10))

        self.tabs.addTab(self.report_viewer, "")
        self.tabs.addTab(self.log_viewer, "")
        main_layout.addWidget(self.tabs, stretch=1)

    def toggle_theme(self):
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        self.apply_theme()
        self._save_settings()

    def toggle_lang(self):
        self.current_lang = "en" if self.current_lang == "ru" else "ru"
        self.apply_lang()
        self._save_settings()

    def apply_theme(self):
        app = QApplication.instance()
        if self.current_theme == "light":
            app.setStyleSheet(NVIDIA_LIGHT_QSS)
            self.theme_btn.setText("🌙")
            self.header_frame.setStyleSheet(
                "QFrame { background-color: #FFFFFF; border: 1px dashed #94A3B8; border-radius: 8px; }"
            )
            self.title_lbl.setStyleSheet("border: none; color: #334155; font-size: 13px;")
            self.use_llm_cb.setStyleSheet("font-weight: bold; color: #0F172A;")
        else:
            app.setStyleSheet(NVIDIA_DARK_QSS)
            self.theme_btn.setText("☀️")
            self.header_frame.setStyleSheet(
                "QFrame { background-color: #131B15; border: 1px dashed #2E4534; border-radius: 8px; }"
            )
            self.title_lbl.setStyleSheet("border: none; color: #8FA895; font-size: 13px;")
            self.use_llm_cb.setStyleSheet("font-weight: bold; color: #B6CEBC;")

        self._update_banner_style()

    def apply_lang(self):
        t = LANG[self.current_lang]

        # Кнопка языка
        self.lang_btn.setText("EN" if self.current_lang == "ru" else "RU")

        # Перевод всех текстов
        self.title_lbl.setText(t["drop_hint"])
        self.target_group.setTitle(t["target_group"])
        self.target_input.setPlaceholderText(t["target_placeholder"])
        self.btn_dir.setText(t["btn_folder"])
        self.btn_file.setText(t["btn_file"])
        self.scan_btn.setText(t["scan_btn"])
        self.recursive_cb.setText(t["recursive_cb"])
        self.llm_group.setTitle(t["llm_group"])
        self.use_llm_cb.setText(t["use_llm_cb"])
        self.ru_lang_cb.setText(t["ru_lang_cb"])
        self.lbl_provider.setText(t["lbl_provider"])
        self.lbl_model.setText(t["lbl_model"])
        self.lbl_base_url.setText(t["lbl_base_url"])
        self.lbl_api_key.setText(t["lbl_api_key"])
        self.lbl_exclude.setText(t["lbl_exclude"])
        self.exclude_input.setPlaceholderText(t["exclude_placeholder"])
        self.api_key_input.setPlaceholderText(t["api_key_placeholder"])
        self.btn_save_md.setText(t["btn_save_md"])
        self.btn_save_json.setText(t["btn_save_json"])
        self.tabs.setTabText(0, t["tab_report"])
        self.tabs.setTabText(1, t["tab_console"])

        if self.banner_state == "idle":
            self.verdict_label.setText(t["status_idle"])

        # Обновляем комбобокс провайдеров с сохранением текущего индекса
        curr_idx = self.provider_combo.currentIndex()
        self.provider_combo.blockSignals(True)
        self.provider_combo.clear()
        self.provider_combo.addItems(t["providers"])
        self.provider_combo.setCurrentIndex(max(0, curr_idx))
        self.provider_combo.blockSignals(False)
    
    def _update_banner_style(self):
        theme_map = BANNER_STYLES.get(self.current_theme, BANNER_STYLES["light"])
        bg, border, text_color = theme_map.get(self.banner_state, theme_map["idle"])
        self.verdict_banner.setStyleSheet(
            f"QFrame {{ background-color: {bg}; border: {border}; border-radius: 8px; padding: 6px 10px; }}"
        )
        self.verdict_label.setStyleSheet(
            f"font-size: 14px; font-weight: bold; border: none; background: transparent; color: {text_color};"
        )

    def _toggle_llm_fields(self, enabled: bool):
        self.ru_lang_cb.setEnabled(enabled)
        self.provider_combo.setEnabled(enabled)
        self.model_input.setEnabled(enabled)
        self.base_url_input.setEnabled(enabled)
        self.api_key_input.setEnabled(enabled)

    def _on_preset_changed(self, idx: int):
        if idx == 0:  # Ollama
            self.base_url_input.setEnabled(True)
            self.base_url_input.setText("http://localhost:11434/v1")
            if not self.model_input.text():
                self.model_input.setText("llama3.1:8b")
        elif idx == 1:  # OpenAI-compatible (LM Studio / vLLM)
            self.base_url_input.setEnabled(True)
            self.base_url_input.setText("http://localhost:1234/v1")
        elif idx == 2:  # NVIDIA NIM
            self.base_url_input.setEnabled(False)
            self.model_input.setPlaceholderText("z-ai/glm-5.3")
        elif idx == 3:  # OpenAI
            self.base_url_input.setEnabled(True)
            self.base_url_input.setText("")
            self.base_url_input.setPlaceholderText("api.openai.com")
        elif idx == 4:  # Anthropic
            self.base_url_input.setEnabled(False)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls() or event.mimeData().hasText():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if urls:
                local_path = urls[0].toLocalFile()
                self.target_input.setText(local_path if local_path else urls[0].toString())
        elif event.mimeData().hasText():
            self.target_input.setText(event.mimeData().text().strip())

    def browse_folder(self):
        title = "Выберите папку" if self.current_lang == "ru" else "Select Folder"
        folder = QFileDialog.getExistingDirectory(self, title)
        if folder:
            self.target_input.setText(folder)

    def browse_file(self):
        title = "Выберите SKILL.md или .zip архив" if self.current_lang == "ru" else "Select SKILL.md or .zip archive"
        file_path, _ = QFileDialog.getOpenFileName(
            self, title, "",
            "Skill Files (SKILL.md skill.md *.zip *.md);;All Files (*)"
        )
        if file_path:
            self.target_input.setText(file_path)

    def _get_provider_code(self) -> str:
        idx = self.provider_combo.currentIndex()
        return ["ollama", "openai_compatible", "nv_build", "openai", "anthropic"][idx]

    def start_scan(self):
        target = self.target_input.text().strip().strip('"')
        t = LANG[self.current_lang]
        if not target:
            QMessageBox.warning(self, t["msg_warning_title"], t["msg_warning_text"])
            return

        self._save_settings()
        self.scan_btn.setEnabled(False)
        self.progress.show()
        self.verdict_label.setText(t["status_scanning"])
        self.banner_state = "scanning"
        self._update_banner_style()

        llm_cfg = {
            "provider": self._get_provider_code(),
            "model": self.model_input.text(),
            "base_url": self.base_url_input.text(),
            "api_key": self.api_key_input.text(),
            "ru_lang": self.ru_lang_cb.isChecked()
        }

        self.worker = ScanWorker(
            target=target,
            recursive=self.recursive_cb.isChecked(),
            use_llm=self.use_llm_cb.isChecked(),
            llm_cfg=llm_cfg,
            exclude_pat=self.exclude_input.text().strip()
        )
        self.worker.finished_signal.connect(self.on_scan_finished)
        self.worker.start()

    def on_scan_finished(self, return_code: int, md_text: str, raw_log: str, json_data: dict):
        self.scan_btn.setEnabled(True)
        self.progress.hide()

        self.last_md = md_text
        self.last_json = json_data

        self.report_viewer.setMarkdown(md_text)
        self.log_viewer.setPlainText(raw_log)
        t = LANG[self.current_lang]

        if return_code == 2:
            self.verdict_label.setText(t["status_error"])
            self.banner_state = "error"
            self._update_banner_style()
            self.tabs.setCurrentIndex(1)
            return

        self.tabs.setCurrentIndex(0)

        risk_obj = json_data.get("risk_assessment", {}) if isinstance(json_data.get("risk_assessment"), dict) else {}
        score = (
            json_data.get("risk_score")
            if json_data.get("risk_score") is not None
            else json_data.get("max_risk_score", risk_obj.get("score"))
        )
        severity = (
            json_data.get("risk_severity")
            or risk_obj.get("severity")
            or ""
        )
        verdict = (
            json_data.get("risk_recommendation")
            or json_data.get("recommendation")
            or risk_obj.get("recommendation")
            or ""
        )

        if score is None:
            m_score = re.search(r"(?:Risk Score|Score|балл риска)[:\s\*]*(\d{1,3})\s*/\s*100", md_text, re.I)
            if m_score:
                score = int(m_score.group(1))

        if not severity:
            m_sev = re.search(r"\b(LOW|MEDIUM|HIGH|CRITICAL)\b", md_text)
            if m_sev:
                severity = m_sev.group(1)

        score_str = f"{score}/100" if score is not None else "—"
        multi_prefix = f"[{'Skills' if self.current_lang == 'en' else 'Проверено скиллов'}: {json_data.get('skills_scanned', '—')}]  " if json_data.get("multi_skill") else ""

        if return_code == 1 or (score is not None and score >= 51) or severity in ("HIGH", "CRITICAL") or verdict == "DO_NOT_INSTALL":
            v_text = verdict or "DO NOT INSTALL"
            self.verdict_label.setText(f"🚨 {multi_prefix}VERDICT: {v_text}  |  Risk: {score_str} ({severity or 'HIGH'})")
            self.banner_state = "danger"
        elif (score is not None and 21 <= score <= 50) or severity == "MEDIUM" or verdict == "CAUTION":
            v_text = verdict or "CAUTION"
            self.verdict_label.setText(f"⚠️ {multi_prefix}VERDICT: {v_text}  |  Risk: {score_str} ({severity or 'MEDIUM'})")
            self.banner_state = "caution"
        else:
            v_text = verdict or "SAFE"
            self.verdict_label.setText(f"✅ {multi_prefix}VERDICT: {v_text}  |  Risk: {score_str} ({severity or 'LOW'})")
            self.banner_state = "safe"

        self._update_banner_style()

    def save_markdown(self):
        if not self.last_md:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save Markdown", "skill_report.md", "Markdown (*.md)")
        if path:
            Path(path).write_text(self.last_md, encoding="utf-8")

    def save_json(self):
        t = LANG[self.current_lang]
        if not self.last_json:
            QMessageBox.information(self, t["msg_json_title"], t["msg_json_text"])
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save JSON", "skill_report.json", "JSON (*.json)")
        if path:
            Path(path).write_text(json.dumps(self.last_json, indent=2, ensure_ascii=False), encoding="utf-8")

    def _save_settings(self):
        data = {
            "theme": self.current_theme,
            "lang": self.current_lang,
            "recursive": self.recursive_cb.isChecked(),
            "use_llm": self.use_llm_cb.isChecked(),
            "ru_lang": self.ru_lang_cb.isChecked(),
            "provider_idx": self.provider_combo.currentIndex(),
            "model": self.model_input.text(),
            "base_url": self.base_url_input.text(),
            "api_key": self.api_key_input.text(),
            "exclude": self.exclude_input.text()
        }
        try:
            SETTINGS_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
        except Exception:
            pass

    def _load_settings(self):
        if not SETTINGS_FILE.exists():
            return
        try:
            data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            self.current_theme = data.get("theme", "light")
            self.current_lang = data.get("lang", "ru")
            self.recursive_cb.setChecked(data.get("recursive", False))
            self.use_llm_cb.setChecked(data.get("use_llm", False))
            self.ru_lang_cb.setChecked(data.get("ru_lang", True))
            self.provider_combo.setCurrentIndex(data.get("provider_idx", 0))
            self.model_input.setText(data.get("model", "llama3.1:8b"))
            self.base_url_input.setText(data.get("base_url", "http://localhost:11434/v1"))
            self.api_key_input.setText(data.get("api_key", ""))
            self.exclude_input.setText(data.get("exclude", ""))
        except Exception:
            pass


if __name__ == "__main__":
    if sys.platform == "win32":
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            f"ArtGourieff.SkillSpectorGUI.{__VERSION__}"
        )

    app = QApplication(sys.argv)

    icon_path = BASE_DIR / "icon.ico"
    if not icon_path.exists():
        icon_path = BASE_DIR / "icon.png"

    app_icon = QIcon(str(icon_path)) if icon_path.exists() else None
    if app_icon:
        app.setWindowIcon(app_icon)

    win = SkillSpectorGUI()
    if app_icon:
        win.setWindowIcon(app_icon)

    if len(sys.argv) > 1:
        win.target_input.setText(sys.argv[1])

    win.show()
    sys.exit(app.exec())
