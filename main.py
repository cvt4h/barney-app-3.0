# -*- coding: utf-8 -*-
"""
Барни — ИИ-кот в терминале и теперь на Android!
Автор — сам создатель Барни. Мяу.
"""
import json
import os
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.core.window import Window

CONFIG = "owner.json"
Window.clearcolor = (0.07, 0.09, 0.15, 1)


def load_owner():
    if os.path.exists(CONFIG):
        try:
            with open(CONFIG, "r", encoding="utf-8") as f:
                return json.load(f).get("owner")
        except Exception:
            return None
    return None


def set_owner(name):
    with open(CONFIG, "w", encoding="utf-8") as f:
        json.dump({"owner": name}, f, ensure_ascii=False)


def clear_owner():
    if os.path.exists(CONFIG):
        os.remove(CONFIG)


class BarneyApp(App):
    def build(self):
        self.owner = load_owner()
        self.title = "Барни"

        self.layout = BoxLayout(orientation="vertical", padding=15, spacing=10)

        self.chat = Label(
            text=self.greeting_text(),
            markup=True,
            halign="left",
            valign="top",
            size_hint=(1, 1),
        )
        self.chat.bind(size=lambda *_: setattr(self.chat, "text_size", (self.chat.width, self.chat.height)))
        self.layout.add_widget(self.chat)

        self.input = TextInput(hint_text="Скажи что-нибудь Барни...", multiline=False, size_hint=(1, None), height=45)
        self.input.bind(on_text_validate=self.on_send)
        self.layout.add_widget(self.input)

        row = BoxLayout(size_hint=(1, None), height=45, spacing=10)
        send_btn = Button(text="Сказать")
        send_btn.bind(on_press=self.on_send)
        new_owner_btn = Button(text="Новый владелец")
        new_owner_btn.bind(on_press=self.on_new_owner)
        row.add_widget(send_btn)
        row.add_widget(new_owner_btn)
        self.layout.add_widget(row)

        return self.layout

    def greeting_text(self):
        if self.owner:
            return f"[color=#7ee787]Барни:[/color] Мяу, {self.owner}! Я снова твой кот-помощник.\nСкажи мне что-нибудь!"
        return "[color=#7ee787]Барни:[/color] Мяу! Я Барни. Как зовут моего нового владельца?\n(впиши имя ниже и нажми «Сказать»)"

    def on_send(self, *args):
        text = self.input.text.strip()
        self.input.text = ""
        if not text:
            return
        if text.lower() in ("новый владелец", "новый хозяин"):
            self.on_new_owner()
            return
        if self.owner is None:
            self.owner = text
            set_owner(self.owner)
            self.chat.text = f"[color=#7ee787]Барни:[/color] Запомнил, {self.owner}! Теперь я твой кот. Мяу!"
        else:
            self.chat.text = f"[color=#58a6ff]{self.owner}:[/color] {text}\n\n[color=#7ee787]Барни:[/color] Мяу! Я пока маленький кот, но обязательно это запомню, {self.owner}!"

    def on_new_owner(self, *args):
        clear_owner()
        self.owner = None
        self.chat.text = self.greeting_text()


if __name__ == "__main__":
    BarneyApp().run()
