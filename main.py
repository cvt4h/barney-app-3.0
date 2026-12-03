# -*- coding: utf-8 -*-
# ============================================================
#   БАРНИ ПИКСЕЛЬНЫЙ — ОБЁРТКА ДЛЯ ANDROID (Kivy)
#   main.py — это "оболочка": она рисует чат-интерфейс,
#   а рядом лежит pixel_8_14.py (мозг Барни) — обёртка его запускает.
#   Для сборки APK: buildozer android debug  (см. README_RUSTORE.md)
# ============================================================
import os
import sys
import io
import queue
import threading

BARNEY_FILE = "pixel_8_14.py"   # мозг Барни — рядом с main.py

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

# ------------------------------------------------------------
#  МОСТЫ ВВОДА-ВЫВОДА (поток-осведомлённые):
#  только поток Барни пишет в чат и читает реплики оттуда,
#  остальные потоки (интерфейс) работают со своими потоками.
# ------------------------------------------------------------
class ThreadProxyStdout:
    def __init__(self, real, bridge, barney_thread):
        self.real, self.bridge, self.barney_thread = real, bridge, barney_thread
    def write(self, s):
        if threading.current_thread() is self.barney_thread:
            return self.bridge.write(s)
        return self.real.write(s)
    def flush(self):
        pass
    def isatty(self):
        return False

class ThreadProxyStdin:
    def __init__(self, real, bridge, barney_thread):
        self.real, self.bridge, self.barney_thread = real, bridge, barney_thread
    def readline(self, *a):
        if threading.current_thread() is self.barney_thread:
            return self.bridge.readline()
        return self.real.readline(*a)
    def read(self, *a):
        if threading.current_thread() is self.barney_thread:
            return self.bridge.read(*a)
        return self.real.read(*a)
    def isatty(self):
        return False
    def fileno(self):
        if threading.current_thread() is self.barney_thread:
            raise OSError("нет терминала — это интерфейс приложения")
        return self.real.fileno()

class StdoutBridge:
    """Всё, что Барни напечатает, попадает в очередь для экрана."""
    def __init__(self, out_q):
        self.out_q = out_q
        self.buf = ""
    def write(self, s):
        if not isinstance(s, str):
            s = str(s)
        self.buf += s
        while "\n" in self.buf:
            line, self.buf = self.buf.split("\n", 1)
            if line.strip():
                self.out_q.put(("barney", line))
        return len(s)
    def flush(self):
        pass
    def isatty(self):
        return False

class StdinBridge:
    """input() Барни ждёт реплику из чата. fileno() ломает termios —
    masked_input сам перейдёт в безопасный fallback (он это умеет)."""
    def __init__(self, in_q):
        self.in_q = in_q
    def readline(self, *a):
        return self.in_q.get() + "\n"
    def read(self, *a):
        return self.in_q.get()
    def isatty(self):
        return False
    def fileno(self):
        raise OSError("нет терминала — это интерфейс приложения")

def run_barney(out_q, in_q):
    """Запускаем мозг Барни в потоке. sys.stdout/sys.stdin заменяются
    ПРОКСИ: поток Барни идёт в чат, остальные потоки — как раньше."""
    old_out, old_in = sys.stdout, sys.stdin
    me = threading.current_thread()
    try:
        sys.stdout = ThreadProxyStdout(old_out, StdoutBridge(out_q), me)
        sys.stdin = ThreadProxyStdin(old_in, StdinBridge(in_q), me)
    except Exception:
        pass
    try:
        with open(BARNEY_FILE, encoding="utf-8") as f:
            src = f.read()
        g = {"__name__": "__main__", "__file__": os.path.abspath(BARNEY_FILE)}
        exec(compile(src, BARNEY_FILE, "exec"), g)
    except SystemExit:
        pass
    except BaseException as e:
        try:
            out_q.put(("barney", "(Барни сбился с ритма: {})".format(repr(e)[:120])))
        except Exception:
            pass
    finally:
        sys.stdout, sys.stdin = old_out, old_in
        try:
            out_q.put(("barney", "(сессия завершена — закрой приложение или запусти заново)"))
        except Exception:
            pass

# ------------------------------------------------------------
#  ИНТЕРФЕЙС: пузырьки чата, поле ввода, кнопка отправки
# ------------------------------------------------------------
class BarneyApp(App):
    title = "Барни Пиксельный"

    def build(self):
        Window.softinput_mode = "below_target"
        self.out_q = queue.Queue()
        self.in_q = queue.Queue()

        root = BoxLayout(orientation="vertical", padding=8, spacing=8)

        self.scroll = ScrollView(bar_width=4, do_x=False)
        self.log = Label(markup=True, halign="left", valign="top",
                         size_hint_y=None, text_size=(Window.width - 24, None),
                         text="[b]БАРНИ ПИКСЕЛЬНЫЙ[/b] [i]загружается...[/i]")
        self.log.bind(texture_size=self._fit_height)
        self.scroll.add_widget(self.log)
        root.add_widget(self.scroll)

        row = BoxLayout(size_hint_y=None, height=46, spacing=6)
        self.inp = TextInput(multiline=False, hint_text="напиши Барни...",
                             font_size=18, size_hint_x=1)
        self.inp.bind(on_text_validate=self.send)
        btn = Button(text="▸", font_size=24, size_hint_x=None, width=60)
        btn.bind(on_press=self.send)
        row.add_widget(self.inp)
        row.add_widget(btn)
        root.add_widget(row)

        Clock.schedule_interval(self.pump, 0.12)
        threading.Thread(target=run_barney,
                         args=(self.out_q, self.in_q), daemon=True).start()
        return root

    def _fit_height(self, inst, size):
        inst.height = size[1]
        self.scroll.scroll_y = 0

    def send(self, *a):
        text = self.inp.text.strip()
        if not text:
            return
        self.out_q.put(("me", text))
        self.in_q.put(text)
        self.inp.text = ""

    def pump(self, dt):
        changed = False
        while not self.out_q.empty():
            try:
                kind, text = self.out_q.get_nowait()
            except queue.Empty:
                break
            if kind == "me":
                body = "[color=#1a7a4a][b]ты ▸[/b][/color] {}".format(text)
            else:
                body = "[color=#7a4a1a]{}[/color]".format(text)
            self.log.text += "\n" + body
            changed = True
        if changed:
            self.log.text_size = (Window.width - 24, None)
            self.scroll.scroll_y = 0

if __name__ == "__main__":
    BarneyApp().run()
