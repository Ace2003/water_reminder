import tkinter as tk
from tkinter import ttk
import threading
import time
from datetime import datetime, timedelta

REMINDER_INTERVAL_MINUTES = 30

class WaterReminderApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("喝水提醒")
        
        self.is_reminder_active = False
        self.reminder_window = None
        self.menu_window = None
        self.success_window = None
        self.reminder_timer = None
        self.countdown_timer = None
        self.last_drink_time = None
        self.drink_count = 0
        self.remaining_seconds = REMINDER_INTERVAL_MINUTES * 60
        
        self.setup_ball_window()
        self.start_reminder_timer()
        self.start_countdown()
        
    def setup_ball_window(self):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        window_size = 120
        x = screen_width - window_size - 30
        y = screen_height - window_size - 80
        
        self.root.geometry(f"{window_size}x{window_size}+{x}+{y}")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-transparentcolor", "white")
        self.root.configure(bg="white")
        
        self.canvas = tk.Canvas(
            self.root, 
            width=window_size, 
            height=window_size, 
            bg="white", 
            highlightthickness=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        self.draw_ball()
        
        self.canvas.bind("<Button-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)
        self.canvas.bind("<Button-3>", self.show_menu)
        
        self.offset_x = 0
        self.offset_y = 0
        self.is_dragging = False
        self.click_start_time = None
        
    def format_countdown(self, seconds):
        if seconds <= 0:
            return "00:00"
        minutes = seconds // 60
        secs = seconds % 60
        return f"{minutes:02d}:{secs:02d}"
        
    def draw_ball(self, reminding=False):
        self.canvas.delete("all")
        
        size = 110
        x1, y1 = 5, 5
        x2, y2 = x1 + size, y1 + size
        
        if reminding:
            color1 = "#FF9800"
            color2 = "#E65100"
            text_color = "white"
        else:
            color1 = "#64B5F6"
            color2 = "#1976D2"
            text_color = "white"
        
        self.canvas.create_oval(
            x1, y1, x2, y2,
            fill=color2,
            outline="",
            tags="ball"
        )
        
        self.canvas.create_oval(
            x1 + 2, y1 + 2, x2 - 2, y2 - 2,
            fill=color1,
            outline="",
            tags="ball"
        )
        
        shine_x = x1 + 30
        shine_y = y1 + 25
        self.canvas.create_oval(
            shine_x, shine_y, 
            shine_x + 30, shine_y + 22,
            fill="white",
            outline="",
            stipple="gray75"
        )
        
        center_x = (x1 + x2) / 2
        center_y = (y1 + y2) / 2
        
        self.canvas.create_text(
            center_x, center_y - 20,
            text="💧",
            font=("Segoe UI Emoji", 26),
            fill=text_color,
            tags="text"
        )
        
        if reminding:
            status_text = "该喝水了！"
            self.canvas.create_text(
                center_x, center_y + 5,
                text=status_text,
                font=("Microsoft YaHei", 11, "bold"),
                fill=text_color,
                tags="text"
            )
        else:
            countdown_text = self.format_countdown(self.remaining_seconds)
            self.canvas.create_text(
                center_x, center_y + 5,
                text=countdown_text,
                font=("Microsoft YaHei", 12, "bold"),
                fill=text_color,
                tags="text"
            )
        
        count_text = f"已喝 {self.drink_count} 杯"
        self.canvas.create_text(
            center_x, center_y + 25,
            text=count_text,
            font=("Microsoft YaHei", 9),
            fill="white",
            tags="text"
        )
        
    def start_countdown(self):
        if self.countdown_timer:
            self.countdown_timer.cancel()
            
        def countdown():
            while True:
                time.sleep(1)
                if self.remaining_seconds > 0:
                    self.remaining_seconds -= 1
                    self.root.after(0, self._update_countdown_display)
                else:
                    break
                    
        self.countdown_thread = threading.Thread(target=countdown, daemon=True)
        self.countdown_thread.start()
        
    def _update_countdown_display(self):
        if not self.is_reminder_active:
            self.draw_ball(reminding=False)
        
    def on_mouse_down(self, event):
        self.is_dragging = True
        self.click_start_time = time.time()
        self.offset_x = event.x
        self.offset_y = event.y
        
    def on_mouse_move(self, event):
        if self.is_dragging:
            x = self.root.winfo_pointerx() - self.offset_x
            y = self.root.winfo_pointery() - self.offset_y
            self.root.geometry(f"+{x}+{y}")
            
    def on_mouse_up(self, event):
        self.is_dragging = False
        
        if self.click_start_time and time.time() - self.click_start_time < 0.3:
            self.show_menu(event)
            
    def show_menu(self, event):
        if self.menu_window and self.menu_window.winfo_exists():
            self.menu_window.destroy()
            self.menu_window = None
            return
            
        self.menu_window = tk.Toplevel(self.root)
        self.menu_window.overrideredirect(True)
        self.menu_window.attributes("-topmost", True)
        
        menu_frame = tk.Frame(self.menu_window, bg="white", padx=10, pady=10)
        menu_frame.pack()
        
        info_frame = tk.Frame(menu_frame, bg="#E3F2FD", padx=15, pady=10)
        info_frame.pack(fill=tk.X, pady=(0, 10))
        
        count_label = tk.Label(
            info_frame,
            text=f"💧 今日已喝：{self.drink_count} 杯",
            font=("Microsoft YaHei", 11, "bold"),
            bg="#E3F2FD",
            fg="#1565C0"
        )
        count_label.pack(anchor="w")
        
        if self.is_reminder_active:
            time_label = tk.Label(
                info_frame,
                text="⏰ 状态：等待确认喝水",
                font=("Microsoft YaHei", 10),
                bg="#E3F2FD",
                fg="#E65100"
            )
        else:
            time_label = tk.Label(
                info_frame,
                text=f"⏰ 下次提醒：{self.format_countdown(self.remaining_seconds)}",
                font=("Microsoft YaHei", 10),
                bg="#E3F2FD",
                fg="#1565C0"
            )
        time_label.pack(anchor="w")
        
        if self.last_drink_time:
            last_time = self.last_drink_time.strftime("%H:%M")
            last_label = tk.Label(
                info_frame,
                text=f"🕐 上次喝水：{last_time}",
                font=("Microsoft YaHei", 10),
                bg="#E3F2FD",
                fg="#546E7A"
            )
            last_label.pack(anchor="w")
        
        drink_btn = tk.Button(
            menu_frame,
            text="💧 喝了一杯水",
            font=("Microsoft YaHei", 11),
            bg="#4CAF50",
            fg="white",
            activebackground="#43A047",
            activeforeground="white",
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor="hand2",
            command=self.on_active_drink
        )
        drink_btn.pack(fill=tk.X, pady=(0, 5))
        
        reset_btn = tk.Button(
            menu_frame,
            text="🔄 重置今日计数",
            font=("Microsoft YaHei", 10),
            bg="#FF9800",
            fg="white",
            activebackground="#F57C00",
            activeforeground="white",
            relief=tk.FLAT,
            padx=20,
            pady=6,
            cursor="hand2",
            command=self.reset_count
        )
        reset_btn.pack(fill=tk.X, pady=(0, 5))
        
        exit_btn = tk.Button(
            menu_frame,
            text="退出程序",
            font=("Microsoft YaHei", 10),
            bg="#f5f5f5",
            fg="#333",
            activebackground="#e3e3e3",
            activeforeground="#333",
            relief=tk.FLAT,
            padx=20,
            pady=6,
            cursor="hand2",
            command=self.exit_app
        )
        exit_btn.pack(fill=tk.X)
        
        x = self.root.winfo_pointerx() - 80
        y = self.root.winfo_pointery() - 180
        
        self.menu_window.geometry(f"+{x}+{y}")
        
        def on_focus_out(event):
            if self.menu_window and self.menu_window.winfo_exists():
                self.menu_window.after(100, self.close_menu)
                
        self.menu_window.bind("<FocusOut>", on_focus_out)
        self.menu_window.focus_set()
        
    def close_menu(self):
        if self.menu_window and self.menu_window.winfo_exists():
            self.menu_window.destroy()
            self.menu_window = None
            
    def show_success_toast(self, count):
        if self.success_window and self.success_window.winfo_exists():
            self.success_window.destroy()
            
        self.success_window = tk.Toplevel(self.root)
        self.success_window.overrideredirect(True)
        self.success_window.attributes("-topmost", True)
        self.success_window.attributes("-alpha", 0.0)
        
        toast_frame = tk.Frame(
            self.success_window, 
            bg="#4CAF50", 
            padx=25, 
            pady=15,
            relief=tk.FLAT
        )
        toast_frame.pack()
        
        icon_label = tk.Label(
            toast_frame,
            text="✅",
            font=("Segoe UI Emoji", 20),
            bg="#4CAF50"
        )
        icon_label.pack(side=tk.LEFT, padx=(0, 10))
        
        text_frame = tk.Frame(toast_frame, bg="#4CAF50")
        text_frame.pack(side=tk.LEFT)
        
        title_label = tk.Label(
            text_frame,
            text="太棒了！",
            font=("Microsoft YaHei", 13, "bold"),
            bg="#4CAF50",
            fg="white"
        )
        title_label.pack(anchor="w")
        
        desc_label = tk.Label(
            text_frame,
            text=f"已喝 {count} 杯水，继续保持！",
            font=("Microsoft YaHei", 10),
            bg="#4CAF50",
            fg="white"
        )
        desc_label.pack(anchor="w")
        
        screen_width = self.success_window.winfo_screenwidth()
        screen_height = self.success_window.winfo_screenheight()
        
        toast_width = 220
        toast_height = 60
        x = (screen_width - toast_width) // 2
        y = screen_height - 150
        
        self.success_window.geometry(f"{toast_width}x{toast_height}+{x}+{y}")
        
        def fade_in():
            alpha = self.success_window.attributes("-alpha")
            if alpha < 1.0:
                self.success_window.attributes("-alpha", alpha + 0.1)
                self.success_window.after(30, fade_in)
            else:
                self.success_window.after(2000, fade_out)
                
        def fade_out():
            alpha = self.success_window.attributes("-alpha")
            if alpha > 0.0:
                self.success_window.attributes("-alpha", alpha - 0.1)
                self.success_window.after(30, fade_out)
            else:
                if self.success_window and self.success_window.winfo_exists():
                    self.success_window.destroy()
                    self.success_window = None
                    
        self.success_window.after(100, fade_in)
        
    def start_reminder_timer(self):
        if self.reminder_timer:
            self.reminder_timer.cancel()
            
        self.remaining_seconds = REMINDER_INTERVAL_MINUTES * 60
        
        self.reminder_timer = threading.Timer(
            REMINDER_INTERVAL_MINUTES * 60,
            self.show_reminder
        )
        self.reminder_timer.daemon = True
        self.reminder_timer.start()
        
        self.start_countdown()
        
    def show_reminder(self):
        if self.is_reminder_active:
            return
            
        self.is_reminder_active = True
        self.root.after(0, self._show_reminder_ui)
        
    def _show_reminder_ui(self):
        self.draw_ball(reminding=True)
        self.create_reminder_window()
        
    def create_reminder_window(self):
        if self.reminder_window and self.reminder_window.winfo_exists():
            self.reminder_window.lift()
            self.reminder_window.focus_set()
            return
            
        self.reminder_window = tk.Toplevel(self.root)
        self.reminder_window.title("喝水提醒")
        self.reminder_window.attributes("-topmost", True)
        self.reminder_window.resizable(False, False)
        self.reminder_window.protocol("WM_DELETE_WINDOW", lambda: None)
        
        window_width = 420
        window_height = 320
        screen_width = self.reminder_window.winfo_screenwidth()
        screen_height = self.reminder_window.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.reminder_window.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        bg_frame = tk.Frame(self.reminder_window, bg="#667eea")
        bg_frame.pack(fill=tk.BOTH, expand=True)
        
        content_frame = tk.Frame(bg_frame, bg="white")
        content_frame.place(relx=0.5, rely=0.5, anchor="center", width=360, height=260)
        
        icon_label = tk.Label(
            content_frame,
            text="💧",
            font=("Segoe UI Emoji", 48),
            bg="white"
        )
        icon_label.pack(pady=(10, 5))
        
        title_label = tk.Label(
            content_frame,
            text="该喝水了！",
            font=("Microsoft YaHei", 18, "bold"),
            bg="white",
            fg="#333"
        )
        title_label.pack(pady=(0, 5))
        
        msg_label = tk.Label(
            content_frame,
            text="工作再忙，也别忘了喝水哦！\n保持充足的水分对身体很重要。",
            font=("Microsoft YaHei", 11),
            bg="white",
            fg="#666",
            justify="center"
        )
        msg_label.pack(pady=(0, 10))
        
        count_info = tk.Label(
            content_frame,
            text=f"今日已喝：{self.drink_count} 杯",
            font=("Microsoft YaHei", 10, "bold"),
            bg="#E3F2FD",
            fg="#1565C0",
            padx=15,
            pady=5
        )
        count_info.pack(pady=(0, 10))
        
        btn_frame = tk.Frame(content_frame, bg="white")
        btn_frame.pack(pady=(0, 10))
        
        confirm_btn = tk.Button(
            btn_frame,
            text="✅ 确认喝水",
            font=("Microsoft YaHei", 11, "bold"),
            bg="#4CAF50",
            fg="white",
            activebackground="#43A047",
            activeforeground="white",
            relief=tk.FLAT,
            padx=25,
            pady=10,
            cursor="hand2",
            command=self.on_confirm_drink
        )
        confirm_btn.pack(side=tk.LEFT, padx=10)
        
        active_btn = tk.Button(
            btn_frame,
            text="💧 主动喝水",
            font=("Microsoft YaHei", 11, "bold"),
            bg="#2196F3",
            fg="white",
            activebackground="#1976D2",
            activeforeground="white",
            relief=tk.FLAT,
            padx=25,
            pady=10,
            cursor="hand2",
            command=self.on_active_drink_from_reminder
        )
        active_btn.pack(side=tk.LEFT, padx=10)
        
        note_label = tk.Label(
            content_frame,
            text="点击「确认喝水」后弹窗才会关闭",
            font=("Microsoft YaHei", 9),
            bg="white",
            fg="#999"
        )
        note_label.pack()
        
    def on_confirm_drink(self):
        self.is_reminder_active = False
        self.drink_count += 1
        self.last_drink_time = datetime.now()
        
        if self.reminder_window and self.reminder_window.winfo_exists():
            self.reminder_window.destroy()
            self.reminder_window = None
            
        self.draw_ball(reminding=False)
        self.start_reminder_timer()
        self.show_success_toast(self.drink_count)
        
    def on_active_drink_from_reminder(self):
        self.on_confirm_drink()
        
    def on_active_drink(self):
        self.close_menu()
        
        if self.is_reminder_active:
            self.on_confirm_drink()
        else:
            self.drink_count += 1
            self.last_drink_time = datetime.now()
            self.start_reminder_timer()
            self.draw_ball(reminding=False)
            self.show_success_toast(self.drink_count)
            
    def reset_count(self):
        self.drink_count = 0
        self.close_menu()
        self.draw_ball(reminding=False)
        
    def exit_app(self):
        if self.reminder_timer:
            self.reminder_timer.cancel()
        if self.countdown_timer:
            self.countdown_timer.cancel()
        self.root.quit()
        
    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = WaterReminderApp()
    app.run()
