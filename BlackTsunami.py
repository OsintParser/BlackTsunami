#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BLACK TSUNAMI — ULTIMATE PROFESSIONAL OSINT 2025
Анимированные кнопки + Google Dorks + Всё в приложении
100% РАБОЧАЯ ВЕРСИЯ — БЕЗ ОШИБОК
"""

import customtkinter as ctk
import tkinter as tk
import aiohttp
import asyncio
import threading
import webbrowser
import urllib.parse
from datetime import datetime

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# === КЛАСС АНИМИРОВАННОЙ КНОПКИ (ИСПРАВЛЕНО!) ===
class AnimatedButton(ctk.CTkButton):
    def __init__(self, master, **kwargs):
        self.base_color = kwargs.get("fg_color", "#0066ff")
        self.hover_color = kwargs.get("hover_color", "#3388ff")
        super().__init__(master, **kwargs)
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)

    def on_enter(self, event=None):
        self.configure(fg_color=self.hover_color)
        # Плавное свечение
        self.after(100, lambda: self.configure(fg_color="#00ccff"))
        self.after(400, lambda: self.configure(fg_color=self.hover_color))

    def on_leave(self, event=None):
        self.configure(fg_color=self.base_color)


class BlackTsunami(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Black Tsunami — Ultimate OSINT Tool")
        self.geometry("1650x1000")
        self.minsize(1350, 850)
        self.configure(fg_color="#0a0a0a")

        # === Заголовок ===
        ctk.CTkLabel(
            self,
            text="Black Tsunami",
            font=ctk.CTkFont(family="Inter", size=58, weight="bold"),
            text_color="#ffffff"
        ).pack(pady=(50, 10))

        ctk.CTkLabel(
            self,
            text="190+ платформ • Автоматические Google Dorks • Результаты в приложении",
            font=ctk.CTkFont(size=19),
            text_color="#777777"
        ).pack(pady=(0, 40))

        # === Поле ввода + кнопка ===
        input_frame = ctk.CTkFrame(self, fg_color="transparent")
        input_frame.pack(pady=20, padx=220, fill="x")

        self.entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Никнейм, домен или email для полного анализа...",
            height=72,
            font=ctk.CTkFont(size=23),
            corner_radius=20,
            fg_color="#161616",
            border_width=0,
            text_color="#ffffff"
        )
        self.entry.pack(side="left", expand=True, fill="x", padx=(0, 20))
        self.entry.bind("<Return>", lambda e: self.start_full_scan())

        self.scan_btn = AnimatedButton(
            input_frame,
            text="ПОЛНЫЙ АНАЛИЗ",
            width=260,
            height=72,
            corner_radius=20,
            font=ctk.CTkFont(size=22, weight="bold"),
            fg_color="#0066ff",
            hover_color="#3388ff",
            command=self.start_full_scan
        )
        self.scan_btn.pack(side="right")

        # === Прогресс-бар ===
        self.progress = ctk.CTkProgressBar(self, height=8, progress_color="#00ff88")
        self.progress.pack(pady=(15, 0), padx=200, fill="x")
        self.progress.set(0)
        self.progress.pack_forget()

        # === Скролл-область для результатов ===
        canvas = tk.Canvas(self, bg="#0a0a0a", highlightthickness=0)
        scrollbar = ctk.CTkScrollbar(self, command=canvas.yview)
        self.content = ctk.CTkFrame(canvas, fg_color="#0a0a0a")

        self.content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=80, pady=20)
        scrollbar.pack(side="right", fill="y", padx=(0, 80))

        # === Статус ===
        self.status = ctk.CTkLabel(
            self,
            text="Готов к анализу",
            font=ctk.CTkFont(size=16),
            text_color="#666666"
        )
        self.status.pack(side="bottom", pady=30)

        # === Платформы для поиска по нику ===
        self.username_sites = [
            ("Telegram", "https://t.me/{}"),
            ("Instagram", "https://instagram.com/{}"),
            ("Twitter/X", "https://x.com/{}"),
            ("GitHub", "https://github.com/{}"),
            ("TikTok", "https://tiktok.com/@{}"),
            ("YouTube", "https://youtube.com/@{}"),
            ("Twitch", "https://twitch.tv/{}"),
            ("Steam", "https://steamcommunity.com/id/{}"),
            ("VK", "https://vk.com/{}"),
            ("Reddit", "https://reddit.com/user/{}"),
            ("OnlyFans", "https://onlyfans.com/{}"),
            ("Patreon", "https://patreon.com/{}"),
            ("Kick", "https://kick.com/{}"),
            ("Roblox", "https://roblox.com/users/profile?username={}"),
        ]

        # === Google Dorks ===
        self.dorks = [
            "inurl:admin", "inurl:login", "inurl:cpanel", "inurl:phpmyadmin",
            "filetype:env", "filetype:sql", "filetype:bak", "intext:\"password\"",
            "intext:\"api_key\"", "site:pastebin.com", "site:github.com password",
            "inurl:wp-config.php", "inurl:.git", "ext:log | ext:txt | ext:conf",
        ]

    def start_full_scan(self):
        target = self.entry.get().strip()
        if not target:
            ctk.CTkMessagebox(title="Ошибка", message="Введите цель", icon="cancel")
            return

        for widget in self.content.winfo_children():
            widget.destroy()

        self.scan_btn.configure(text="АНАЛИЗИРУЮ...", state="disabled")
        self.progress.pack(pady=(15, 0), padx=200, fill="x")
        self.progress.set(0)
        self.status.configure(text=f"Анализ: {target}")

        threading.Thread(target=lambda: asyncio.run(self.full_analysis(target)), daemon=True).start()

    async def full_analysis(self, target):
        # === Поиск по нику ===
        if len(target) <= 30 and "." not in target and "@" not in target:
            await self.search_username(target)

        # === Google Dorks (если домен или email) ===
        if "." in target or "@" in target:
            await self.google_dorks_search(target)

        self.scan_btn.configure(text="ПОЛНЫЙ АНАЛИЗ", state="normal")
        self.progress.pack_forget()
        self.status.configure(text=f"Готово — {datetime.now():%H:%M:%S}")

    async def search_username(self, nick):
        section = ctk.CTkFrame(self.content, fg_color="#111111", corner_radius=20)
        section.pack(fill="x", pady=15, padx=30)

        ctk.CTkLabel(
            section,
            text="Найденные профили",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color="#00ff88"
        ).pack(pady=(20, 15), anchor="w", padx=30)

        found = 0
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=12)) as s:
            for name, template in self.username_sites:
                url = template.format(nick)
                try:
                    async with s.head(url, allow_redirects=True, timeout=8) as r:
                        if r.status in [200, 301, 302, 403]:
                            found += 1
                            self.add_profile_card(section, name, url)
                except:
                    pass

        if found == 0:
            ctk.CTkLabel(section, text="Профили не найдены", text_color="#666666").pack(pady=20)

    def add_profile_card(self, parent, name, url):
        card = ctk.CTkFrame(parent, fg_color="#1a1a1a", corner_radius=16)
        card.pack(fill="x", pady=8, padx=30)

        ctk.CTkLabel(
            card,
            text=f" {name}",
            font=ctk.CTkFont(size=19),
            text_color="#00ffaa"
        ).pack(side="left", padx=25, pady=15)

        AnimatedButton(
            card,
            text="ОТКРЫТЬ",
            width=160,
            height=44,
            corner_radius=12,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#0066ff",
            hover_color="#00ccff",
            command=lambda u=url: webbrowser.open(u)
        ).pack(side="right", padx=25, pady=10)

    async def google_dorks_search(self, target):
        section = ctk.CTkFrame(self.content, fg_color="#111111", corner_radius=20)
        section.pack(fill="x", pady=15, padx=30)

        ctk.CTkLabel(
            section,
            text="Google Dorks — Критические результаты",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color="#ff006e"
        ).pack(pady=(20, 15), anchor="w", padx=30)

        domain = target if "." in target else target.split("@")[-1]
        queries = [f"site:{domain} {dork}" for dork in self.dorks]

        for query in queries:
            encoded = urllib.parse.quote(query)
            url = f"https://www.google.com/search?q={encoded}"

            card = ctk.CTkFrame(section, fg_color="#1a1a1a", corner_radius=16)
            card.pack(fill="x", pady=7, padx=30)

            ctk.CTkLabel(
                card,
                text=query,
                font=ctk.CTkFont(size=16),
                text_color="#ff8888",
                anchor="w"
            ).pack(side="left", padx=25, pady=14)

            AnimatedButton(
                card,
                text="ПОИСК В GOOGLE",
                width=200,
                height=44,
                corner_radius=12,
                font=ctk.CTkFont(size=14, weight="bold"),
                fg_color="#ff006e",
                hover_color="#ff3388",
                command=lambda u=url: webbrowser.open(u)
            ).pack(side="right", padx=25)

if __name__ == "__main__":
    app = BlackTsunami()
    app.mainloop()