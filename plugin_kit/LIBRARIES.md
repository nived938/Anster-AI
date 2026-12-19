# Libraries Available to JARVIS Plugins

Third-party libraries included in Mark 60's `requirements.txt`:

- UI & Core: `PyQt6`, `sounddevice`, `numpy`, `google-genai`, `httpx`, `onnxruntime`
- Web & Automation: `requests`, `beautifulsoup4`, `playwright`, `ddgs`, `pyautogui`, `pyperclip`, `pygetwindow`, `pywinauto` (Windows)
- Media & Vision: `pillow`, `opencv-python`, `mss`, `yt-dlp`, `youtube-transcript-api`, `av`, `soundcard`
- Documents & Data: `openpyxl`, `pdfplumber`, `PyPDF2`, `python-docx`, `python-pptx`, `babel`, `sgp4`, `tzfpy`, `py3langid`
- Remote & Security: `fastapi`, `uvicorn`, `cryptography`, `python-multipart`, `qrcode`, `mcp`, `websockets`
- Smart Home & Hardware: `tinytuya`, `paho-mqtt`, `psutil`, `send2trash`, `pynvml`, `wmi`, `pycaw`, `win10toast`
- Google OAuth: `google-api-python-client`, `google-auth-oauthlib`

Missing a pure-Python package? Use **GET `<lib>`** in Plugin Manager (fetches a
checksum-verified wheel from `pypi.org` into `user_libs/`).
