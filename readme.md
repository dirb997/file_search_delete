## File Search and Delete CLI

A Python command-line tool for finding files by name and removing selected results. Choose to move files to the system Trash (recommended) or permanently delete them. The tool asks you to confirm before changing files and reports any operation that fails.

After confirming, the CLI displays a progress bar as it processes the selected files and reports how long the batch took. Search operations also show a spinner while scanning.

### Requirements

- Python 3
- macOS or another operating system supported by [Send2Trash](https://pypi.org/project/Send2Trash/)

### Install

Clone this repository, then install its dependencies:

```bash
python3 -m pip install -r requirements.txt
```

### Run

```bash
python3 search_tool.py
```

Enter a filename or part of a filename, choose the directory to search, select one or more matching files, choose a removal mode, and confirm the operation. The search skips common generated or metadata directories such as `.git`, `node_modules`, and virtual environments.

The interface language is configured in `locales.py` with `CURRENT_LANG` (`"en"` or `"es"`). English is used as the fallback for an unsupported language code.

### Screenshots

<img width="520" height="78" alt="Screenshot 2026-08-29 at 23 40 43" src="https://github.com/user-attachments/assets/6f8972ae-614b-45c5-bc1a-c59a613e4693" />
<br>↓</br>
<img width="336" height="43" alt="Screenshot 2026-08-29 at 23 40 49" src="https://github.com/user-attachments/assets/8a6571cd-aef8-4ce8-8e2d-6e649053d96f" />
<br>↓</br>
<img width="1370" height="316" alt="Screenshot 2026-08-29 at 23 41 10" src="https://github.com/user-attachments/assets/6ceed6b4-2afd-4d21-ac1a-b26412d6df21" />
<br>↓</br>
<img width="950" height="134" alt="Screenshot 2026-08-29 at 23 41 58" src="https://github.com/user-attachments/assets/5ba12ad9-2d71-4f0b-9dea-f877a5122687" />
