import os
import io
import threading
import customtkinter as ctk
from PIL import Image
import requests
from config import (
    BG_COLOR, BG_CARD, BG_HOVER, ACCENT, TEXT_PRIMARY, TEXT_SECONDARY,
    TEXT_MUTED, BORDER_SUBTLE, BORDER_COLOR,
    FONT_FAMILY, FONT_SIZE_BODY, FONT_SIZE_SMALL, FONT_SIZE_HEADING,
    POSTER_THUMB_WIDTH, POSTER_THUMB_HEIGHT, TMDB_IMAGE_BASE_URL,
    get_ui_text,
)

class ResultCard(ctk.CTkFrame):
    def __init__(self, parent, result: dict, on_click, lang_code="pt-BR", **kwargs):
        super().__init__(
            parent,
            fg_color=BG_CARD,
            corner_radius=8,
            border_width=2,
            border_color=BORDER_SUBTLE,
            cursor="hand2",
            **kwargs,
        )
        self.result = result
        self.on_click = on_click
        self.lang_code = lang_code
        self._selected = False
        self._build_ui()

        self.bind("<Button-1>", self._handle_click)
        for child in self.winfo_children():
            child.bind("<Button-1>", self._handle_click)
            for grandchild in child.winfo_children():
                grandchild.bind("<Button-1>", self._handle_click)

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def _build_ui(self):
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=8, pady=8)

        self.poster_label = ctk.CTkLabel(
            content,
            text="🎬",
            width=POSTER_THUMB_WIDTH,
            height=POSTER_THUMB_HEIGHT,
            fg_color="#1A1A1A",
            corner_radius=4,
            font=(FONT_FAMILY, 24),
        )
        self.poster_label.pack(side="left", padx=(0, 10))

        info_frame = ctk.CTkFrame(content, fg_color="transparent")
        info_frame.pack(side="left", fill="both", expand=True, padx=(0, 20))

        title_text = self.result.get("title", get_ui_text(self.lang_code, "no_title"))
        if len(title_text) > 70:
            title_text = title_text[:67] + "..."
        ctk.CTkLabel(
            info_frame,
            text=title_text,
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            text_color=TEXT_PRIMARY,
            anchor="w",
        ).pack(anchor="w", pady=(0, 2))

        orig = self.result.get("original_title", "")
        if orig and orig != self.result.get("title", ""):
            if len(orig) > 65:
                orig = orig[:62] + "..."
            ctk.CTkLabel(
                info_frame,
                text=orig,
                font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
                text_color=TEXT_MUTED,
                anchor="w",
            ).pack(anchor="w", pady=(0, 2))

        year = self.result.get("year", "")
        mtype_code = self.result.get("media_type")
        mtype = get_ui_text(self.lang_code, "movie") if mtype_code == "movie" else get_ui_text(self.lang_code, "tv")
        meta = f"{year}  •  {mtype}" if year else mtype
        ctk.CTkLabel(
            info_frame,
            text=meta,
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            text_color=TEXT_SECONDARY,
            anchor="w",
        ).pack(anchor="w", pady=(0, 4))

        rating = self.result.get("vote_average", 0)
        if rating > 0:
            stars = "★" * int(rating / 2) + "☆" * (5 - int(rating / 2))
            ctk.CTkLabel(
                info_frame,
                text=f"{stars}  {rating:.1f}",
                font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
                text_color=ACCENT,
                anchor="w",
            ).pack(anchor="w", pady=(0, 2))

        overview = self.result.get("overview", "")
        if overview:
            ctk.CTkLabel(
                info_frame,
                text=overview,
                font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
                text_color=TEXT_MUTED,
                anchor="w",
                wraplength=350, 
                justify="left",
            ).pack(anchor="w", pady=(2, 0), fill="x")

        poster_path = self.result.get("poster_path")
        if poster_path:
            threading.Thread(
                target=self._load_poster,
                args=(poster_path,),
                daemon=True,
            ).start()

    def _load_poster(self, poster_path: str):
        try:
            url = f"{TMDB_IMAGE_BASE_URL}w92{poster_path}"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            img = Image.open(io.BytesIO(response.content))
            img = img.resize(
                (POSTER_THUMB_WIDTH, POSTER_THUMB_HEIGHT),
                Image.Resampling.LANCZOS,
            )
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img,
                                    size=(POSTER_THUMB_WIDTH, POSTER_THUMB_HEIGHT))
            
            if self.winfo_exists():
                self.after(0, lambda: self.poster_label.configure(image=ctk_img, text="") if self.winfo_exists() else None)
                self._poster_image = ctk_img
        except Exception:
            pass

    def _handle_click(self, event=None):
        self.on_click(self.result)

    def _on_enter(self, event=None):
        if not self._selected:
            self.configure(border_color=ACCENT)

    def _on_leave(self, event=None):
        if not self._selected:
            self.configure(border_color=BORDER_SUBTLE)

    def set_selected(self, selected: bool):
        self._selected = selected
        if selected:
            self.configure(border_color=ACCENT, border_width=2)
        else:
            self.configure(border_color=BORDER_SUBTLE, border_width=2)

