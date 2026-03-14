import os
import re
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from config import TMDB_IMAGE_BASE_URL

class ImageDownloader:
    def __init__(self, base_output_dir: str):
        self.base_output_dir = base_output_dir
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "TutankhamalSearchEngine/1.0"
        })

    def download_all_images(
        self,
        work,
        max_posters: int = 5,
        max_backdrops: int = 10,
        max_cast_photos: int = 20,
        download_posters: bool = True,
        download_backdrops: bool = True,
        download_cast: bool = True,
        download_logos: bool = True,
        progress_callback=None,
    ) -> dict:
        work_dir = os.path.join(self.base_output_dir, work.slug)
        stats = {"posters": 0, "backdrops": 0, "cast": 0, "logos": 0}

        if download_posters and work.poster_urls:
            poster_dir = os.path.join(work_dir, "posters")
            os.makedirs(poster_dir, exist_ok=True)
            urls = work.poster_urls[:max_posters]
            if progress_callback:
                progress_callback(f"Baixando {len(urls)} posters...")
            stats["posters"] = self._download_batch(
                urls, poster_dir, "poster", "original", progress_callback
            )

        if download_backdrops and work.backdrop_urls:
            bd_dir = os.path.join(work_dir, "backdrops")
            os.makedirs(bd_dir, exist_ok=True)
            urls = work.backdrop_urls[:max_backdrops]
            if progress_callback:
                progress_callback(f"Baixando {len(urls)} backdrops...")
            stats["backdrops"] = self._download_batch(
                urls, bd_dir, "backdrop", "original", progress_callback
            )

        if download_cast and work.cast:
            cast_dir = os.path.join(work_dir, "cast")
            os.makedirs(cast_dir, exist_ok=True)
            cast_items = [
                (c.profile_path, self._sanitize_filename(c.name))
                for c in work.cast[:max_cast_photos]
                if c.profile_path
            ]
            if progress_callback:
                progress_callback(f"Baixando {len(cast_items)} fotos do elenco...")
            stats["cast"] = self._download_named_batch(
                cast_items, cast_dir, "h632", progress_callback
            )

        if download_logos and work.logo_urls:
            logo_dir = os.path.join(work_dir, "logos")
            os.makedirs(logo_dir, exist_ok=True)
            urls = work.logo_urls[:5]
            if progress_callback:
                progress_callback(f"Baixando {len(urls)} logos...")
            stats["logos"] = self._download_batch(
                urls, logo_dir, "logo", "w500", progress_callback
            )

        return stats

    def _download_batch(
        self,
        paths: list[str],
        output_dir: str,
        prefix: str,
        size: str,
        progress_callback=None,
    ) -> int:
        downloaded: int = 0

        def _dl(idx_path: tuple[int, str]) -> bool:
            idx, path = idx_path
            ext = os.path.splitext(path)[1] or ".jpg"
            filename = f"{prefix}_{idx + 1:02d}{ext}"
            filepath = os.path.join(output_dir, filename)
            url = f"{TMDB_IMAGE_BASE_URL}{size}{path}"
            return self._download_file(url, filepath)

        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = {pool.submit(_dl, (i, p)): i for i, p in enumerate(paths)}
            for future in as_completed(futures):
                if future.result():
                    downloaded += 1

        return downloaded

    def _download_named_batch(
        self,
        items: list[tuple[str, str]],
        output_dir: str,
        size: str,
        progress_callback=None,
    ) -> int:
        downloaded: int = 0

        def _dl(item: tuple[str, str]) -> bool:
            path, name = item
            ext = os.path.splitext(path)[1] or ".jpg"
            filename = f"{name}{ext}"
            filepath = os.path.join(output_dir, filename)
            url = f"{TMDB_IMAGE_BASE_URL}{size}{path}"
            return self._download_file(url, filepath)

        with ThreadPoolExecutor(max_workers=4) as pool:
            futures = {pool.submit(_dl, item): item for item in items}
            for future in as_completed(futures):
                if future.result():
                    downloaded += 1

        return downloaded

    def _download_file(self, url: str, filepath: str) -> bool:
        try:
            if os.path.exists(filepath):
                return True
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            with open(filepath, "wb") as f:
                f.write(response.content)
            return True
        except Exception as e:
            print(f"[Download] Failed: {url} -> {e}")
            return False

    @staticmethod
    def _sanitize_filename(name: str) -> str:
        s = name.lower().strip()
        s = re.sub(r'[^\w\s-]', '', s)
        s = re.sub(r'[\s]+', '_', s)
        return s
