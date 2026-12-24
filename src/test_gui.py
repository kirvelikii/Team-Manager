"""Автопроверка форм на изолированной временной базе."""
import tkinter as tk
from tkinter import ttk
from pathlib import Path
from unittest.mock import patch
from tempfile import TemporaryDirectory
import app
from gui import Desktop


def widgets(parent, kind):
    result = []
    for child in parent.winfo_children():
        if isinstance(child, kind):
            result.append(child)
        result += widgets(child, kind)
    return result


def click_save():
    root.update()
    w = widgets(root, tk.Toplevel)[0]
    assert w.winfo_height() < 630, w.winfo_height()
    widgets(w, tk.Button)[-1].invoke()
    root.update()


with TemporaryDirectory() as temp:
    path = Path(temp) / "test.sqlite3"
    root = tk.Tk()
    ui = Desktop(root, path)
    root.geometry("910x630")
    root.update()
    assert ui.buttons[-1].winfo_width() >= ui.buttons[-1].winfo_reqwidth()
    ui.toggle()
    root.update()
    assert len(ui.active) == 6
    ui.toggle()
    assert len(ui.active) == 0
    for name in "ABCDEF":
        ui.add_player()
        widgets(root, tk.Entry)[0].insert(0, name)
        click_save()
    ui.new_match()
    widgets(root, tk.Entry)[0].insert(0, "Орбита")
    click_save()
    assert ui.sid == 1
    ui.new_game()
    fields = widgets(root, ttk.Combobox)
    fields[-1].current(1)
    fields[3].current(0)
    click_save()
    assert not ui.counts and widgets(root, tk.Toplevel)
    fields[3].current(3)
    click_save()
    ui.new_game()
    fields = widgets(root, ttk.Combobox)
    fields[3].current(5)
    fields[-1].current(0)
    click_save()
    assert ui.counts["4"] == (1,1) and ui.counts["6"] == (1,0)
    ui.show(1)
    ui.grid.selection_set("4")
    with patch("gui.messagebox.askyesno", return_value=True):
        ui.change()
    assert "4" not in ui.active and "4" in ui.names
    ui.close()
    root = tk.Tk()
    ui = Desktop(root, path)
    assert "4" not in ui.active
    assert ui.counts["4"] == (1,1) and ui.events[0][3:] == (2,1)
    ui.show(1)
    ui.grid.selection_set("4")
    ui.change()
    assert len(ui.active) == 6
    for b in ui.buttons:
        b.invoke()
        root.update()
    ui.close()
    print("GUI OK")
