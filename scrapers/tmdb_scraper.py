import tmdbsimple as tmdb
from models.work import Work, CastMember, CrewMember
from config import TMDB_IMAGE_BASE_URL

class TMDBScraper:
    def __init__(self, api_key: str, language: str = "pt-BR"):
        self.api_key = api_key
        self.language = language
        tmdb.API_KEY = api_key

    def search(self, query: str, year: str = "", media_type: str = "multi") -> list[dict]:
        results = []
        try:
            if media_type == "movie":
                search = tmdb.Search()
                kwargs = {"query": query, "language": self.language}
                if year:
                    kwargs["year"] = year
                search.movie(**kwargs)
                for r in search.results:
                    results.append({
                        "id": r["id"],
                        "title": r.get("title", r.get("original_title", "")),
                        "original_title": r.get("original_title", ""),
                        "year": (r.get("release_date") or "")[:4],
                        "poster_path": r.get("poster_path"),
                        "media_type": "movie",
                        "overview": r.get("overview", ""),
                        "vote_average": r.get("vote_average", 0),
                    })
            elif media_type == "tv":
                search = tmdb.Search()
                kwargs = {"query": query, "language": self.language}
                if year:
                    kwargs["first_air_date_year"] = year
                search.tv(**kwargs)
                for r in search.results:
                    results.append({
                        "id": r["id"],
                        "title": r.get("name", r.get("original_name", "")),
                        "original_title": r.get("original_name", ""),
                        "year": (r.get("first_air_date") or "")[:4],
                        "poster_path": r.get("poster_path"),
                        "media_type": "tv",
                        "overview": r.get("overview", ""),
                        "vote_average": r.get("vote_average", 0),
                    })
            else:
                search = tmdb.Search()
                search.multi(query=query, language=self.language)
                for r in search.results:
                    mt = r.get("media_type", "movie")
                    if mt not in ("movie", "tv"):
                        continue
                    title = r.get("title") or r.get("name") or r.get("original_title") or ""
                    orig = r.get("original_title") or r.get("original_name") or ""
                    date = r.get("release_date") or r.get("first_air_date") or ""
                    results.append({
                        "id": r["id"],
                        "title": title,
                        "original_title": orig,
                        "year": date[:4] if date else "",
                        "poster_path": r.get("poster_path"),
                        "media_type": mt,
                        "overview": r.get("overview", ""),
                        "vote_average": r.get("vote_average", 0),
                    })
        except Exception as e:
            print(f"[TMDB] Search error: {e}")
        return results

    def get_poster_url(self, poster_path: str | None, size: str = "w342") -> str:
        if not poster_path:
            return ""
        return f"{TMDB_IMAGE_BASE_URL}{size}{poster_path}"

    def get_full_details(self, tmdb_id: int, media_type: str = "movie") -> Work:
        work = Work(tmdb_id=tmdb_id, media_type=media_type)
        try:
            if media_type == "movie":
                self._fetch_movie_details(work)
            else:
                self._fetch_tv_details(work)
            self._fetch_alternative_titles(work)
            self._fetch_translations(work)
            self._fetch_images(work)
            self._fetch_keywords(work)
        except Exception as e:
            print(f"[TMDB] Error fetching details for {tmdb_id}: {e}")
        return work

    def _fetch_movie_details(self, work: Work):
        movie = tmdb.Movies(work.tmdb_id)
        info = movie.info(language=self.language, append_to_response="credits")
        work.title = info.get("title", "")
        work.original_title = info.get("original_title", "")
        work.tagline = info.get("tagline", "")
        work.overview = info.get("overview", "")
        work.release_date = info.get("release_date", "")
        work.status = info.get("status", "")
        work.original_language = info.get("original_language", "")
        work.runtime = info.get("runtime") or 0
        work.budget = info.get("budget") or 0
        work.revenue = info.get("revenue") or 0
        work.vote_average = info.get("vote_average", 0)
        work.vote_count = info.get("vote_count", 0)
        work.popularity = info.get("popularity", 0)
        work.poster_path = info.get("poster_path")
        work.backdrop_path = info.get("backdrop_path")
        work.imdb_id = info.get("imdb_id", "")
        work.genres = [g["name"] for g in info.get("genres", [])]
        work.studios = [s["name"] for s in info.get("production_companies", [])]
        work.production_countries = [
            c.get("name", c.get("iso_3166_1", ""))
            for c in info.get("production_countries", [])
        ]
        work.spoken_languages = [
            l.get("name", l.get("english_name", ""))
            for l in info.get("spoken_languages", [])
        ]
        collection = info.get("belongs_to_collection")
        if collection:
            work.collection_name = collection.get("name", "")
            work.collection_id = collection.get("id", 0)
        credits_data = info.get("credits", {})
        self._parse_credits(work, credits_data)

    def _fetch_tv_details(self, work: Work):
        tv = tmdb.TV(work.tmdb_id)
        info = tv.info(language=self.language, append_to_response="credits")
        work.title = info.get("name", "")
        work.original_title = info.get("original_name", "")
        work.tagline = info.get("tagline", "")
        work.overview = info.get("overview", "")
        work.release_date = info.get("first_air_date", "")
        work.status = info.get("status", "")
        work.original_language = info.get("original_language", "")
        work.number_of_seasons = info.get("number_of_seasons", 0)
        work.number_of_episodes = info.get("number_of_episodes", 0)
        work.vote_average = info.get("vote_average", 0)
        work.vote_count = info.get("vote_count", 0)
        work.popularity = info.get("popularity", 0)
        work.poster_path = info.get("poster_path")
        work.backdrop_path = info.get("backdrop_path")
        runtimes = info.get("episode_run_time", [])
        if runtimes:
            work.runtime = runtimes[0]
        work.genres = [g["name"] for g in info.get("genres", [])]
        networks = [n["name"] for n in info.get("networks", [])]
        companies = [s["name"] for s in info.get("production_companies", [])]
        work.studios = networks + companies
        work.production_countries = [
            c.get("name", c.get("iso_3166_1", ""))
            for c in info.get("production_countries", [])
        ]
        work.spoken_languages = [
            l.get("name", l.get("english_name", ""))
            for l in info.get("spoken_languages", [])
        ]
        try:
            ext = tv.external_ids()
            work.imdb_id = ext.get("imdb_id", "")
        except Exception:
            pass
        credits_data = info.get("credits", {})
        self._parse_credits(work, credits_data)

    def _parse_credits(self, work: Work, credits_data: dict):
        for c in credits_data.get("cast", []):
            work.cast.append(CastMember(
                name=c.get("name", ""),
                character=c.get("character", ""),
                profile_path=c.get("profile_path"),
                tmdb_id=c.get("id", 0),
                order=c.get("order", 999),
            ))
        for c in credits_data.get("crew", []):
            work.crew.append(CrewMember(
                name=c.get("name", ""),
                job=c.get("job", ""),
                department=c.get("department", ""),
                profile_path=c.get("profile_path"),
                tmdb_id=c.get("id", 0),
            ))

    def _fetch_alternative_titles(self, work: Work):
        try:
            if work.media_type == "movie":
                m = tmdb.Movies(work.tmdb_id)
                data = m.alternative_titles()
                for t in data.get("titles", []):
                    lang = t.get("iso_3166_1", "")
                    title = t.get("title", "")
                    if lang and title:
                        work.titles_by_language[lang] = title
            else:
                tv = tmdb.TV(work.tmdb_id)
                data = tv.alternative_titles()
                for t in data.get("results", []):
                    lang = t.get("iso_3166_1", "")
                    title = t.get("title", "")
                    if lang and title:
                        work.titles_by_language[lang] = title
        except Exception as e:
            print(f"[TMDB] Alt titles error: {e}")

    def _fetch_translations(self, work: Work):
        try:
            if work.media_type == "movie":
                m = tmdb.Movies(work.tmdb_id)
                data = m.translations()
            else:
                tv = tmdb.TV(work.tmdb_id)
                data = tv.translations()
            for t in data.get("translations", []):
                lang_code = t.get("iso_639_1", "") + "-" + t.get("iso_3166_1", "")
                td = t.get("data", {})
                overview = td.get("overview", "")
                title = td.get("title") or td.get("name", "")
                if overview:
                    work.overviews_by_language[lang_code] = overview
                if title and t.get("iso_3166_1"):
                    key = t["iso_3166_1"]
                    if key not in work.titles_by_language:
                        work.titles_by_language[key] = title
        except Exception as e:
            print(f"[TMDB] Translations error: {e}")

    def _fetch_images(self, work: Work):
        try:
            if work.media_type == "movie":
                m = tmdb.Movies(work.tmdb_id)
                images = m.images()
            else:
                tv = tmdb.TV(work.tmdb_id)
                images = tv.images()
            for img in images.get("posters", []):
                path = img.get("file_path")
                if path:
                    work.poster_urls.append(path)
            for img in images.get("backdrops", []):
                path = img.get("file_path")
                if path:
                    work.backdrop_urls.append(path)
            for img in images.get("logos", []):
                path = img.get("file_path")
                if path:
                    work.logo_urls.append(path)
        except Exception as e:
            print(f"[TMDB] Images error: {e}")

    def _fetch_keywords(self, work: Work):
        try:
            if work.media_type == "movie":
                m = tmdb.Movies(work.tmdb_id)
                data = m.keywords()
                work.keywords = [k["name"] for k in data.get("keywords", [])]
            else:
                tv = tmdb.TV(work.tmdb_id)
                data = tv.keywords()
                work.keywords = [k["name"] for k in data.get("results", [])]
        except Exception as e:
            print(f"[TMDB] Keywords error: {e}")
