from kivy.app import App
from kivy.uix.button import Button

class MyApp(App):

  def build(self):
    btn = Button(
        text="Start",
        size_hint=(0.5, 0.2),
        pos_hint={"center_x": 0.5, "center_y": 0.5},
    )
    btn.bind(on_press=self.change_text)
    return btn

  def change_text(self, instance):
    instance.text = "OK!"

if __name__ == "__main__":
  MyApp().run()
