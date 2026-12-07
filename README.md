<div align="center">

   # 🛡️ SKILLs Security Scanner (GUI для NVIDIA SkillSpector)

   ![Version](https://img.shields.io/badge/version-0.1_Alpha-52B765)
   ![License](https://img.shields.io/badge/license-GPL%20v3-blue)
   ![Python](https://img.shields.io/badge/python-3.10%2B-yellow)
   ![Core](https://img.shields.io/badge/core-NVIDIA%20SkillSpector-76B900)

  <a href="https://boosty.to/artgourieff" target="_blank">
    <img src="https://lovemet.ru/img/boosty.jpg" width="108" alt="Support Me on Boosty"/>
    <br>
    <sup>
      Поддержать автора
    </sup>
  </a>

  <a href="https://t.me/reactor_faceswap" target="_blank"><img src="https://img.shields.io/badge/ReActor-2CA5E0?style=for-the-badge&logo=Telegram&logoColor=white&labelColor=blue"></img></a>
  <a href="https://t.me/artgourieff" target="_blank"><img src="https://img.shields.io/badge/ArtGourieff-2CA5E0?style=for-the-badge&logo=Telegram&logoColor=white&labelColor=blue"></img></a>

  <hr>

[🇬🇧 English](README_EN.md) | **🇷🇺 Русский**

</div>

Лёгкая и удобная графическая оболочка для **[NVIDIA SkillSpector](https://github.com/NVIDIA/SkillSpector)** — сканера безопасности скиллов для ИИ-агентов (`SKILL.md`, скриптов, архивов и репозиториев).

Написана на **PyQt6**, оснащена мягкой тёмной темой в стиле «Матрицы», поддержкой Drag & Drop, а также статическим и семантическим (LLM) аудитом безопасности.

<!-- Раскомментируйте и укажите путь к скриншоту после загрузки
![Скриншот](assets/screenshot_dark.png)
-->

---

## ✨ Возможности

* **Drag & Drop:** перетаскивайте папку со скиллом, каталог скиллов, `.zip`-архив, файл `SKILL.md` или вставляйте ссылку на GitHub прямо в окно.
* **Двухэтапный аудит безопасности:**
  * **Быстрый статический анализ** (по умолчанию, `--no-llm`) — мгновенная проверка на prompt injection, утечку данных, злоупотребление инструментами, риски MCP rug-pull, правила YARA и AST/taint-анализ.
  * **Семантический LLM-аудит** (опционально) — глубокий анализ намерений и политик через **Ollama** (локально), **LM Studio / vLLM**, **NVIDIA NIM**, **OpenAI** или **Anthropic**.
* **Пакетное / рекурсивное сканирование (`--recursive`):** проверка каталогов с множеством распакованных скиллов за один запуск (до 500 шт.) со сводной Markdown-таблицей.
* **Наглядные вердикты:** цветная карточка статуса (`SAFE`, `CAUTION`, `DO NOT INSTALL`) с баллом риска (`0–100`) и уровнем критичности.
* **Экспорт отчётов:** сохранение полных отчётов в `.md` (Markdown) или `.json` в один клик, а также встроенная вкладка **«Консоль / Технический лог»**.
* **Удобный интерфейс:**
  * **Темы:** мягкая тёмная тема в стиле «Матрицы» и светлая тема.
  * **Языки:** мгновенное переключение интерфейса **RU / EN** (плюс опция ответов LLM на русском языке).
  * **Сохранение настроек:** тема, язык и параметры LLM автоматически сохраняются локально (`gui_settings.json`).

---

## 🚀 Установка и запуск

### Вариант 1: Готовая портативная сборка для Windows (Рекомендуется)
Установка Python не требуется.

1. Скачайте последний портативный `.zip`-архив на странице **[Releases](../../releases)**.
2. Распакуйте его в любую папку.
3. Запустите **`Start_GUI.bat`**.
4. *(Опционально)* В любой момент запускайте **`Update_SkillSpector.bat`**, чтобы обновить ядро NVIDIA SkillSpector до последней версии с PyPI.

---

### Вариант 2: Запуск из исходников (Windows / Linux / macOS)
Требуется **Python 3.10+**.

1. Клонируйте репозиторий:
   ```bash
   git clone https://github.com/Gourieff/SKILLs-Security-Scaner.git
   cd SKILLs-Security-Scaner
   ```
2. Создайте и активируйте виртуальное окружение (рекомендуется):
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux / macOS:
   source venv/bin/activate
   ```
3. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
4. Запустите приложение:
   ```bash
   python gui_app.py
   ```

> **Совет:** путь к цели можно передавать напрямую аргументом командной строки:
> ```bash
> python gui_app.py "path/to/folder_or_skill.md_or_archive.zip"
> ```

---

## 🤖 Поддерживаемые LLM-провайдеры (опциональный 2-й этап)

| Провайдер | Локально / Облако | Нужен API-ключ |
| :--- | :--- | :--- |
| **Ollama** | Локально (`http://localhost:11434/v1`) | Нет |
| **LM Studio / vLLM** | Локально / свой OpenAI-совместимый | Опционально |
| **NVIDIA NIM API** | Облако (`build.nvidia.com`) | Да |
| **OpenAI API** | Облако | Да |
| **Anthropic API** | Облако | Да |

---

## 📝 Заметка о рекурсивном сканировании (`--recursive`)
* Режим `--recursive` ищет и проверяет по отдельности **распакованные подпапки со скиллами** (где в каждой лежит свой `SKILL.md`), формируя общую сводную таблицу.
* Если указать папку с `.zip`-архивами, SkillSpector всё равно просканирует все файлы внутри них, но объединит результаты в один общий отчёт.

---

## Лицензия

* **Графическая оболочка (GUI):** распространяется под лицензией **[GNU General Public License v3.0 (GPL v3)](LICENSE)** (требование PyQt6).
* **Ядро сканера:** работает на базе **[NVIDIA SkillSpector](https://github.com/NVIDIA/SkillSpector)** под лицензией **Apache License 2.0**.