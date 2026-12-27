from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

SAMPLE_PROFILES = [
    {"name": "Amine", "age": 26, "city": "Algiers", "bio": "Coffee, football, and tech."},
    {"name": "Sara", "age": 24, "city": "Oran", "bio": "Reading, design, and travel."},
    {"name": "Yacine", "age": 28, "city": "Constantine", "bio": "Photography and hiking."},
    {"name": "Lina", "age": 25, "city": "Bejaia", "bio": "Music and sea walks."},
]


class RegisterScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        box = BoxLayout(orientation="vertical", padding=24, spacing=12)
        box.add_widget(Label(text="Dating App - Profile Setup", font_size="22sp", size_hint_y=None, height=48))
        self.name_input = TextInput(hint_text="Your name", multiline=False, size_hint_y=None, height=46)
        self.age_input = TextInput(hint_text="Age (18+)", input_filter="int", multiline=False, size_hint_y=None, height=46)
        self.city_input = TextInput(hint_text="City (e.g. Algiers)", multiline=False, size_hint_y=None, height=46)
        self.bio_input = TextInput(hint_text="Short bio", multiline=True, size_hint_y=None, height=90)
        self.err = Label(text="", color=(1, 0.4, 0.4, 1), size_hint_y=None, height=32)
        btn = Button(text="Start Exploring", size_hint_y=None, height=52, background_color=(0.88, 0.11, 0.28, 1))
        btn.bind(on_press=self.submit)
        for w in (self.name_input, self.age_input, self.city_input, self.bio_input, self.err, btn):
            box.add_widget(w)
        self.add_widget(box)

    def submit(self, _):
        name = self.name_input.text.strip()
        city = self.city_input.text.strip()
        age_txt = self.age_input.text.strip()
        age = int(age_txt) if age_txt.isdigit() else 0
        if not name or not city or age < 18:
            self.err.text = "Enter name, city, and age 18+."
            return
        self.err.text = ""
        app = App.get_running_app()
        app.user_profile = {"name": name, "age": age, "city": city, "bio": self.bio_input.text.strip()}
        self.manager.current = "discover"


class DiscoverScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.idx = 0
        box = BoxLayout(orientation="vertical", padding=24, spacing=14)
        self.header = Label(text="", font_size="18sp", size_hint_y=None, height=40)
        self.card = Label(text="", font_size="20sp", halign="center", valign="middle")
        self.card.bind(size=lambda inst, val: setattr(inst, "text_size", val))
        row = BoxLayout(spacing=12, size_hint_y=None, height=54)
        skip_btn = Button(text="Skip", background_color=(0.3, 0.35, 0.45, 1))
        like_btn = Button(text="Like", background_color=(0.88, 0.11, 0.28, 1))
        skip_btn.bind(on_press=lambda _: self.next_profile(False))
        like_btn.bind(on_press=lambda _: self.next_profile(True))
        row.add_widget(skip_btn)
        row.add_widget(like_btn)
        matches_btn = Button(text="View Matches", size_hint_y=None, height=48)
        matches_btn.bind(on_press=lambda _: setattr(self.manager, "current", "matches"))
        box.add_widget(self.header)
        box.add_widget(self.card)
        box.add_widget(row)
        box.add_widget(matches_btn)
        self.add_widget(box)

    def on_pre_enter(self):
        app = App.get_running_app()
        self.header.text = f"Hi {app.user_profile.get('name', '')} ({app.user_profile.get('city', '')})"
        self.show_current()

    def show_current(self):
        if self.idx >= len(SAMPLE_PROFILES):
            self.card.text = "No more profiles right now.\nTap View Matches below."
            return
        p = SAMPLE_PROFILES[self.idx]
        self.card.text = f"{p['name']}, {p['age']}\n{p['city']}\n\n{p['bio']}"

    def next_profile(self, liked):
        if self.idx < len(SAMPLE_PROFILES):
            if liked:
                App.get_running_app().matches.append(SAMPLE_PROFILES[self.idx])
            self.idx += 1
        self.show_current()


class MatchesScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation="vertical", padding=20, spacing=12)
        outer.add_widget(Label(text="Your Matches", font_size="22sp", size_hint_y=None, height=44))
        self.list_box = BoxLayout(orientation="vertical", spacing=8, size_hint_y=None)
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        scroll = ScrollView()
        scroll.add_widget(self.list_box)
        back_btn = Button(text="Back to Discover", size_hint_y=None, height=48)
        back_btn.bind(on_press=lambda _: setattr(self.manager, "current", "discover"))
        outer.add_widget(scroll)
        outer.add_widget(back_btn)
        self.add_widget(outer)

    def on_pre_enter(self):
        self.list_box.clear_widgets()
        matches = App.get_running_app().matches
        if not matches:
            self.list_box.add_widget(Label(text="No likes yet.", size_hint_y=None, height=40))
            return
        for m in matches:
            btn = Button(
                text=f"Chat with {m['name']} ({m['city']})",
                size_hint_y=None,
                height=50,
            )
            btn.bind(on_press=lambda _, partner=m: self.open_chat(partner))
            self.list_box.add_widget(btn)

    def open_chat(self, partner):
        chat_screen = self.manager.get_screen("chat")
        chat_screen.set_partner(partner)
        self.manager.current = "chat"


class ChatScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.partner = None
        box = BoxLayout(orientation="vertical", padding=18, spacing=10)
        self.title_lbl = Label(text="Chat", font_size="20sp", size_hint_y=None, height=40)
        self.log = Label(text="", halign="left", valign="top")
        self.log.bind(size=lambda inst, val: setattr(inst, "text_size", val))
        self.msg_input = TextInput(hint_text="Write a message...", multiline=False, size_hint_y=None, height=46)
        send_btn = Button(text="Send", size_hint_y=None, height=48, background_color=(0.88, 0.11, 0.28, 1))
        send_btn.bind(on_press=self.send_msg)
        back_btn = Button(text="Back to Matches", size_hint_y=None, height=46)
        back_btn.bind(on_press=lambda _: setattr(self.manager, "current", "matches"))
        for w in (self.title_lbl, self.log, self.msg_input, send_btn, back_btn):
            box.add_widget(w)
        self.add_widget(box)

    def set_partner(self, partner):
        self.partner = partner
        self.title_lbl.text = f"Chat with {partner['name']}"
        history = App.get_running_app().chats.setdefault(partner["name"], [])
        self.log.text = "\n".join(history) if history else "Say hi!"

    def send_msg(self, _):
        txt = self.msg_input.text.strip()
        if not txt or not self.partner:
            return
        history = App.get_running_app().chats.setdefault(self.partner["name"], [])
        history.append(f"You: {txt}")
        self.msg_input.text = ""
        self.log.text = "\n".join(history)


class DatingApp(App):
    def build(self):
        self.user_profile = {}
        self.matches = []
        self.chats = {}
        sm = ScreenManager()
        sm.add_widget(RegisterScreen(name="register"))
        sm.add_widget(DiscoverScreen(name="discover"))
        sm.add_widget(MatchesScreen(name="matches"))
        sm.add_widget(ChatScreen(name="chat"))
        return sm


if __name__ == "__main__":
    DatingApp().run()
