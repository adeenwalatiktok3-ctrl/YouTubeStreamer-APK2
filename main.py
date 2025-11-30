"""
YouTube Live Streamer - Android APK Version
Professional Mobile App for Live Streaming
"""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.uix.image import Image
from kivy.garden.matplotlib.backend_kivyagg import FigureCanvasKivyAgg

import threading
import subprocess
import time
from pathlib import Path
import os
import sys

# Mobile window size
Window.size = (540, 960)

class YouTubeLiveStreamerAPK(App):
    """Professional YouTube Live Streamer for Mobile"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = "📱 YouTube Live Streamer"
        self.is_streaming = False
        self.selected_video = None
        self.ffmpeg_process = None
        self.start_time = None
        self.ffmpeg_ready = False
    
    def build(self):
        """Build the main UI"""
        
        # Main container
        main = BoxLayout(orientation='vertical', padding=12, spacing=8)
        main.canvas.before.clear()
        
        # ===== HEADER =====
        header = BoxLayout(size_hint_y=0.08, spacing=5)
        header.add_widget(Label(
            text='🎬 YOUTUBE LIVE',
            size_hint_x=0.7,
            font_size='18sp',
            bold=True,
            color=(0, 1, 0, 1)
        ))
        self.status_label = Label(
            text='● OFFLINE',
            size_hint_x=0.3,
            font_size='14sp',
            bold=True,
            color=(1, 0, 0, 1)
        )
        header.add_widget(self.status_label)
        main.add_widget(header)
        
        # ===== DIVIDER =====
        divider = Label(size_hint_y=0.01)
        main.add_widget(divider)
        
        # ===== SCROLLABLE CONTENT =====
        scroll = ScrollView(size_hint_y=0.85)
        content = BoxLayout(orientation='vertical', spacing=8, size_hint_y=None)
        content.bind(minimum_height=content.setter('height'))
        
        # === VIDEO SELECTION ===
        video_label = Label(
            text='📹 VIDEO FILE',
            size_hint_y=None,
            height=30,
            font_size='12sp',
            bold=True,
            color=(0, 0.8, 1, 1)
        )
        content.add_widget(video_label)
        
        video_box = BoxLayout(size_hint_y=None, height=50, spacing=5)
        self.video_display = Label(
            text='No video selected',
            size_hint_x=0.7,
            font_size='11sp',
            color=(0.5, 0.5, 0.5, 1)
        )
        video_box.add_widget(self.video_display)
        
        browse_btn = Button(
            text='📂 BROWSE',
            size_hint_x=0.3,
            font_size='11sp',
            background_color=(0.2, 0.6, 1, 1)
        )
        browse_btn.bind(on_press=self.browse_video)
        video_box.add_widget(browse_btn)
        content.add_widget(video_box)
        
        # === STREAM TITLE ===
        title_label = Label(
            text='📺 STREAM TITLE',
            size_hint_y=None,
            height=30,
            font_size='12sp',
            bold=True,
            color=(0, 0.8, 1, 1)
        )
        content.add_widget(title_label)
        
        self.title_input = TextInput(
            text='24/7 Live Stream',
            multiline=False,
            font_size='12sp',
            size_hint_y=None,
            height=45
        )
        content.add_widget(self.title_input)
        
        # === YOUTUBE STREAM KEY ===
        key_label = Label(
            text='🔑 YOUTUBE STREAM KEY',
            size_hint_y=None,
            height=30,
            font_size='12sp',
            bold=True,
            color=(0, 0.8, 1, 1)
        )
        content.add_widget(key_label)
        
        self.key_input = TextInput(
            text='',
            multiline=False,
            password=True,
            font_size='12sp',
            size_hint_y=None,
            height=45
        )
        content.add_widget(self.key_input)
        
        # === BITRATE ===
        bitrate_label = Label(
            text='⚡ VIDEO BITRATE (kbps)',
            size_hint_y=None,
            height=25,
            font_size='11sp',
            bold=True,
            color=(0, 0.8, 1, 1)
        )
        content.add_widget(bitrate_label)
        
        self.bitrate_spinner = Spinner(
            text='4000',
            values=('2000', '3000', '4000', '5000', '6000'),
            size_hint_y=None,
            height=40,
            font_size='11sp'
        )
        content.add_widget(self.bitrate_spinner)
        
        # === FPS ===
        fps_label = Label(
            text='📹 FRAME RATE (FPS)',
            size_hint_y=None,
            height=25,
            font_size='11sp',
            bold=True,
            color=(0, 0.8, 1, 1)
        )
        content.add_widget(fps_label)
        
        self.fps_spinner = Spinner(
            text='30',
            values=('24', '30', '60'),
            size_hint_y=None,
            height=40,
            font_size='11sp'
        )
        content.add_widget(self.fps_spinner)
        
        # === UPTIME ===
        uptime_box = BoxLayout(size_hint_y=None, height=40, spacing=10)
        uptime_box.add_widget(Label(
            text='⏱️ UPTIME',
            size_hint_x=0.4,
            font_size='11sp',
            bold=True
        ))
        self.uptime_display = Label(
            text='00:00:00',
            size_hint_x=0.6,
            font_size='14sp',
            bold=True,
            color=(0, 1, 0, 1)
        )
        uptime_box.add_widget(self.uptime_display)
        content.add_widget(uptime_box)
        
        # === INFO ===
        info_label = Label(
            text='📋 INFO',
            size_hint_y=None,
            height=25,
            font_size='11sp',
            bold=True,
            color=(0, 0.8, 1, 1)
        )
        content.add_widget(info_label)
        
        self.info_display = Label(
            text='Ready to stream...',
            size_hint_y=None,
            height=40,
            font_size='10sp',
            color=(0, 1, 0, 1)
        )
        content.add_widget(self.info_display)
        
        scroll.add_widget(content)
        main.add_widget(scroll)
        
        # ===== BUTTONS =====
        btn_box = BoxLayout(size_hint_y=0.12, spacing=5, padding=5)
        
        self.start_btn = Button(
            text='▶ START STREAM',
            background_color=(0, 0.8, 0, 1),
            font_size='13sp',
            bold=True
        )
        self.start_btn.bind(on_press=self.start_stream)
        btn_box.add_widget(self.start_btn)
        
        self.stop_btn = Button(
            text='⏹ STOP',
            background_color=(0.8, 0, 0, 1),
            font_size='13sp',
            bold=True,
            disabled=True
        )
        self.stop_btn.bind(on_press=self.stop_stream)
        btn_box.add_widget(self.stop_btn)
        
        main.add_widget(btn_box)
        
        # Start updates
        Clock.schedule_interval(self.update_ui, 1)
        
        return main
    
    def browse_video(self, instance):
        """Open file browser"""
        content = BoxLayout(orientation='vertical', spacing=5, padding=5)
        
        file_chooser = FileChooserListView(
            filters=['*.mp4', '*.mkv', '*.avi', '*.mov', '*.flv']
        )
        content.add_widget(file_chooser)
        
        btn_box = BoxLayout(size_hint_y=0.15, spacing=10)
        
        select_btn = Button(
            text='SELECT',
            background_color=(0, 0.8, 0, 1),
            font_size='12sp'
        )
        
        def select_file(btn):
            if file_chooser.selection:
                self.selected_video = file_chooser.selection[0]
                filename = Path(self.selected_video).name
                self.video_display.text = f"✓ {filename}"
                self.video_display.color = (0, 1, 0, 1)
                self.info_display.text = f"✅ Video: {filename}"
                popup.dismiss()
        
        select_btn.bind(on_press=select_file)
        btn_box.add_widget(select_btn)
        
        cancel_btn = Button(
            text='CANCEL',
            background_color=(0.8, 0, 0, 1),
            font_size='12sp'
        )
        cancel_btn.bind(on_press=lambda x: popup.dismiss())
        btn_box.add_widget(cancel_btn)
        
        content.add_widget(btn_box)
        
        popup = Popup(
            title='Select Video File',
            content=content,
            size_hint=(0.95, 0.95)
        )
        popup.open()
    
    def start_stream(self, instance):
        """Start streaming"""
        if not self.selected_video:
            self.info_display.text = "❌ Select a video file first!"
            return
        
        stream_key = self.key_input.text.strip()
        if not stream_key or len(stream_key) < 20:
            self.info_display.text = "❌ Enter valid YouTube stream key!"
            return
        
        self.info_display.text = "🚀 Starting stream..."
        thread = threading.Thread(
            target=self._stream_worker,
            args=(self.selected_video, stream_key),
            daemon=True
        )
        thread.start()
    
    def _stream_worker(self, video_path, stream_key):
        """Background streaming worker"""
        try:
            self.info_display.text = "🔄 Connecting to YouTube RTMP..."
            
            youtube_rtmp = f"rtmp://a.rtmp.youtube.com/live2/{stream_key}"
            
            fps = int(self.fps_spinner.text)
            keyframe_interval = fps * 2
            bitrate = self.bitrate_spinner.text
            
            # FFmpeg command (YouTube optimized)
            ffmpeg_cmd = [
                'ffmpeg',
                '-re',
                '-i', video_path,
                '-c:v', 'libx264',
                '-preset', 'superfast',
                '-b:v', f'{bitrate}k',
                '-maxrate', f'{int(bitrate) * 1.5}k',
                '-bufsize', f'{int(bitrate) * 3}k',
                '-g', str(keyframe_interval),
                '-s', '1280x720',
                '-r', str(fps),
                '-c:a', 'aac',
                '-b:a', '192k',
                '-ar', '44100',
                '-f', 'flv',
                youtube_rtmp
            ]
            
            self.ffmpeg_process = subprocess.Popen(
                ffmpeg_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            self.is_streaming = True
            self.start_time = time.time()
            
            self.info_display.text = f"✅ STREAMING! | {bitrate}kbps | {fps}fps"
            self.status_label.text = "● LIVE"
            self.status_label.color = (0, 1, 0, 1)
            self.start_btn.disabled = True
            self.stop_btn.disabled = False
            
            # Monitor stream
            while self.is_streaming and self.ffmpeg_process:
                try:
                    line = self.ffmpeg_process.stderr.readline()
                    if not line:
                        break
                except:
                    pass
            
        except Exception as e:
            self.info_display.text = f"❌ Error: {str(e)}"
    
    def stop_stream(self, instance):
        """Stop streaming"""
        if self.ffmpeg_process:
            self.ffmpeg_process.terminate()
            try:
                self.ffmpeg_process.wait(timeout=3)
            except:
                self.ffmpeg_process.kill()
            
            self.is_streaming = False
            self.ffmpeg_process = None
            self.info_display.text = "⏹️ Stream stopped"
            self.status_label.text = "● OFFLINE"
            self.status_label.color = (1, 0, 0, 1)
            self.start_btn.disabled = False
            self.stop_btn.disabled = True
    
    def update_ui(self, dt):
        """Update UI every second"""
        if self.is_streaming and self.start_time:
            elapsed = int(time.time() - self.start_time)
            h = elapsed // 3600
            m = (elapsed % 3600) // 60
            s = elapsed % 60
            self.uptime_display.text = f"{h:02d}:{m:02d}:{s:02d}"
        else:
            self.uptime_display.text = "00:00:00"


if __name__ == '__main__':
    YouTubeLiveStreamerAPK().run()
