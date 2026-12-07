**🇬🇧 English** | [🇷🇺 Русский](README.md)

<div align="center">

   # 🛡️ SKILLs Security Scanner (GUI for NVIDIA SkillSpector)

   ![Version](https://img.shields.io/badge/version-0.1_Alpha-52B765)
   ![License](https://img.shields.io/badge/license-GPL%20v3-blue)
   ![Python](https://img.shields.io/badge/python-3.10%2B-yellow)
   ![Core](https://img.shields.io/badge/core-NVIDIA%20SkillSpector-76B900)

  <a href="https://boosty.to/artgourieff" target="_blank">
    <img src="https://lovemet.ru/img/boosty.jpg" width="108" alt="Support Me on Boosty"/>
    <br>
    <sup>
      Support the Author
    </sup>
  </a>

  <a href="https://t.me/reactor_faceswap" target="_blank"><img src="https://img.shields.io/badge/ReActor-2CA5E0?style=for-the-badge&logo=Telegram&logoColor=white&labelColor=blue"></img></a>
  <a href="https://t.me/artgourieff" target="_blank"><img src="https://img.shields.io/badge/ArtGourieff-2CA5E0?style=for-the-badge&logo=Telegram&logoColor=white&labelColor=blue"></img></a>

  <hr>

</div>

A lightweight, user-friendly desktop GUI wrapper for **[NVIDIA SkillSpector](https://github.com/NVIDIA/SkillSpector)** — a security scanner for AI agent skills (`SKILL.md`, scripts, archives, and repositories).

Built with **PyQt6**, featuring an eye-friendly Matrix-inspired dark theme, Drag & Drop support, and both static and semantic LLM-powered security audits.

<!-- Uncomment and replace with your screenshot URL after uploading
![Screenshot](assets/screenshot_dark.png)
-->

---

## ✨ Features

* **Drag & Drop:** Drop a skill folder, a catalog of skills, a `.zip` archive, a `SKILL.md` file, or paste a GitHub URL directly into the window.
* **Two-Stage Security Audit:**
  * **Fast Static Analysis** (default, `--no-llm`) — instant check for prompt injection, data exfiltration, tool misuse, MCP rug-pull risks, YARA rules, and AST/taint analysis.
  * **Semantic LLM Audit** (optional) — deep intent and policy analysis via **Ollama** (local), **LM Studio / vLLM**, **NVIDIA NIM**, **OpenAI**, or **Anthropic**.
* **Batch / Recursive Scanning (`--recursive`):** Scan directories containing multiple unpacked skills at once (up to 500) with an aggregated Markdown summary table.
* **Clear Visual Verdicts:** Color-coded status banner (`SAFE`, `CAUTION`, `DO NOT INSTALL`) with risk score (`0–100`) and severity level.
* **Report Export:** Save full security reports as `.md` (Markdown) or `.json` in one click, plus a built-in **Console / Technical Log** tab.
* **Customizable UI:**
  * **Themes:** Matrix-style eye-friendly Dark theme & clean Light theme.
  * **Languages:** Instant **EN / RU** interface toggle (plus optional Russian output for LLM audits).
  * **Persistent Settings:** Automatically saves your theme, language, and LLM provider configuration locally (`gui_settings.json`).

---

## 🚀 Installation & Usage

### Option 1: Portable Build for Windows (Recommended)
No Python installation required.

1. Download the latest portable `.zip` archive from the **[Releases](../../releases)** page.
2. Extract it to any folder.
3. Run **`Start_GUI.bat`**.
4. *(Optional)* Run **`Update_SkillSpector.bat`** anytime to update the underlying NVIDIA SkillSpector core to the latest version from PyPI.

---

### Option 2: Run from Source (Windows / Linux / macOS)
Requires **Python 3.10+**.

1. Clone the repository:
   ```bash
   git clone https://github.com/Gourieff/SKILLs-Security-Scaner.git
   cd SKILLs-Security-Scaner
   ```
2. Create and activate a virtual environment (recommended):
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux / macOS:
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Launch the application:
   ```bash
   python gui_app.py
   ```

> **Tip:** You can also pass a target path directly as a command-line argument:
> ```bash
> python gui_app.py "path/to/folder_or_skill.md_or_archive.zip"
> ```

---

## 🤖 Supported LLM Providers (Optional Stage 2)

| Provider | Local / Cloud | API Key Required |
| :--- | :--- | :--- |
| **Ollama** | Local (`http://localhost:11434/v1`) | No |
| **LM Studio / vLLM** | Local / Custom OpenAI-compatible | Optional |
| **NVIDIA NIM API** | Cloud (`build.nvidia.com`) | Yes |
| **OpenAI API** | Cloud | Yes |
| **Anthropic API** | Cloud | Yes |

---

## 📝 Notes on Recursive Scanning
* `--recursive` scans **unpacked skill subfolders** (each containing its own `SKILL.md`) individually and generates a combined summary table.
* If you point the scanner at a folder containing `.zip` archives, SkillSpector will still inspect all files inside those archives, treating them as components of a single combined report.

---

## License

* **GUI Wrapper:** Licensed under the **[GNU General Public License v3.0 (GPL v3)](LICENSE)** (required by PyQt6).
* **Core Engine:** Powered by **[NVIDIA SkillSpector](https://github.com/NVIDIA/SkillSpector)**, licensed under the **Apache License 2.0**.