class ResultsPanel(ctk.CTkFrame):
    def __init__(self, parent, on_select_callback, lang_code="pt-BR", **kwargs):
        super().__init__(parent, fg_color=BG_COLOR, corner_radius=0, **kwargs)
        self.on_select = on_select_callback
        self.lang_code = lang_code
        self._cards = []
        self._selected_card = None
        self._build_ui()

    def _build_ui(self):
        header = ctk.CTkFrame(self, fg_color="transparent", height=40)
        header.pack(fill="x", padx=16, pady=(12, 4))
        header.pack_propagate(False)

        self.results_label = ctk.CTkLabel(
            header,
            text=get_ui_text(self.lang_code, "results_header"),
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            text_color=ACCENT,
        )
        self.results_label.pack(side="left", anchor="w")

        self.count_label = ctk.CTkLabel(
            header,
            text="",
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            text_color=TEXT_MUTED,
        )
        self.count_label.pack(side="right", anchor="e")

        self.scrollable = ctk.CTkScrollableFrame(
            self,
            fg_color=BG_COLOR,
            scrollbar_button_color="#333333",
            scrollbar_button_hover_color=ACCENT,
        )
        self.scrollable.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        self.empty_label = ctk.CTkLabel(
            self.scrollable,
            text=get_ui_text(self.lang_code, "search_instruction"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            text_color=TEXT_MUTED,
            justify="center",
        )
        self.empty_label.pack(expand=True, pady=60)

    def show_results(self, results: list[dict]):
        self._cards.clear()
        self._selected_card = None
        for widget in self.scrollable.winfo_children():
            widget.destroy()

        if not results:
            self.count_label.configure(text=f"0 {get_ui_text(self.lang_code, 'results_header').lower()}")
            self.empty_label = ctk.CTkLabel(
                self.scrollable,
                text=get_ui_text(self.lang_code, "no_results"),
                font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
                text_color=TEXT_MUTED,
                justify="center",
            )
            self.empty_label.pack(expand=True, pady=60)
            return

        self.count_label.configure(text=f"{len(results)} {get_ui_text(self.lang_code, 'results_header').lower()}")

        for result in results:
            card = ResultCard(
                self.scrollable,
                result=result,
                on_click=self._on_card_click,
                lang_code=self.lang_code,
            )
            card.pack(fill="x", padx=4, pady=4)
            self._cards.append(card)

    def _on_card_click(self, result: dict):
        for card in self._cards:
            if card.result == result:
                card.set_selected(True)
                self._selected_card = card
            else:
                card.set_selected(False)
        self.on_select(result)

    def show_loading(self):
        for widget in self.scrollable.winfo_children():
            widget.destroy()
        self._cards.clear()
        self.count_label.configure(text="")
        ctk.CTkLabel(
            self.scrollable,
            text=get_ui_text(self.lang_code, "searching"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            text_color=TEXT_MUTED,
        ).pack(expand=True, pady=60)
