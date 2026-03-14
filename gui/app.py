import threading
import os
import customtkinter as ctk
from config import (
    BG_COLOR, BG_SECONDARY, ACCENT, TEXT_PRIMARY, TEXT_MUTED,
    BORDER_SUBTLE, FONT_FAMILY, FONT_SIZE_BODY, FONT_SIZE_SMALL,
    FONT_SIZE_TINY, WINDOW_WIDTH, WINDOW_HEIGHT, Settings, get_icon_path,
    PROJECT_NAME, get_ui_text,
)
from gui.search_panel import SearchPanel
from gui.results_panel import ResultsPanel
from gui.detail_panel import DetailPanel
from gui.export_dialog import ExportDialog
from gui.settings_dialog import SettingsDialog
from scrapers.tmdb_scraper import TMDBScraper
from scrapers.imdb_scraper import IMDBScraper
from scrapers.image_downloader import ImageDownloader
from exporters.text_exporter import TextExporter

class ScraperController:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._tmdb = None
        self._imdb = IMDBScraper()

    def get_tmdb(self) -> TMDBScraper | None:
        api_key = self.settings.get("tmdb_api_key")
        if not api_key:
            return None
        language = self.settings.get("language") or "pt-BR"
        if self._tmdb is None:
            self._tmdb = TMDBScraper(api_key, language)
        elif self._tmdb.api_key != api_key or self._tmdb.language != language:
            self._tmdb = TMDBScraper(api_key, language)
        return self._tmdb

    def enrich_with_imdb(self, work, lang_code="pt-BR", log_callback=None):
        self._imdb.enrich_work(work, lang_code=lang_code, progress_callback=log_callback)

    def download_images(self, work, output_dir, **kwargs):
        downloader = ImageDownloader(output_dir)
        return downloader.download_all_images(
            work,
            max_posters=self.settings.get("max_posters") or 5,
            max_backdrops=self.settings.get("max_backdrops") or 10,
            max_cast_photos=self.settings.get("max_cast_photos") or 20,
            **kwargs,
        )

    def export_text(self, work, output_dir, image_stats=None):
        exporter = TextExporter(output_dir)
        return exporter.export(work, image_stats)

class TutasApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.settings = Settings()
        self.lang_code = self.settings.get("language") or "pt-BR"
        self.controller = ScraperController(self.settings)
        self._current_work = None

        self.title(PROJECT_NAME)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(1000, 600)
        
        self.update_idletasks()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        x = max(0, (screen_width // 2) - (WINDOW_WIDTH // 2))
        y = max(0, (screen_height // 2) - (WINDOW_HEIGHT // 2) - 120)
        
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{x}+{y}")
        self.configure(fg_color=BG_COLOR)

        icon_path = get_icon_path()
        if icon_path:
            try:
                self.iconbitmap(icon_path)
            except Exception:
                pass

        self._build_ui()

        self.after(500, self._check_api_key)

    def _build_ui(self):
        topbar = ctk.CTkFrame(self, height=40, fg_color=BG_SECONDARY, corner_radius=0)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)

        main_frame = ctk.CTkFrame(self, fg_color=BG_COLOR, corner_radius=0)
        main_frame.pack(fill="both", expand=True)

        self.search_panel = SearchPanel(
            main_frame,
            on_search_callback=self._on_search,
            lang_code=self.lang_code,
        )
        self.search_panel.pack(side="left", fill="y")

        from config import DETAIL_PANEL_WIDTH
        self.detail_panel = DetailPanel(
            main_frame,
            on_export_callback=self._on_export,
            on_settings_callback=self._open_settings,
            on_open_folder_callback=self._open_output_folder,
            lang_code=self.lang_code,
        )
        self.detail_panel.pack(side="right", fill="y")
        self.detail_panel.configure(width=DETAIL_PANEL_WIDTH)

        self.results_panel = ResultsPanel(
            main_frame,
            on_select_callback=self._on_result_selected,
            lang_code=self.lang_code,
        )
        self.results_panel.pack(side="left", fill="both", expand=True)

        statusbar = ctk.CTkFrame(
            self, height=28, fg_color=BG_SECONDARY, corner_radius=0
        )
        statusbar.pack(fill="x")
        statusbar.pack_propagate(False)

        self.status_label = ctk.CTkLabel(
            statusbar,
            text=f"  {get_ui_text(self.lang_code, 'ready_status')}",
            font=(FONT_FAMILY, FONT_SIZE_TINY, "bold"),
            text_color=TEXT_MUTED,
        )
        self.status_label.pack(side="left", padx=4)

        self.api_status = ctk.CTkLabel(
            statusbar,
            text="",
            font=(FONT_FAMILY, FONT_SIZE_TINY, "bold"),
            text_color=TEXT_MUTED,
        )
        self.api_status.pack(side="right", padx=8)

    def _check_api_key(self):
        api_key = self.settings.get("tmdb_api_key")
        if api_key:
            self.api_status.configure(text=get_ui_text(self.lang_code, "api_configured"), text_color="#33FF77")
        else:
            self.api_status.configure(text=get_ui_text(self.lang_code, "api_not_configured"), text_color="#FFAA33")
            self._open_settings()

    def _open_settings(self):
        SettingsDialog(self, on_save_callback=self._on_settings_saved)

    def _open_output_folder(self):
        path = self.settings.get("output_dir")
        if path and os.path.exists(path):
            try:
                os.startfile(path)
            except Exception:
                pass

    def _on_settings_saved(self, settings):
        self.settings = settings
        self.controller.settings = settings
        self.controller._tmdb = None
        self._check_api_key()
        new_lang = settings.get("language")
        if new_lang != self.lang_code:
            self.lang_code = new_lang
            self._refresh_ui_language()

    def _refresh_ui_language(self):
        self.status_label.configure(text=f"  {get_ui_text(self.lang_code, 'ready_status')}")
        self._check_api_key()

        if hasattr(self, "search_panel"):
            self.search_panel.destroy()
        if hasattr(self, "results_panel"):
            self.results_panel.destroy()
        if hasattr(self, "detail_panel"):
            self.detail_panel.destroy()

        self._build_ui()

    def _on_search(self, title: str, year: str, media_type: str, language: str):
        tmdb = self.controller.get_tmdb()
        if not tmdb:
            self.search_panel.set_loading(False, get_ui_text(self.lang_code, "api_key_error"))
            return

        tmdb.language = language
        self.search_panel.set_loading(True)
        self.results_panel.show_loading()
        self.status_label.configure(text=get_ui_text(self.lang_code, "searching_query", title=title))

        def do_search():
            try:
                results = tmdb.search(title, year, media_type)
                self.after(0, lambda: self._show_results(results, title))
            except Exception as e:
                self.after(0, lambda: self._search_error(str(e)))

        threading.Thread(target=do_search, daemon=True).start()

    def _show_results(self, results: list[dict], query: str):
        self.results_panel.show_results(results)
        count = len(results)
        self.search_panel.set_loading(False, get_ui_text(self.lang_code, "results_count", count=count))
        self.status_label.configure(
            text=get_ui_text(self.lang_code, "results_for_query", count=count, query=query)
        )

    def _search_error(self, error: str):
        self.search_panel.set_loading(False, get_ui_text(self.lang_code, "search_error_status", error=error))
        self.results_panel.show_results([])
        self.status_label.configure(text=get_ui_text(self.lang_code, "search_error_general"))

    def _on_result_selected(self, result: dict):
        tmdb = self.controller.get_tmdb()
        if not tmdb:
            return

        tmdb_id = result["id"]
        media_type = result.get("media_type", "movie")

        self.detail_panel.show_loading(get_ui_text(self.lang_code, "loading_details"))
        self.status_label.configure(
            text=get_ui_text(self.lang_code, "loading_details_status", title=result.get('title', ''))
        )

        def do_load():
            try:
                work = tmdb.get_full_details(tmdb_id, media_type)
                self._current_work = work
                self.after(0, lambda: self.detail_panel.show_work(work))
                self.after(0, lambda: self.status_label.configure(
                    text=get_ui_text(self.lang_code, "work_stats_status", 
                                     title=work.display_title, 
                                     cast_count=len(work.cast), 
                                     poster_count=len(work.poster_urls))
                ))
            except Exception as e:
                self.after(0, lambda: self.detail_panel.show_loading(
                    get_ui_text(self.lang_code, "search_error_status", error=str(e))
                ))

        threading.Thread(target=do_load, daemon=True).start()

    def _on_export(self, work):
        ExportDialog(self, work, self.controller)
