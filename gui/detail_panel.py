import io
import threading
import customtkinter as ctk
from PIL import Image
import requests
from config import (
    BG_COLOR, BG_SECONDARY, BG_CARD, ACCENT, ACCENT_HOVER,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED, BORDER_SUBTLE, BORDER_COLOR,
    FONT_FAMILY, FONT_SIZE_HEADING, FONT_SIZE_BODY, FONT_SIZE_SMALL,
    FONT_SIZE_TINY, DETAIL_PANEL_WIDTH, POSTER_DETAIL_WIDTH,
    POSTER_DETAIL_HEIGHT, TMDB_IMAGE_BASE_URL,
    get_ui_text,
)

class DetailPanel(ctk.CTkFrame):
    def __init__(self, parent, on_export_callback, on_settings_callback, on_open_folder_callback, lang_code="pt-BR", **kwargs):
        super().__init__(
            parent,
            width=DETAIL_PANEL_WIDTH,
            fg_color=BG_SECONDARY,
            corner_radius=0,
            border_width=1,
            border_color=BORDER_SUBTLE,
            **kwargs,
        )
        self.on_export = on_export_callback
        self.on_settings = on_settings_callback
        self.on_open_folder = on_open_folder_callback
        self.lang_code = lang_code
        self.pack_propagate(False)
        self._current_work = None
        self._poster_image = None
        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(
            self,
            text=get_ui_text(self.lang_code, "details_header"),
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            text_color=ACCENT,
        ).pack(anchor="w", padx=16, pady=(12, 8))

        self.scrollable = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color="#333333",
            scrollbar_button_hover_color=ACCENT,
        )
        self.scrollable.pack(fill="both", expand=True, padx=4, pady=(0, 4))

        self._empty_label = ctk.CTkLabel(
            self.scrollable,
            text=get_ui_text(self.lang_code, "detail_instruction"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            text_color=TEXT_MUTED,
            justify="center",
        )
        self._empty_label.pack(expand=True, pady=80)

        btn_container = ctk.CTkFrame(self, fg_color="transparent")
        btn_container.pack(fill="x", padx=12, pady=(4, 12))
        
        self.export_btn = ctk.CTkButton(
            btn_container,
            text=get_ui_text(self.lang_code, "export_btn"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color="#FFFFFF",
            corner_radius=8,
            height=42,
            state="disabled",
            command=self._do_export,
        )
        self.export_btn.pack(side="left", fill="x", expand=True, padx=(0, 4))

        self.folder_btn = ctk.CTkButton(
            btn_container,
            text=get_ui_text(self.lang_code, "open_folder_btn"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color="#FFFFFF",
            corner_radius=8,
            height=42,
            command=self.on_open_folder,
        )
        self.folder_btn.pack(side="left", fill="x", expand=True, padx=2)

        self.settings_btn = ctk.CTkButton(
            btn_container,
            text=get_ui_text(self.lang_code, "settings_btn"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color="#FFFFFF",
            corner_radius=8,
            height=42,
            command=self.on_settings,
        )
        self.settings_btn.pack(side="left", fill="x", expand=True, padx=(4, 0))

    def show_work(self, work):
        self._current_work = work

        for widget in self.scrollable.winfo_children():
            widget.destroy()

        self.poster_label = ctk.CTkLabel(
            self.scrollable,
            text=f"🎬 {get_ui_text(self.lang_code, 'loading_details')}...",
            width=POSTER_DETAIL_WIDTH,
            height=POSTER_DETAIL_HEIGHT,
            fg_color="#1A1A1A",
            corner_radius=8,
            font=(FONT_FAMILY, 14, "bold"),
            text_color=TEXT_MUTED,
        )
        self.poster_label.pack(pady=(8, 12))

        if work.poster_path:
            threading.Thread(
                target=self._load_poster, args=(work.poster_path,), daemon=True
            ).start()

        ctk.CTkLabel(
            self.scrollable,
            text=work.display_title,
            font=(FONT_FAMILY, FONT_SIZE_HEADING, "bold"),
            text_color=TEXT_PRIMARY,
            wraplength=DETAIL_PANEL_WIDTH - 48,
            justify="center",
        ).pack(pady=(0, 2))

        if work.original_title and work.original_title != work.title:
            ctk.CTkLabel(
                self.scrollable,
                text=work.original_title,
                font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
                text_color=TEXT_MUTED,
                wraplength=DETAIL_PANEL_WIDTH - 48,
                justify="center",
            ).pack(pady=(0, 4))

        meta_frame = ctk.CTkFrame(self.scrollable, fg_color="transparent")
        meta_frame.pack(pady=(4, 8))

        badges = []
        if work.year:
            badges.append(work.year)
        if work.runtime:
            badges.append(get_ui_text(self.lang_code, "runtime_min", runtime=work.runtime))
        mtype = get_ui_text(self.lang_code, "movie") if work.media_type == "movie" else get_ui_text(self.lang_code, "tv")
        badges.append(mtype)

        for badge_text in badges:
            ctk.CTkLabel(
                meta_frame,
                text=f" {badge_text} ",
                font=(FONT_FAMILY, FONT_SIZE_TINY, "bold"),
                fg_color="#1A1A1A",
                text_color=TEXT_SECONDARY,
                corner_radius=4,
            ).pack(side="left", padx=2)

        if work.vote_average:
            rating_frame = ctk.CTkFrame(self.scrollable, fg_color="transparent")
            rating_frame.pack(pady=(0, 8))
            stars_count = int(work.vote_average / 2)
            stars = "★" * stars_count + "☆" * (5 - stars_count)
            ctk.CTkLabel(
                rating_frame,
                text=f"{stars}  {work.vote_average:.1f}/10",
                font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
                text_color=ACCENT,
            ).pack()

        if work.genres:
            ctk.CTkLabel(
                self.scrollable,
                text=", ".join(work.genres),
                font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
                text_color=TEXT_SECONDARY,
                wraplength=DETAIL_PANEL_WIDTH - 48,
            ).pack(pady=(0, 8))

        if work.tagline:
            ctk.CTkLabel(
                self.scrollable,
                text=f'"{work.tagline}"',
                font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
                text_color=TEXT_MUTED,
                wraplength=DETAIL_PANEL_WIDTH - 48,
                justify="center",
            ).pack(pady=(0, 8))

        self._add_separator()

        if work.overview:
            self._add_section(get_ui_text(self.lang_code, "synopsis"))
            ctk.CTkLabel(
                self.scrollable,
                text=work.overview,
                font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
                text_color=TEXT_SECONDARY,
                wraplength=DETAIL_PANEL_WIDTH - 48,
                justify="left",
                anchor="w",
            ).pack(fill="x", padx=12, pady=(0, 8))

        if work.cast:
            self._add_separator()
            self._add_section(f"{get_ui_text(self.lang_code, 'cast')} ({len(work.cast)})")
            for c in work.cast[:8]:
                char = f" → {c.character}" if c.character else ""
                ctk.CTkLabel(
                    self.scrollable,
                    text=f"• {c.name}{char}",
                    font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
                    text_color=TEXT_SECONDARY,
                    anchor="w",
                    wraplength=DETAIL_PANEL_WIDTH - 56,
                    justify="left",
                ).pack(fill="x", padx=16, pady=1)
            if len(work.cast) > 8:
                ctk.CTkLabel(
                    self.scrollable,
                    text=f"  + {len(work.cast) - 8} {get_ui_text(self.lang_code, 'more')}",
                    font=(FONT_FAMILY, FONT_SIZE_TINY, "bold"),
                    text_color=TEXT_MUTED,
                    anchor="w",
                ).pack(fill="x", padx=16, pady=(2, 0))

        if work.directors or work.writers:
            self._add_separator()
            self._add_section(get_ui_text(self.lang_code, "crew"))
            if work.directors:
                ctk.CTkLabel(
                    self.scrollable,
                    text=f"{get_ui_text(self.lang_code, 'director')}: {', '.join(d.name for d in work.directors)}",
                    font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
                    text_color=TEXT_SECONDARY,
                    anchor="w",
                    wraplength=DETAIL_PANEL_WIDTH - 48,
                ).pack(fill="x", padx=12, pady=1)
            if work.writers:
                ctk.CTkLabel(
                    self.scrollable,
                    text=f"{get_ui_text(self.lang_code, 'writer')}: {', '.join(w.name for w in work.writers[:3])}",
                    font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
                    text_color=TEXT_SECONDARY,
                    anchor="w",
                    wraplength=DETAIL_PANEL_WIDTH - 48,
                ).pack(fill="x", padx=12, pady=1)

        if work.studios:
            self._add_separator()
            self._add_section(get_ui_text(self.lang_code, "production"))
            ctk.CTkLabel(
                self.scrollable,
                text=", ".join(work.studios),
                font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
                text_color=TEXT_SECONDARY,
                wraplength=DETAIL_PANEL_WIDTH - 48,
                anchor="w",
            ).pack(fill="x", padx=12, pady=(0, 4))

        img_info = []
        if work.poster_urls:
            img_info.append(f"{len(work.poster_urls)} posters")
        if work.backdrop_urls:
            img_info.append(f"{len(work.backdrop_urls)} backdrops")
        if img_info:
            self._add_separator()
            self._add_section(get_ui_text(self.lang_code, "available_images"))
            ctk.CTkLabel(
                self.scrollable,
                text="  •  ".join(img_info),
                font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
                text_color=TEXT_SECONDARY,
            ).pack(padx=12, pady=(0, 8))

        self.export_btn.configure(state="normal")

        ctk.CTkFrame(self.scrollable, fg_color="transparent", height=20).pack()

    def show_loading(self, message: str = "Carregando detalhes..."):
        for widget in self.scrollable.winfo_children():
            widget.destroy()
        ctk.CTkLabel(
            self.scrollable,
            text=f"⏳ {message}",
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            text_color=TEXT_MUTED,
        ).pack(expand=True, pady=80)
        self.export_btn.configure(state="disabled")

    def _add_section(self, title: str):
        ctk.CTkLabel(
            self.scrollable,
            text=title,
            font=(FONT_FAMILY, FONT_SIZE_TINY, "bold"),
            text_color=ACCENT,
            anchor="w",
        ).pack(fill="x", padx=12, pady=(8, 4))

    def _add_separator(self):
        ctk.CTkFrame(
            self.scrollable, height=1, fg_color=BORDER_SUBTLE
        ).pack(fill="x", padx=12, pady=4)

    def _load_poster(self, poster_path: str):
        try:
            url = f"{TMDB_IMAGE_BASE_URL}w342{poster_path}"
            response = requests.get(url, timeout=15)
            response.raise_for_status()
            img = Image.open(io.BytesIO(response.content))
            img = img.resize(
                (POSTER_DETAIL_WIDTH, POSTER_DETAIL_HEIGHT),
                Image.Resampling.LANCZOS,
            )
            ctk_img = ctk.CTkImage(
                light_image=img, dark_image=img,
                size=(POSTER_DETAIL_WIDTH, POSTER_DETAIL_HEIGHT),
            )
            
            if self.winfo_exists():
                self.after(
                    0, lambda: self.poster_label.configure(image=ctk_img, text="") if self.winfo_exists() else None
                )
                self._poster_image = ctk_img
        except Exception:
            if self.winfo_exists():
                self.after(
                    0, lambda: self.poster_label.configure(text=get_ui_text(self.lang_code, "no_poster")) if self.winfo_exists() else None
                )

    def _do_export(self):
        if self._current_work:
            self.on_export(self._current_work)
