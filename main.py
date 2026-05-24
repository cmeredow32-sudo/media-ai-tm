import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.recycleview import RecycleView
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.videoplayer import VideoPlayer
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.clock import Clock
import urllib.request
import threading

kivy.require('2.0.0')

class IPTVApp(App):
    def build(self):
        self.sm = ScreenManager()
        
        # Main Screen (Channel List)
        self.main_screen = Screen(name='main')
        self.layout = BoxLayout(orientation='vertical')
        
        self.search_input = TextInput(
            size_hint_y=None, height=100, font_size=40,
            hint_text='Search channels...'
        )
        self.search_input.bind(text=self.filter_channels)
        self.layout.add_widget(self.search_input)
        
        self.status_label = Label(text='Loading channels...', size_hint_y=None, height=100)
        self.layout.add_widget(self.status_label)
        
        self.rv = RecycleView()
        self.rv.viewclass = Button
        self.rv.data = []
        
        self.layout.add_widget(self.rv)
        self.main_screen.add_widget(self.layout)
        self.sm.add_widget(self.main_screen)
        
        # Player Screen
        self.player_screen = Screen(name='player')
        self.player_layout = BoxLayout(orientation='vertical')
        
        self.back_btn = Button(text='< Back', size_hint_y=None, height=100)
        self.back_btn.bind(on_press=self.go_back)
        self.player_layout.add_widget(self.back_btn)
        
        self.video_player = VideoPlayer(state='stop', options={'allow_stretch': True})
        self.player_layout.add_widget(self.video_player)
        
        self.player_screen.add_widget(self.player_layout)
        self.sm.add_widget(self.player_screen)
        
        # Load data in background
        self.channels = []
        threading.Thread(target=self.load_playlist, daemon=True).start()
        
        return self.sm

    def load_playlist(self):
        url = "https://iptv-org.github.io/iptv/index.country.m3u"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            self.channels = []
            
            with urllib.request.urlopen(req, timeout=15) as response:
                name = ""
                for line_bytes in response:
                    line = line_bytes.decode('utf-8', errors='ignore').strip()
                    if line.startswith("#EXTINF:"):
                        name = line.split(',')[-1].strip()
                    elif line and not line.startswith("#"):
                        stream_url = line
                        if name and stream_url:
                            self.channels.append({'name': name, 'url': stream_url})
                            name = ""
                            
            Clock.schedule_once(lambda dt: self.update_list(self.channels))
        except Exception as e:
            Clock.schedule_once(lambda dt: self.show_error(str(e)))

    def update_list(self, items):
        self.status_label.text = f'Loaded {len(items)} channels'
        def play_channel(btn):
            self.play_url(btn.url)

        ui_data = []
        for ch in items:
            ui_data.append({
                'text': ch['name'],
                'url': ch['url'],
                'on_release': lambda url=ch['url']: self.play_url(url)
            })
        self.rv.data = ui_data

    def show_error(self, message):
        self.status_label.text = f"Error: {message}"

    def filter_channels(self, instance, value):
        if not value:
            self.update_list(self.channels)
        else:
            filtered = [ch for ch in self.channels if value.lower() in ch['name'].lower()]
            self.update_list(filtered)

    def play_url(self, url):
        self.video_player.source = url
        self.video_player.state = 'play'
        self.sm.current = 'player'

    def go_back(self, instance):
        self.video_player.state = 'stop'
        self.sm.current = 'main'

if __name__ == '__main__':
    IPTVApp().run()
