from models.work import Work

class IMDBScraper:
    def __init__(self):
        self._ia = None

    def _get_ia(self):
        if self._ia is None:
            try:
                from imdb import Cinemagoer
                self._ia = Cinemagoer()
            except ImportError:
                print("[IMDb] Cinemagoer not installed. IMDb data won't be available.")
                return None
        return self._ia

    def enrich_work(self, work: Work, lang_code: str = "pt-BR", progress_callback=None) -> Work:
        from config import get_ui_text
        ia = self._get_ia()
        if ia is None or not work.imdb_id:
            return work

        imdb_id = work.imdb_id.replace("tt", "")

        try:
            if progress_callback:
                progress_callback(get_ui_text(lang_code, "fetching_imdb"))

            movie = ia.get_movie(imdb_id)

            work.imdb_rating = movie.get("rating", 0.0)

            certs = movie.get("certificates", [])
            br_cert = ""
            for cert in certs:
                if "Brazil" in str(cert):
                    br_cert = str(cert).replace("Brazil:", "").strip()
                    break
            if not br_cert and certs:
                for cert in certs:
                    if "United States" in str(cert):
                        br_cert = str(cert).replace("United States:", "").strip()
                        break
            work.certifications = br_cert

            if progress_callback:
                progress_callback(get_ui_text(lang_code, "fetching_trivia"))
            try:
                ia.update(movie, info=["trivia"])
                trivia_list = movie.get("trivia", [])
                work.trivia = [str(t) for t in trivia_list[:30]]
            except Exception:
                pass

            if progress_callback:
                progress_callback(get_ui_text(lang_code, "fetching_goofs"))
            try:
                ia.update(movie, info=["goofs"])
                goofs_list = movie.get("goofs", [])
                work.goofs = [str(g) for g in goofs_list[:20]]
            except Exception:
                pass

            if progress_callback:
                progress_callback(get_ui_text(lang_code, "fetching_quotes"))
            try:
                ia.update(movie, info=["quotes"])
                quotes_list = movie.get("quotes", [])
                formatted_quotes = []
                for q in quotes_list[:15]:
                    if isinstance(q, (list, tuple)):
                        formatted_quotes.append(" / ".join(str(line) for line in q))
                    else:
                        formatted_quotes.append(str(q))
                work.quotes = formatted_quotes
            except Exception:
                pass

            if progress_callback:
                progress_callback(get_ui_text(lang_code, "fetching_tech"))
            try:
                ia.update(movie, info=["technical"])
                tech = {}
                for key in ["aspect ratio", "sound mix", "color info", "camera", "laboratory"]:
                    val = movie.get(key)
                    if val:
                        if isinstance(val, list):
                            tech[key] = ", ".join(str(v) for v in val)
                        else:
                            tech[key] = str(val)
                work.technical_info = tech
            except Exception:
                pass

        except Exception as e:
            print(f"[IMDb] Error enriching work {work.imdb_id}: {e}")

        return work
