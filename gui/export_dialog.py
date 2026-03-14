import os
import threading
import customtkinter as ctk
from tkinter import filedialog
from config import (
    BG_COLOR, BG_CARD, BG_INPUT, ACCENT, ACCENT_HOVER,
    TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED, BORDER_SUBTLE,
    SUCCESS_COLOR, WARNING_COLOR,
    FONT_FAMILY, FONT_SIZE_HEADING, FONT_SIZE_BODY, FONT_SIZE_SMALL,
    FONT_SIZE_TINY, Settings, get_icon_path,
    get_ui_text,
)

class ExportDialog(ctk.CTkToplevel):
    def __init__(self, parent, work, scraper_controller, **kwargs):
        super().__init__(parent, **kwargs)
        self.work = work
        self.controller = scraper_controller
        self.settings = Settings()
        self.lang_code = self.settings.get("language") or "pt-BR"

        self.title(f"{get_ui_text(self.lang_code, 'export_dialog_title')}: {work.display_title}")
        self.geometry("650x660")
        self.configure(fg_color=BG_COLOR)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        icon_path = get_icon_path()
        if icon_path:
            self.after(200, lambda: self.iconbitmap(icon_path))

        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - 650) // 2
        y = parent.winfo_y() + (parent.winfo_height() - 660) // 2
        self.geometry(f"+{x}+{y}")

        self._is_exporting = False
        self._build_ui()

    def _build_ui(self):
        ctk.CTkLabel(
            self,
            text=get_ui_text(self.lang_code, "export_dialog_title"),
            font=(FONT_FAMILY, FONT_SIZE_HEADING, "bold"),
            text_color=ACCENT,
        ).pack(anchor="w", padx=24, pady=(20, 4))

        title_text = self.work.display_title
        if len(title_text) > 80:
            title_text = title_text[:77] + "..."
        ctk.CTkLabel(
            self,
            text=title_text,
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            text_color=TEXT_PRIMARY,
        ).pack(anchor="w", padx=24, pady=(0, 16))

        ctk.CTkFrame(self, height=1, fg_color=BORDER_SUBTLE).pack(
            fill="x", padx=24, pady=(0, 16)
        )

        ctk.CTkLabel(
            self,
            text=get_ui_text(self.lang_code, "export_dest_label"),
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=24, pady=(0, 4))

        dir_frame = ctk.CTkFrame(self, fg_color="transparent")
        dir_frame.pack(fill="x", padx=24, pady=(0, 16))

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
            fg_color=BG_CARD,
            hover_color=ACCENT,
            text_color=TEXT_PRIMARY,
            corner_radius=6,
            command=self._browse_dir,
        ).pack(side="right")

        ctk.CTkLabel(
            self,
            text=get_ui_text(self.lang_code, "export_what_label"),
            font=(FONT_FAMILY, FONT_SIZE_SMALL, "bold"),
            text_color=TEXT_SECONDARY,
        ).pack(anchor="w", padx=24, pady=(0, 8))

        options_frame = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=8)
        options_frame.pack(fill="x", padx=24, pady=(0, 16))

        self.chk_info = ctk.CTkCheckBox(
            options_frame, text=get_ui_text(self.lang_code, "export_info_chk"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"), text_color=TEXT_PRIMARY,
            fg_color=ACCENT, hover_color=ACCENT_HOVER,
            border_color=BORDER_SUBTLE, checkmark_color="#FFFFFF",
        )
        self.chk_info.pack(anchor="w", padx=16, pady=(12, 4))
        self.chk_info.select()

        self.chk_posters = ctk.CTkCheckBox(
            options_frame, text=get_ui_text(self.lang_code, "export_posters_chk", count=len(self.work.poster_urls)),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"), text_color=TEXT_PRIMARY,
            fg_color=ACCENT, hover_color=ACCENT_HOVER,
            border_color=BORDER_SUBTLE, checkmark_color="#FFFFFF",
        )
        self.chk_posters.pack(anchor="w", padx=16, pady=4)
        if self.settings.get("export_posters"):
            self.chk_posters.select()

        self.chk_backdrops = ctk.CTkCheckBox(
            options_frame,
            text=get_ui_text(self.lang_code, "export_backdrops_chk", count=len(self.work.backdrop_urls)),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"), text_color=TEXT_PRIMARY,
            fg_color=ACCENT, hover_color=ACCENT_HOVER,
            border_color=BORDER_SUBTLE, checkmark_color="#FFFFFF",
        )
        self.chk_backdrops.pack(anchor="w", padx=16, pady=4)
        if self.settings.get("export_backdrops"):
            self.chk_backdrops.select()

        cast_count = sum(1 for c in self.work.cast if c.profile_path)
        self.chk_cast = ctk.CTkCheckBox(
            options_frame,
            text=get_ui_text(self.lang_code, "export_cast_chk", count=cast_count),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"), text_color=TEXT_PRIMARY,
            fg_color=ACCENT, hover_color=ACCENT_HOVER,
            border_color=BORDER_SUBTLE, checkmark_color="#FFFFFF",
        )
        self.chk_cast.pack(anchor="w", padx=16, pady=4)
        if self.settings.get("export_cast_photos"):
            self.chk_cast.select()

        self.chk_imdb = ctk.CTkCheckBox(
            options_frame,
            text=get_ui_text(self.lang_code, "export_imdb_chk"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"), text_color=TEXT_PRIMARY,
            fg_color=ACCENT, hover_color=ACCENT_HOVER,
            border_color=BORDER_SUBTLE, checkmark_color="#FFFFFF",
        )
        self.chk_imdb.pack(anchor="w", padx=16, pady=(4, 12))
        if self.settings.get("export_imdb_data"):
            self.chk_imdb.select()

        self.progress_bar = ctk.CTkProgressBar(
            self,
            fg_color=BG_CARD,
            progress_color=ACCENT,
            corner_radius=4,
            height=6,
        )
        self.progress_bar.pack(fill="x", padx=24, pady=(0, 4))
        self.progress_bar.set(0)

        self.status_label = ctk.CTkLabel(
            self,
            text="",
            font=(FONT_FAMILY, FONT_SIZE_SMALL),
            text_color=TEXT_MUTED,
        )
        self.status_label.pack(anchor="w", padx=24, pady=(0, 4))

        self.log_text = ctk.CTkTextbox(
            self,
            height=80,
            fg_color=BG_INPUT,
            text_color=TEXT_MUTED,
            font=("Consolas", FONT_SIZE_TINY),
            corner_radius=8,
            border_width=2,
            border_color=BORDER_SUBTLE,
        )
        self.log_text.pack(fill="x", padx=24, pady=(0, 12))

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=24, pady=(0, 20))

        self.cancel_btn = ctk.CTkButton(
            btn_frame,
            text=get_ui_text(self.lang_code, "cancel"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            fg_color=BG_CARD,
            hover_color=BG_INPUT,
            text_color=TEXT_SECONDARY,
            corner_radius=6,
            height=40,
            width=120,
            command=self._cancel,
        )
        self.cancel_btn.pack(side="left")

        self.export_btn = ctk.CTkButton(
            btn_frame,
            text=get_ui_text(self.lang_code, "export_start_btn"),
            font=(FONT_FAMILY, FONT_SIZE_BODY, "bold"),
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color="#FFFFFF",
            corner_radius=6,
            height=40,
            width=180,
            command=self._start_export,
        )
        self.export_btn.pack(side="right")

    def _browse_dir(self):
        directory = filedialog.askdirectory(
            title=get_ui_text(self.lang_code, "select_export_dir"),
            initialdir=self.dir_entry.get(),
        )
        if directory:
            self.dir_entry.delete(0, "end")
            self.dir_entry.insert(0, directory)

    def _log(self, message: str):
        self.after(0, lambda: self._append_log(message))

    def _append_log(self, message: str):
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")

    def _update_progress(self, value: float, status: str = ""):
        self.after(0, lambda: self.progress_bar.set(value))
        if status:
            self.after(0, lambda: self.status_label.configure(text=status))

    def _start_export(self):
        if self._is_exporting:
            return
        self._is_exporting = True
        self.export_btn.configure(state="disabled", text="⏳ ...")
        self.cancel_btn.configure(state="disabled")

        threading.Thread(target=self._run_export, daemon=True).start()

    def _run_export(self):
        try:
            output_dir = self.dir_entry.get()
            include_imdb = self.chk_imdb.get()
            include_posters = self.chk_posters.get()
            include_backdrops = self.chk_backdrops.get()
            include_cast = self.chk_cast.get()

            self._update_progress(0.05, "...")
            self._log(f"Exporting: {self.work.display_title}")
            self._log(f"Dest: {output_dir}")

            if include_imdb and self.work.imdb_id:
                self._update_progress(0.1, get_ui_text(self.lang_code, "fetching_imdb"))
                self._log(get_ui_text(self.lang_code, "fetching_imdb"))
                self.controller.enrich_with_imdb(self.work, lang_code=self.lang_code, log_callback=self._log)
                self._update_progress(0.3, "IMDb Data OK")
                self._log("✓ IMDb data obtained")

            image_stats = {"posters": 0, "backdrops": 0, "cast": 0, "logos": 0}
            if include_posters or include_backdrops or include_cast:
                self._update_progress(0.35, "Images...")
                image_stats = self.controller.download_images(
                    self.work,
                    output_dir,
                    download_posters=include_posters,
                    download_backdrops=include_backdrops,
                    download_cast=include_cast,
                    progress_callback=self._log,
                )
                self._update_progress(0.75, "Images OK")
                for k, v in image_stats.items():
                    if v > 0:
                        self._log(f"✓ {v} {k} downloaded")

            self._update_progress(0.85, get_ui_text(self.lang_code, "generating_files"))
            self._log(get_ui_text(self.lang_code, "generating_files"))
            work_dir = self.controller.export_text(
                self.work, output_dir, image_stats
            )
            self._update_progress(0.95, "Finalizing...")
            self._log(get_ui_text(self.lang_code, "saved_in", dir=work_dir))

            self._update_progress(1.0, get_ui_text(self.lang_code, "export_done"))
            self._log("═" * 40)
            self._log(get_ui_text(self.lang_code, "export_done"))

            self.after(0, lambda: self.export_btn.configure(
                text=get_ui_text(self.lang_code, "export_done"), fg_color=SUCCESS_COLOR,
            ))
            self.after(0, lambda: self.cancel_btn.configure(
                state="normal", text=get_ui_text(self.lang_code, "close_btn"),
            ))

            self.after(1000, lambda: os.startfile(work_dir) if os.path.exists(work_dir) else None)

        except Exception as e:
            err_msg = f"{get_ui_text(self.lang_code, 'export_error')} {e}"
            self._update_progress(0.0, err_msg)
            self._log(err_msg)
            self.after(0, lambda: self.export_btn.configure(
                state="normal", text=get_ui_text(self.lang_code, "retry_btn"),
                fg_color=WARNING_COLOR,
            ))
            self.after(0, lambda: self.cancel_btn.configure(state="normal"))

        self._is_exporting = False

    def _cancel(self):
        self.grab_release()
        self.destroy()
