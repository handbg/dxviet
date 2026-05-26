# YTB Auto Documentary Studio PRO

AI-assisted cinematic documentary desktop production studio (PySide6 + SQLite + FFmpeg-ready).

## Hệ điều hành hỗ trợ
- ✅ Windows 10/11 (x64)
- ✅ macOS 13+ (Intel + Apple Silicon)

## Chạy ứng dụng (dev)
```bash
pip install -r requirements.txt
python app.py
```

## Smoke test
```bash
python app.py --headless-smoke
```

## Build Windows (.exe)
### Cách nhanh
```bat
build_win.bat
```

### Cách thủ công
```bat
pip install -r requirements.txt pyinstaller
pyinstaller --clean YTB_Auto_Documentary_Studio.spec
```

Output: `dist/YTB_Auto_Documentary_Studio/`

## Build macOS (.app)
### Cách nhanh
```bash
chmod +x build_mac.sh
./build_mac.sh
```

### Cách thủ công
```bash
pip install -r requirements.txt pyinstaller
pyinstaller --clean YTB_Auto_Documentary_Studio.spec
```

Output: `dist/YTB_Auto_Documentary_Studio.app`

## Ghi chú đóng gói cross-platform
- File `.spec` đã cấu hình đóng gói tài nguyên `config/`, `presets/`, `templates/` cho cả 2 OS.
- Trên macOS, spec tạo `.app bundle` tự động.
- Trên Windows, spec tạo thư mục executable portable trong `dist/`.
- Nếu Gatekeeper chặn app trên macOS, ký code/notarize trước khi phân phối rộng.
