import random

from kivy.app import App
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.utils import get_color_from_hex

PHRASES = [
    'Р-р-р! Я большой фиолетовый Барни!',
    'Я люблю тебя, ты любишь меня!',
    'Поехали кататься на радуге!',
    'Хи-хи! Ты щекочешь мне пузико!',
    'Ти-ше... Барни медитирует. Оммм.',
]

COLORS = [
    '#7B2D8E', '#2E86C1', '#27AE60', '#E67E22',
    '#8E44AD', '#16A085', '#D35400', '#2C3E50',
]


class BarneyApp(App):
    def build(self):
        Window.clearcolor = get_color_from_hex('#7B2D8E')
        root = BoxLayout(orientation='vertical',
                         padding=30, spacing=30)
        self.greeting = Label(
            text='Привет! Я Барни\n(пока маленький)',
            font_size='30sp',
            halign='center',
            color=(1, 1, 1, 1))
        root.add_widget(self.greeting)
        tap = Button(
            text='Постучи по животу!',
            font_size='24sp',
            background_normal='',
            background_color=get_color_from_hex('#F1C40F'),
            color=(0, 0, 0, 1),
            size_hint=(1, 0.4))
        tap.bind(on_press=self.on_tap)
        root.add_widget(tap)
        return root

    def on_tap(self, instance):
        self.greeting.text = random.choice(PHRASES)
        Window.clearcolor = get_color_from_hex(random.choice(COLORS))


if __name__ == '__main__':
    BarneyApp().run()
      kivy.appkivy.uix.boxlayoutkivy.core.windowkivy.utilskivy.uix.buttonself.greetingkivy.uix.labelself.greeting.textWindow.clearcolor
