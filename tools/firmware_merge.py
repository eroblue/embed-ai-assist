"""STM32F103ZET6 Boot + APP1 image merger. No arguments opens the GUI."""
import argparse
import os
from pathlib import Path
import struct
import sys
import tempfile

FLASH = 0x08000000
BOOT_SIZE = 16 * 1024
APP_SIZE = 230 * 1024


def read_image(path, name, base, capacity):
    size = path.stat().st_size
    if not 8 < size <= capacity:
        raise ValueError(f"{name}: expected 9..{capacity} bytes, found {size}")
    data = path.read_bytes()
    stack, reset = struct.unpack_from("<II", data)
    if not (0x20000000 < stack <= 0x20010000 and stack % 8 == 0):
        raise ValueError(f"{name}: invalid initial stack pointer 0x{stack:08X}")
    if not (reset & 1 and base + 8 <= (reset & ~1) < base + len(data)):
        raise ValueError(f"{name}: reset vector 0x{reset:08X} outside image at 0x{base:08X}")
    return data


def merge(boot, app, output):
    boot, app, output = (Path(p).resolve() for p in (boot, app, output))
    if output in (boot, app) or (output.exists() and any(output.samefile(p) for p in (boot, app))):
        raise ValueError("Output must differ from input files")
    first = read_image(boot, "Boot", FLASH, BOOT_SIZE)
    second = read_image(app, "APP1", FLASH + BOOT_SIZE, APP_SIZE)
    image = first.ljust(BOOT_SIZE, b"\xff") + second
    with tempfile.NamedTemporaryFile(dir=output.parent, delete=False) as temp:
        name = temp.name
    try:
        Path(name).write_bytes(image)
        os.replace(name, output)
    finally:
        Path(name).unlink(missing_ok=True)
    return len(image)


def gui():
    from PyQt6.QtWidgets import (QApplication, QDialog, QFileDialog, QFormLayout,
                                 QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton)
    app = QApplication(sys.argv)
    window = QDialog()
    window.setWindowTitle("STM32F103ZET6 固件合并")
    form = QFormLayout(window)
    fields = []
    def browse(field, save):
        dialog = QFileDialog.getSaveFileName if save else QFileDialog.getOpenFileName
        path, _ = dialog(window, "选择 BIN 文件", field.text(), "Binary (*.bin)")
        if path:
            field.setText(path)
    for label, save in [("Boot 文件", False), ("APP1 文件", False), ("输出文件", True)]:
        field = QLineEdit()
        field.setPlaceholderText("merge.bin" if save else "*.bin")
        button = QPushButton("浏览…")
        button.clicked.connect(lambda _, f=field, s=save: browse(f, s))
        row = QHBoxLayout()
        row.addWidget(field)
        row.addWidget(button)
        form.addRow(label, row)
        fields.append(field)
    form.addRow(QLabel("Boot   0x08000000 · 16 KiB     |     APP1   0x08004000 · 230 KiB"))
    def submit():
        paths = [field.text().strip() for field in fields]
        if not all(paths):
            QMessageBox.warning(window, "缺少路径", "请选择两个输入文件和输出路径。")
            return
        if Path(paths[2]).is_file() and QMessageBox.question(window, "覆盖文件", "覆盖现有输出文件？") != QMessageBox.StandardButton.Yes:
            return
        try:
            size = merge(*paths)
        except (OSError, ValueError) as exc:
            QMessageBox.warning(window, "合并失败", str(exc))
            return
        QMessageBox.information(window, "合并完成", f"{paths[2]}\n{size} 字节，烧录基址 0x08000000")
    button = QPushButton("生成合并固件")
    button.clicked.connect(submit)
    form.addRow(button)
    window.resize(540, 200)
    window.show()
    return app.exec()


if __name__ == "__main__":
    if len(sys.argv) == 1:
        sys.exit(gui())
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("boot", "app", "out"):
        parser.add_argument("--" + key, required=True, type=Path)
    args = parser.parse_args()
    try:
        size = merge(args.boot, args.app, args.out)
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{args.out}: {size} bytes @ 0x{FLASH:08X}")
