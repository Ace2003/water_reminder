import tkinter as tk
from tkinter import ttk
import threading
import time
from datetime import datetime, timedelta

REMINDER_INTERVAL_MINUTES = 30

class ModernStyle:
    BG_PRIMARY = "#0F172A"
    BG_SECONDARY = "#1E293B"
    BG_CARD = "#334155"
    BG_HOVER = "#475569"
    
    ACCENT_BLUE = "#3B82F6"
    ACCENT_BLUE_LIGHT = "#60A5FA"
    ACCENT_GREEN = "#10B981"
    ACCENT_GREEN_LIGHT = "#34D399"
    ACCENT_ORANGE = "#F59E0B"
    ACCENT_ORANGE_LIGHT = "#FBBF24"
    ACCENT_RED = "#EF4444"
    
    TEXT_PRIMARY = "#F1F5F9"
    TEXT_SECONDARY = "#94A3B8"
    TEXT_MUTED = "#64748B"
    
    BORDER_SUBTLE = "#475569"
    SHADOW_LIGHT = "rgba(0, 0, 0, 0.2)"
    SHADOW_DARK = "rgba(0, 0, 0, 0.4)"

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
        self.pulse_animation_id = None
        
        self.setup_ball_window()
        self.start_reminder_timer()
        self.start_countdown()
        
    def setup_ball_window(self):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        window_size = 140
        x = screen_width - window_size - 40
        y = screen_height - window_size - 60
        
        self.root.geometry(f"{window_size}x{window_size}+{x}+{y}")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        
        self.root.configure(bg=ModernStyle.BG_PRIMARY)
        self.root.attributes("-transparentcolor", ModernStyle.BG_PRIMARY)
        
        self.canvas = tk.Canvas(
            self.root, 
            width=window_size, 
            height=window_size, 
            bg=ModernStyle.BG_PRIMARY, 
            highlightthickness=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        self.draw_ball()
        
        self.canvas.bind("<Button-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)
        self.canvas.bind("<Button-3>", self.show_menu)
        self.canvas.bind("<Enter>", self.on_hover_enter)
        self.canvas.bind("<Leave>", self.on_hover_leave)
        
        self.offset_x = 0
        self.offset_y = 0
        self.is_dragging = False
        self.click_start_time = None
        self.is_hovered = False
        
    def on_hover_enter(self, event):
        self.is_hovered = True
        self.draw_ball(hover=True)
        
    def on_hover_leave(self, event):
        self.is_hovered = False
        self.draw_ball()
        
    def format_countdown(self, seconds):
        if seconds <= 0:
            return "00:00"
        minutes = seconds // 60
        secs = seconds % 60
        return f"{minutes:02d}:{secs:02d}"
        
    def draw_ball(self, reminding=False, hover=False):
        self.canvas.delete("all")
        
        size = 130
        x1, y1 = 5, 5
        x2, y2 = x1 + size, y1 + size
        center_x = (x1 + x2) / 2
        center_y = (y1 + y2) / 2
        
        if self.is_reminder_active:
            border_color = ModernStyle.ACCENT_ORANGE
            bg_color = ModernStyle.BG_CARD
        elif hover:
            border_color = ModernStyle.ACCENT_BLUE_LIGHT
            bg_color = ModernStyle.BG_HOVER
        else:
            border_color = ModernStyle.ACCENT_BLUE
            bg_color = ModernStyle.BG_CARD
        
        self.canvas.create_oval(
            x1 - 2, y1 - 2, x2 + 2, y2 + 2,
            fill="",
            outline="",
            tags="shadow"
        )
        
        self.canvas.create_oval(
            x1 + 1, y1 + 1, x2 + 1, y2 + 1,
            fill="",
            outline=ModernStyle.BG_PRIMARY,
            width=4,
            tags="shadow"
        )
        
        self.canvas.create_oval(
            x1, y1, x2, y2,
            fill=bg_color,
            outline=border_color,
            width=3,
            tags="ball"
        )
        
        if self.is_reminder_active:
            self._start_pulse_animation()
        else:
            self._stop_pulse_animation()
        
        icon_y = center_y - 22
        self.canvas.create_text(
            center_x, icon_y,
            text="💧",
            font=("Segoe UI Emoji", 24),
            fill=ModernStyle.TEXT_PRIMARY,
            tags="icon"
        )
        
        if self.is_reminder_active:
            status_text = "该喝水了"
            text_color = ModernStyle.ACCENT_ORANGE_LIGHT
        else:
            status_text = self.format_countdown(self.remaining_seconds)
            text_color = ModernStyle.ACCENT_BLUE_LIGHT
            
        self.canvas.create_text(
            center_x, center_y + 8,
            text=status_text,
            font=("Segoe UI", 14, "bold"),
            fill=text_color,
            tags="countdown"
        )
        
        count_text = f"{self.drink_count} 杯"
        self.canvas.create_text(
            center_x, center_y + 30,
            text=count_text,
            font=("Segoe UI", 10),
            fill=ModernStyle.TEXT_SECONDARY,
            tags="count"
        )
        
    def _start_pulse_animation(self):
        if self.pulse_animation_id:
            return
            
        self.pulse_scale = 1.0
        self.pulse_direction = 1
        
        def animate():
            self.pulse_scale += 0.003 * self.pulse_direction
            
            if self.pulse_scale >= 1.03:
                self.pulse_direction = -1
            elif self.pulse_scale <= 0.99:
                self.pulse_direction = 1
                
            self._update_ball_scale()
            self.pulse_animation_id = self.root.after(30, animate)
            
        self.pulse_animation_id = self.root.after(30, animate)
        
    def _stop_pulse_animation(self):
        if self.pulse_animation_id:
            self.root.after_cancel(self.pulse_animation_id)
            self.pulse_animation_id = None
            
    def _update_ball_scale(self):
        ball_items = self.canvas.find_withtag("ball")
        for item in ball_items:
            coords = self.canvas.coords(item)
            if len(coords) == 4:
                x1, y1, x2, y2 = coords
                cx = (x1 + x2) / 2
                cy = (y1 + y2) / 2
                radius = (x2 - x1) / 2
                new_radius = radius * self.pulse_scale
                self.canvas.coords(
                    item,
                    cx - new_radius, cy - new_radius,
                    cx + new_radius, cy + new_radius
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
            self.draw_ball(hover=self.is_hovered)
        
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
            
    def create_modern_button(self, parent, text, icon="", command=None, style="primary"):
        if style == "primary":
            bg = ModernStyle.ACCENT_BLUE
            fg = ModernStyle.TEXT_PRIMARY
            hover_bg = ModernStyle.ACCENT_BLUE_LIGHT
        elif style == "success":
            bg = ModernStyle.ACCENT_GREEN
            fg = ModernStyle.TEXT_PRIMARY
            hover_bg = ModernStyle.ACCENT_GREEN_LIGHT
        elif style == "warning":
            bg = ModernStyle.ACCENT_ORANGE
            fg = ModernStyle.TEXT_PRIMARY
            hover_bg = ModernStyle.ACCENT_ORANGE_LIGHT
        else:
            bg = ModernStyle.BG_HOVER
            fg = ModernStyle.TEXT_SECONDARY
            hover_bg = ModernStyle.BORDER_SUBTLE
            
        btn_frame = tk.Frame(parent, bg=ModernStyle.BG_CARD)
        btn_frame.pack(fill=tk.X, pady=3)
        
        full_text = f"{icon} {text}" if icon else text
        
        btn = tk.Button(
            btn_frame,
            text=full_text,
            font=("Segoe UI", 11),
            bg=bg,
            fg=fg,
            activebackground=hover_bg,
            activeforeground=fg,
            relief=tk.FLAT,
            padx=16,
            pady=10,
            cursor="hand2",
            command=command
        )
        btn.pack(fill=tk.X)
        
        return btn
        
    def show_menu(self, event):
        if self.menu_window and self.menu_window.winfo_exists():
            self.menu_window.destroy()
            self.menu_window = None
            return
            
        self.menu_window = tk.Toplevel(self.root)
        self.menu_window.overrideredirect(True)
        self.menu_window.attributes("-topmost", True)
        self.menu_window.configure(bg=ModernStyle.BG_SECONDARY)
        
        container = tk.Frame(
            self.menu_window, 
            bg=ModernStyle.BG_SECONDARY,
            padx=16,
            pady=16
        )
        container.pack()
        
        info_card = tk.Frame(
            container,
            bg=ModernStyle.BG_CARD,
            padx=16,
            pady=14
        )
        info_card.pack(fill=tk.X, pady=(0, 12))
        
        header_frame = tk.Frame(info_card, bg=ModernStyle.BG_CARD)
        header_frame.pack(fill=tk.X)
        
        tk.Label(
            header_frame,
            text="📊 今日统计",
            font=("Segoe UI", 10, "bold"),
            bg=ModernStyle.BG_CARD,
            fg=ModernStyle.TEXT_PRIMARY
        ).pack(side=tk.LEFT)
        
        stats_frame = tk.Frame(info_card, bg=ModernStyle.BG_CARD)
        stats_frame.pack(fill=tk.X, pady=(10, 0))
        
        count_frame = tk.Frame(stats_frame, bg=ModernStyle.BG_CARD)
        count_frame.pack(side=tk.LEFT, expand=True, fill=tk.X)
        
        tk.Label(
            count_frame,
            text=f"{self.drink_count}",
            font=("Segoe UI", 24, "bold"),
            bg=ModernStyle.BG_CARD,
            fg=ModernStyle.ACCENT_BLUE_LIGHT
        ).pack()
        
        tk.Label(
            count_frame,
            text="已喝杯数",
            font=("Segoe UI", 9),
            bg=ModernStyle.BG_CARD,
            fg=ModernStyle.TEXT_MUTED
        ).pack()
        
        separator = tk.Frame(stats_frame, bg=ModernStyle.BORDER_SUBTLE, width=1)
        separator.pack(side=tk.LEFT, fill=tk.Y, padx=16)
        
        time_frame = tk.Frame(stats_frame, bg=ModernStyle.BG_CARD)
        time_frame.pack(side=tk.LEFT, expand=True, fill=tk.X)
        
        if self.is_reminder_active:
            next_time = "等待确认"
            time_color = ModernStyle.ACCENT_ORANGE_LIGHT
        else:
            next_time = self.format_countdown(self.remaining_seconds)
            time_color = ModernStyle.ACCENT_BLUE_LIGHT
            
        tk.Label(
            time_frame,
            text=next_time,
            font=("Segoe UI", 18, "bold"),
            bg=ModernStyle.BG_CARD,
            fg=time_color
        ).pack()
        
        tk.Label(
            time_frame,
            text="下次提醒",
            font=("Segoe UI", 9),
            bg=ModernStyle.BG_CARD,
            fg=ModernStyle.TEXT_MUTED
        ).pack()
        
        if self.last_drink_time:
            last_time = self.last_drink_time.strftime("%H:%M")
            tk.Label(
                info_card,
                text=f"🕐 上次喝水: {last_time}",
                font=("Segoe UI", 9),
                bg=ModernStyle.BG_CARD,
                fg=ModernStyle.TEXT_MUTED
            ).pack(pady=(8, 0))
        
        btn_container = tk.Frame(container, bg=ModernStyle.BG_SECONDARY)
        btn_container.pack(fill=tk.X)
        
        self.create_modern_button(
            btn_container,
            "喝了一杯水",
            icon="💧",
            command=self.on_active_drink,
            style="success"
        )
        
        self.create_modern_button(
            btn_container,
            "重置今日计数",
            icon="🔄",
            command=self.reset_count,
            style="warning"
        )
        
        self.create_modern_button(
            btn_container,
            "退出程序",
            icon="",
            command=self.exit_app,
            style="secondary"
        )
        
        self.menu_window.update_idletasks()
        menu_width = self.menu_window.winfo_reqwidth()
        menu_height = self.menu_window.winfo_reqheight()
        
        x = self.root.winfo_pointerx() - menu_width // 2
        y = self.root.winfo_pointery() - menu_height - 20
        
        screen_width = self.menu_window.winfo_screenwidth()
        screen_height = self.menu_window.winfo_screenheight()
        
        if x < 10:
            x = 10
        elif x + menu_width > screen_width - 10:
            x = screen_width - menu_width - 10
            
        if y < 10:
            y = self.root.winfo_pointery() + 20
            
        self.menu_window.geometry(f"+{x}+{y}")
        
        def on_focus_out(event):
            if self.menu_window and self.menu_window.winfo_exists():
                self.menu_window.after(150, self.close_menu)
                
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
        self.success_window.configure(bg=ModernStyle.BG_CARD)
        self.success_window.attributes("-alpha", 0.0)
        
        container = tk.Frame(
            self.success_window,
            bg=ModernStyle.BG_CARD,
            padx=24,
            pady=16
        )
        container.pack()
        
        content = tk.Frame(container, bg=ModernStyle.BG_CARD)
        content.pack()
        
        icon_label = tk.Label(
            content,
            text="✓",
            font=("Segoe UI", 28, "bold"),
            bg=ModernStyle.BG_CARD,
            fg=ModernStyle.ACCENT_GREEN_LIGHT
        )
        icon_label.pack(side=tk.LEFT, padx=(0, 12))
        
        text_content = tk.Frame(content, bg=ModernStyle.BG_CARD)
        text_content.pack(side=tk.LEFT)
        
        tk.Label(
            text_content,
            text="喝水成功",
            font=("Segoe UI", 14, "bold"),
            bg=ModernStyle.BG_CARD,
            fg=ModernStyle.TEXT_PRIMARY
        ).pack(anchor="w")
        
        tk.Label(
            text_content,
            text=f"今日已喝 {count} 杯",
            font=("Segoe UI", 11),
            bg=ModernStyle.BG_CARD,
            fg=ModernStyle.TEXT_SECONDARY
        ).pack(anchor="w")
        
        self.success_window.update_idletasks()
        toast_width = self.success_window.winfo_reqwidth()
        toast_height = self.success_window.winfo_reqheight()
        
        screen_width = self.success_window.winfo_screenwidth()
        screen_height = self.success_window.winfo_screenheight()
        
        x = (screen_width - toast_width) // 2
        y = screen_height - 180
        
        self.success_window.geometry(f"{toast_width}x{toast_height}+{x}+{y}")
        
        def fade_in():
            alpha = self.success_window.attributes("-alpha")
            if alpha < 1.0:
                self.success_window.attributes("-alpha", min(1.0, alpha + 0.08))
                self.success_window.after(20, fade_in)
            else:
                self.success_window.after(2500, fade_out)
                
        def fade_out():
            alpha = self.success_window.attributes("-alpha")
            if alpha > 0.0:
                self.success_window.attributes("-alpha", max(0.0, alpha - 0.05))
                self.success_window.after(30, fade_out)
            else:
                if self.success_window and self.success_window.winfo_exists():
                    self.success_window.destroy()
                    self.success_window = None
                    
        self.success_window.after(50, fade_in)
        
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
        self.draw_ball(hover=self.is_hovered)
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
        self.reminder_window.configure(bg=ModernStyle.BG_PRIMARY)
        self.reminder_window.attributes("-alpha", 0.96)
        
        window_width = 400
        window_height = 280
        screen_width = self.reminder_window.winfo_screenwidth()
        screen_height = self.reminder_window.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.reminder_window.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        container = tk.Frame(
            self.reminder_window,
            bg=ModernStyle.BG_SECONDARY,
            padx=32,
            pady=32
        )
        container.pack(fill=tk.BOTH, expand=True)
        
        icon_frame = tk.Frame(container, bg=ModernStyle.BG_SECONDARY)
        icon_frame.pack(pady=(0, 8))
        
        tk.Label(
            icon_frame,
            text="💧",
            font=("Segoe UI Emoji", 48),
            bg=ModernStyle.BG_SECONDARY
        ).pack()
        
        tk.Label(
            container,
            text="该喝水了",
            font=("Segoe UI", 20, "bold"),
            bg=ModernStyle.BG_SECONDARY,
            fg=ModernStyle.TEXT_PRIMARY
        ).pack(pady=(0, 4))
        
        tk.Label(
            container,
            text="工作再忙，也别忘了补充水分",
            font=("Segoe UI", 12),
            bg=ModernStyle.BG_SECONDARY,
            fg=ModernStyle.TEXT_SECONDARY
        ).pack(pady=(0, 20))
        
        info_badge = tk.Frame(
            container,
            bg=ModernStyle.BG_CARD,
            padx=20,
            pady=10
        )
        info_badge.pack(pady=(0, 24))
        
        tk.Label(
            info_badge,
            text=f"今日已喝 {self.drink_count} 杯",
            font=("Segoe UI", 11),
            bg=ModernStyle.BG_CARD,
            fg=ModernStyle.TEXT_SECONDARY
        ).pack()
        
        btn_frame = tk.Frame(container, bg=ModernStyle.BG_SECONDARY)
        btn_frame.pack()
        
        confirm_btn = tk.Button(
            btn_frame,
            text="✓ 确认喝水",
            font=("Segoe UI", 12, "bold"),
            bg=ModernStyle.ACCENT_GREEN,
            fg=ModernStyle.TEXT_PRIMARY,
            activebackground=ModernStyle.ACCENT_GREEN_LIGHT,
            activeforeground=ModernStyle.TEXT_PRIMARY,
            relief=tk.FLAT,
            padx=28,
            pady=12,
            cursor="hand2",
            command=self.on_confirm_drink
        )
        confirm_btn.pack(side=tk.LEFT, padx=6)
        
        active_btn = tk.Button(
            btn_frame,
            text="💧 主动喝水",
            font=("Segoe UI", 12),
            bg=ModernStyle.BG_CARD,
            fg=ModernStyle.TEXT_PRIMARY,
            activebackground=ModernStyle.BG_HOVER,
            activeforeground=ModernStyle.TEXT_PRIMARY,
            relief=tk.FLAT,
            padx=28,
            pady=12,
            cursor="hand2",
            command=self.on_active_drink_from_reminder
        )
        active_btn.pack(side=tk.LEFT, padx=6)
        
        tk.Label(
            container,
            text="点击「确认喝水」后弹窗才会关闭",
            font=("Segoe UI", 9),
            bg=ModernStyle.BG_SECONDARY,
            fg=ModernStyle.TEXT_MUTED
        ).pack(pady=(16, 0))
        
    def on_confirm_drink(self):
        self.is_reminder_active = False
        self.drink_count += 1
        self.last_drink_time = datetime.now()
        
        if self.reminder_window and self.reminder_window.winfo_exists():
            self.reminder_window.destroy()
            self.reminder_window = None
            
        self.draw_ball(hover=self.is_hovered)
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
            self.draw_ball(hover=self.is_hovered)
            self.show_success_toast(self.drink_count)
            
    def reset_count(self):
        self.drink_count = 0
        self.close_menu()
        self.draw_ball(hover=self.is_hovered)
        
    def exit_app(self):
        self._stop_pulse_animation()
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
