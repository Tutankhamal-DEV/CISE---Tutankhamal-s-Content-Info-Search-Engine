import customtkinter as ctk
from config import (
    BG_COLOR, BG_SECONDARY, BG_INPUT, ACCENT, ACCENT_HOVER,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED, BORDER_COLOR, BORDER_SUBTLE,
    FONT_FAMILY, FONT_SIZE_HEADING, FONT_SIZE_BODY, FONT_SIZE_SMALL,
    LANGUAGES, SEARCH_PANEL_WIDTH,
    PROJECT_NAME, PROJECT_URL, PROJECT_REPO, PROJECT_AUTHOR,
    get_ui_text, get_media_types,
)
import webbrowser
import os
from PIL import Image

class SearchPanel(ctk.CTkFrame):
    def __init__(self, parent, on_search_callback, lang_code="pt-BR", **kwargs):
        super().__init__(
            parent,
            width=SEARCH_PANEL_WIDTH,
            fg_color=BG_SECONDARY,
            corner_radius=0,
            border_width=1,
            border_color=BORDER_SUBTLE,
            **kwargs,
        )
        self.on_search = on_search_callback
        self.lang_code = lang_code
        self.pack_propagate(False)
        self._build_ui()

    def _build_ui(self):
        logo_frame = ctk.CTkFrame(self, fg_color="transparent")
        logo_frame.pack(fill="x", padx=16, pady=(20, 10))

        import sys
        base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        logo_path = os.path.join(base_path, "assets", "Layer 1.png")
        
        if os.path.exists(logo_path):
            try:
                img = Image.open(logo_path)
                orig_w, orig_h = img.size
                target_w = 200
                target_h = int((target_w / orig_w) * orig_h)
                
                logo_img = ctk.CTkImage(light_image=img, dark_image=img, size=(target_w, target_h))
                logo_label = ctk.CTkLabel(logo_frame, image=logo_img, text="", cursor="hand2")
                logo_label.pack(anchor="center", pady=(0, 2))
                logo_label.bind("<Button-1>", lambda e: webbrowser.open("https://tutankhamal.com"))
                
                ctk.CTkLabel(
                    logo_frame,
                    text="Content Info Search Engine",
                    font=(FONT_FAMILY, 15, "bold"),
                    text_color=TEXT_MUTED,
                    cursor="hand2"
                ).pack(anchor="center")
                
                for child in logo_frame.winfo_children():
                    if isinstance(child, ctk.CTkLabel) and child != logo_label:
                        child.bind("<Button-1>", lambda e: webbrowser.open("https://tutankhamal.com"))
            except Exception as e:
                print(f"Error loading logo: {e}")
                ctk.CTkLabel(
                    logo_frame,
                    text="Tutankhamal",
                    font=(FONT_FAMILY, 22, "bold"),
                    text_color=ACCENT,
                ).pack(anchor="w")

        ctk.CTkFrame(self, height=1, fg_color=BORDER_SUBTLE).pack(
            fill="x", padx=16, pady=(16, 16)
        )

        ctk.CTkLabel(
            self,
            text=get_ui_text(self.lang_code, "search"),
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            text_color=ACCENT,
        ).pack(anchor="w", padx=16, pady=(0, 8))

        ctk.CTkLabel(
            self,
            text=get_ui_text(self.lang_code, "title_label"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=16, pady=(0, 4))

        self.title_entry = ctk.CTkEntry(
            self,
            placeholder_text=get_ui_text(self.lang_code, "placeholder_search"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            fg_color=BG_INPUT,
            border_color=BORDER_SUBTLE,
            text_color=TEXT_PRIMARY,
            placeholder_text_color=TEXT_MUTED,
            border_width=2,
            corner_radius=8,
            height=36,
        )
        self.title_entry.pack(fill="x", padx=16, pady=(0, 12))
        self.title_entry.bind("<Return>", lambda e: self._do_search())

        ctk.CTkLabel(
            self,
            text=get_ui_text(self.lang_code, "year_label"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=16, pady=(0, 4))

        self.year_entry = ctk.CTkEntry(
            self,
            placeholder_text=get_ui_text(self.lang_code, "placeholder_year"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            fg_color=BG_INPUT,
            border_color=BORDER_SUBTLE,
            text_color=TEXT_PRIMARY,
            placeholder_text_color=TEXT_MUTED,
            border_width=2,
            corner_radius=8,
            height=36,
            width=120,
        )
        self.year_entry.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(
            self,
            text=get_ui_text(self.lang_code, "type_label"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=16, pady=(0, 4))

        self.type_var = ctk.StringVar(value=get_ui_text(self.lang_code, "all"))
        self.type_menu = ctk.CTkOptionMenu(
            self,
            values=[get_ui_text(self.lang_code, "all"), get_ui_text(self.lang_code, "movie"), get_ui_text(self.lang_code, "tv")],
            variable=self.type_var,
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
        )
        self.type_menu.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(
            self,
            text=get_ui_text(self.lang_code, "lang_metadata_label"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=16, pady=(0, 4))

        current_lang_name = "Português (BR)"
        for name, code in LANGUAGES.items():
            if code == self.lang_code:
                current_lang_name = name
                break

        self.lang_var = ctk.StringVar(value=current_lang_name)
        self.lang_menu = ctk.CTkOptionMenu(
            self,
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
        )
        self.lang_menu.pack(fill="x", padx=16, pady=(0, 20))

        self.search_btn = ctk.CTkButton(
            self,
            text=get_ui_text(self.lang_code, "search_btn"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color="#FFFFFF",
            corner_radius=8,
            height=42,
            command=self._do_search,
        )
        self.search_btn.pack(fill="x", padx=16, pady=(0, 8))

        self.loading_label = ctk.CTkLabel(
            self,
            text="",
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            text_color=TEXT_MUTED,
        )
        self.loading_label.pack(anchor="w", padx=16)

        ctk.CTkFrame(self, fg_color="transparent").pack(fill="both", expand=True)

        ctk.CTkFrame(self, height=1, fg_color=BORDER_SUBTLE).pack(
            fill="x", padx=16, pady=(0, 12)
        )
        
        notice_text = get_ui_text(self.lang_code, "footer_notice")
        ctk.CTkLabel(
            self,
            text=notice_text,
            font=(FONT_FAMILY, 9, "bold"),
            text_color=TEXT_MUTED,
            justify="left"
        ).pack(anchor="w", padx=16, pady=(0, 8))

        repo_btn = ctk.CTkLabel(
            self,
            text=get_ui_text(self.lang_code, "visit_author"),
            font=(FONT_FAMILY, 10, "bold"),
            text_color=ACCENT,
            cursor="hand2"
        )
        repo_btn.pack(anchor="w", padx=16, pady=(0, 16))
        repo_btn.bind("<Button-1>", lambda e: webbrowser.open("https://tutankhamal.com"))

    def _do_search(self):
        title = self.title_entry.get().strip()
        if not title:
            return
        year = self.year_entry.get().strip()
        
        type_val = self.type_var.get()
        if type_val == get_ui_text(self.lang_code, "movie"):
            media_type = "movie"
        elif type_val == get_ui_text(self.lang_code, "tv"):
            media_type = "tv"
        else:
            media_type = "multi"
            
        language = LANGUAGES.get(self.lang_var.get(), "pt-BR")
        self.on_search(title, year, media_type, language)

    def set_loading(self, is_loading: bool, message: str = ""):
        if is_loading:
            self.search_btn.configure(state="disabled", text=f"⏳ {get_ui_text(self.lang_code, 'searching')}")
            self.loading_label.configure(text=message or get_ui_text(self.lang_code, "searching"))
        else:
            self.search_btn.configure(state="normal", text=get_ui_text(self.lang_code, "search_btn"))
            self.loading_label.configure(text=message)
