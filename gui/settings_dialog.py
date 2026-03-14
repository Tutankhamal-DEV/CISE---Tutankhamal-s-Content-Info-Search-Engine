import customtkinter as ctk
import os
from tkinter import filedialog
from config import (
    BG_COLOR, BG_SECONDARY, BG_CARD, BG_INPUT, ACCENT, ACCENT_HOVER,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED, BORDER_SUBTLE,
    SUCCESS_COLOR,
    FONT_FAMILY, FONT_SIZE_HEADING, FONT_SIZE_BODY, FONT_SIZE_SMALL,
    FONT_SIZE_TINY, LANGUAGES, Settings, get_icon_path,
    get_ui_text,
)
import webbrowser

class SettingsDialog(ctk.CTkToplevel):
    def __init__(self, parent, on_save_callback=None, **kwargs):
        super().__init__(master=parent, **kwargs)
        self.on_save = on_save_callback
        self.settings = Settings()
        self.lang_code = self.settings.get("language") or "pt-BR"

        self.title(get_ui_text(self.lang_code, "settings_title"))
        self.geometry("620x640")
        self.configure(fg_color=BG_COLOR)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        icon_path = get_icon_path()
        if icon_path:
            self.after(200, lambda: self.iconbitmap(icon_path))

        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 620) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 640) // 2
        self.geometry(f"+{x}+{y}")

        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(
            self,
            text=get_ui_text(self.lang_code, "settings_title"),
            font=(FONT_FAMILY, FONT_SIZE_HEADING, "bold"),
            text_color=ACCENT,
        ).pack(anchor="w", padx=24, pady=(20, 12))

        scroll_frame = ctk.CTkScrollableFrame(
            self, fg_color="transparent", corner_radius=0
        )
        scroll_frame.pack(fill="both", expand=True, padx=8, pady=0)

        frame = ctk.CTkFrame(scroll_frame, fg_color=BG_CARD, corner_radius=8)
        frame.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(
            frame,
            text=get_ui_text(self.lang_code, "tmdb_credentials"),
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=16, pady=(12, 2))

        ctk.CTkLabel(
            frame,
            text=get_ui_text(self.lang_code, "credential_manager_info"),
            font=(FONT_FAMILY, FONT_SIZE_TINY, "bold"),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", padx=16, pady=(0, 8))

        ctk.CTkLabel(
            frame,
            text="API Key",
            font=(FONT_FAMILY, FONT_SIZE_TINY, "bold"),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", padx=16, pady=(0, 2))

        self.api_entry = ctk.CTkEntry(
            frame,
            placeholder_text=get_ui_text(self.lang_code, "api_key_placeholder"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            fg_color=BG_INPUT,
            border_color=BORDER_SUBTLE,
            text_color=TEXT_PRIMARY,
            placeholder_text_color=TEXT_MUTED,
            border_width=2,
            corner_radius=8,
            height=36,
            show="•",
        )
        self.api_entry.pack(fill="x", padx=16, pady=(0, 8))
        current_key = self.settings.get("tmdb_api_key")
        if current_key:
            self.api_entry.insert(0, current_key)

        ctk.CTkLabel(
            frame,
            text="Read Access Token",
            font=(FONT_FAMILY, FONT_SIZE_TINY, "bold"),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", padx=16, pady=(0, 2))

        self.token_entry = ctk.CTkEntry(
            frame,
            placeholder_text=get_ui_text(self.lang_code, "token_placeholder"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            fg_color=BG_INPUT,
            border_color=BORDER_SUBTLE,
            text_color=TEXT_PRIMARY,
            placeholder_text_color=TEXT_MUTED,
            border_width=2,
            corner_radius=8,
            height=36,
            show="•",
        )
        self.token_entry.pack(fill="x", padx=16, pady=(0, 4))
        current_token = self.settings.get("tmdb_read_token")
        if current_token:
            self.token_entry.insert(0, current_token)

        ctk.CTkLabel(
            frame,
            text="Obtenha em: themoviedb.org/settings/api",
            font=(FONT_FAMILY, FONT_SIZE_TINY, "bold"),
            text_color=TEXT_MUTED,
        ).pack(anchor="w", padx=16, pady=(0, 12))

        ctk.CTkButton(
            frame,
            text=get_ui_text(self.lang_code, "clear_keys_btn"),
            font=(FONT_FAMILY, FONT_SIZE_TINY, "bold"),
            fg_color="transparent",
            border_width=1,
            border_color=ACCENT,
            text_color=ACCENT,
            hover_color="#220000",
            height=28,
            command=self._clear_keys,
        ).pack(padx=16, pady=(0, 12), fill="x")

        frame_links = ctk.CTkFrame(scroll_frame, fg_color=BG_CARD, corner_radius=8)
        frame_links.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(
            frame_links,
            text=get_ui_text(self.lang_code, "external_resources"),
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=16, pady=(12, 8))

        ctk.CTkButton(
            frame_links,
            text=get_ui_text(self.lang_code, "tmdb_site_btn"),
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            fg_color="#CC0000",
            hover_color="#FF0000",
            text_color="#FFFFFF",
            corner_radius=6,
            height=32,
            command=lambda: webbrowser.open("https://www.themoviedb.org/"),
        ).pack(fill="x", padx=16, pady=(0, 12))

        notice_frame = ctk.CTkFrame(scroll_frame, fg_color="#1A1500", border_width=1, border_color="#332200", corner_radius=8)
        notice_frame.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(
            notice_frame,
            text=get_ui_text(self.lang_code, "commercial_notice_title"),
            font=(FONT_FAMILY, FONT_SIZE_TINY, "bold"),
            text_color="#FFAA33",
        ).pack(anchor="w", padx=12, pady=(8, 4))

        ctk.CTkLabel(
            notice_frame,
            text=get_ui_text(self.lang_code, "commercial_notice_text"),
            font=(FONT_FAMILY, FONT_SIZE_TINY, "bold"),
            text_color="#AAAAAA",
            wraplength=540,
            justify="left",
        ).pack(anchor="w", padx=12, pady=(0, 8))

        frame2 = ctk.CTkFrame(scroll_frame, fg_color=BG_CARD, corner_radius=8)
        frame2.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(
            frame2,
            text=get_ui_text(self.lang_code, "output_dir_label"),
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=16, pady=(12, 4))

        dir_frame = ctk.CTkFrame(frame2, fg_color="transparent")
        dir_frame.pack(fill="x", padx=16, pady=(0, 12))

        self.dir_entry = ctk.CTkEntry(
            dir_frame,
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            fg_color=BG_INPUT,
            border_color=BORDER_SUBTLE,
            text_color=TEXT_PRIMARY,
            border_width=2,
            corner_radius=8,
            height=34,
        )
        self.dir_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.dir_entry.insert(0, self.settings.get("output_dir"))

        ctk.CTkButton(
            dir_frame,
            text="📁",
            width=40,
            height=34,
            fg_color=BG_INPUT,
            hover_color=ACCENT,
            text_color=TEXT_PRIMARY,
            corner_radius=6,
            command=self._browse_dir,
        ).pack(side="right")

        frame3 = ctk.CTkFrame(scroll_frame, fg_color=BG_CARD, corner_radius=8)
        frame3.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(
            frame3,
            text=get_ui_text(self.lang_code, "lang_pref_label"),
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=16, pady=(12, 4))

        current_lang = self.settings.get("language")
        lang_name = "Português (BR)"
        for name, code in LANGUAGES.items():
            if code == current_lang:
                lang_name = name
                break

        self.lang_var = ctk.StringVar(value=lang_name)
        ctk.CTkOptionMenu(
            frame3,
            values=list(LANGUAGES.keys()),
            variable=self.lang_var,
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            fg_color=BG_INPUT,
            button_color=ACCENT,
            button_hover_color=ACCENT_HOVER,
            dropdown_fg_color=BG_INPUT,
            dropdown_text_color=TEXT_PRIMARY,
            dropdown_hover_color=ACCENT,
            text_color=TEXT_PRIMARY,
            corner_radius=8,
            height=36,
        ).pack(fill="x", padx=16, pady=(0, 12))

        frame4 = ctk.CTkFrame(scroll_frame, fg_color=BG_CARD, corner_radius=8)
        frame4.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(
            frame4,
            text=get_ui_text(self.lang_code, "download_limits"),
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=16, pady=(12, 8))

        limits_grid = ctk.CTkFrame(frame4, fg_color="transparent")
        limits_grid.pack(fill="x", padx=16, pady=(0, 12))

        limit_configs = [
            (get_ui_text(self.lang_code, "max_posters"), "max_posters", 5),
            (get_ui_text(self.lang_code, "max_backdrops"), "max_backdrops", 10),
            (get_ui_text(self.lang_code, "max_cast_photos"), "max_cast_photos", 20),
        ]

        for i, (label, key, default) in enumerate(limit_configs):
            ctk.CTkLabel(
                limits_grid,
                text=label,
                font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
                text_color=TEXT_MUTED,
            ).grid(row=i, column=0, sticky="w", padx=(0, 12), pady=2)

            entry = ctk.CTkEntry(
                limits_grid,
                width=60,
                height=28,
                font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
                fg_color=BG_INPUT,
                border_color=BORDER_SUBTLE,
                text_color=TEXT_PRIMARY,
                border_width=2,
                corner_radius=8,
                justify="center",
            )
            entry.grid(row=i, column=1, pady=2)
            entry.insert(0, str(self.settings.get(key) or default))
            setattr(self, f"limit_{key}", entry)

        self.status_label = ctk.CTkLabel(
            self,
            text="",
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            text_color=SUCCESS_COLOR,
        )
        self.status_label.pack(padx=24, pady=(0, 4))

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=24, pady=(0, 20))

        ctk.CTkButton(
            btn_frame,
            text=get_ui_text(self.lang_code, "cancel"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            fg_color=BG_CARD,
            hover_color=BG_INPUT,
            text_color=TEXT_SECONDARY,
            corner_radius=6,
            height=40,
            width=120,
            command=self.destroy,
        ).pack(side="left")

        ctk.CTkButton(
            btn_frame,
            text=get_ui_text(self.lang_code, "save"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color="#FFFFFF",
            corner_radius=6,
            height=40,
            width=160,
            command=self._save,
        ).pack(side="right")

    def _browse_dir(self):
        directory = filedialog.askdirectory(
            title=get_ui_text(self.lang_code, "select_output_dir"),
            initialdir=self.dir_entry.get(),
        )
        if directory:
            self.dir_entry.delete(0, "end")
            self.dir_entry.insert(0, directory)

    def _clear_keys(self):
        self.api_entry.delete(0, "end")
        self.token_entry.delete(0, "end")
        self.settings.set("tmdb_api_key", "")
        self.settings.set("tmdb_read_token", "")
        self.status_label.configure(text=get_ui_text(self.lang_code, "cleared_msg"))

    def _save(self):
        self.settings.set("tmdb_api_key", self.api_entry.get().strip())
        self.settings.set("tmdb_read_token", self.token_entry.get().strip())
        
        out_dir = self.dir_entry.get().strip()
        if out_dir:
            try:
                if not os.path.exists(out_dir):
                    os.makedirs(out_dir, exist_ok=True)
                self.settings.set("output_dir", out_dir)
            except Exception as e:
                self.status_label.configure(text=f"Erro ao criar pasta: {e}", text_color="red")
                return

        self.settings.set("language", LANGUAGES.get(self.lang_var.get(), "pt-BR"))

        for key in ["max_posters", "max_backdrops", "max_cast_photos"]:
            entry = getattr(self, f"limit_{key}", None)
            if entry:
                try:
                    self.settings.set(key, int(entry.get()))
                except ValueError:
                    pass

        self.settings.save()
        self.status_label.configure(text=get_ui_text(self.lang_code, "saved_msg"))

        if self.on_save:
            self.on_save(self.settings)

        self.after(1500, self.destroy)
