from dataclasses import dataclass, field

@dataclass
class CastMember:
    name: str
    character: str
    profile_path: str | None = None
    tmdb_id: int = 0
    order: int = 0

@dataclass
class CrewMember:
    name: str
    job: str
    department: str
    profile_path: str | None = None
    tmdb_id: int = 0

@dataclass
class Work:
    tmdb_id: int = 0
    imdb_id: str = ""
    media_type: str = "movie"

    title: str = ""
    original_title: str = ""
    titles_by_language: dict[str, str] = field(default_factory=dict)

    tagline: str = ""
    overview: str = ""
    overviews_by_language: dict[str, str] = field(default_factory=dict)

    release_date: str = ""
    status: str = ""
    original_language: str = ""

    genres: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    runtime: int = 0
    number_of_seasons: int = 0
    number_of_episodes: int = 0

    cast: list[CastMember] = field(default_factory=list)
    crew: list[CrewMember] = field(default_factory=list)

    studios: list[str] = field(default_factory=list)
    production_countries: list[str] = field(default_factory=list)
    spoken_languages: list[str] = field(default_factory=list)
    budget: int = 0
    revenue: int = 0

    vote_average: float = 0.0
    vote_count: int = 0
    popularity: float = 0.0

    poster_path: str | None = None
    backdrop_path: str | None = None
    poster_urls: list[str] = field(default_factory=list)
    backdrop_urls: list[str] = field(default_factory=list)
    logo_urls: list[str] = field(default_factory=list)

    collection_name: str = ""
    collection_id: int = 0

    imdb_rating: float = 0.0
    trivia: list[str] = field(default_factory=list)
    goofs: list[str] = field(default_factory=list)
    quotes: list[str] = field(default_factory=list)
    certifications: str = ""
    technical_info: dict[str, str] = field(default_factory=dict)

    @property
    def display_title(self) -> str:
        return self.title or self.original_title or "Sem título"

    @property
    def year(self) -> str:
        if self.release_date and len(self.release_date) >= 4:
            return str(self.release_date)[:4]
        return ""

    @property
    def directors(self) -> list[CrewMember]:
        return [c for c in self.crew if c.job == "Director"]

    @property
    def writers(self) -> list[CrewMember]:
        return [c for c in self.crew if c.department == "Writing"]

    @property
    def composers(self) -> list[CrewMember]:
        return [c for c in self.crew if c.job == "Original Music Composer"]

    @property
    def slug(self) -> str:
        import re
        s = self.display_title.lower()
        s = re.sub(r'[^\w\s-]', '', s)
        s = re.sub(r'[\s_]+', '-', s).strip('-')
        if self.year:
            s = f"{s}-{self.year}"
        return s

    def to_dict(self) -> dict:
        return {
            "tmdb_id": self.tmdb_id,
            "imdb_id": self.imdb_id,
            "media_type": self.media_type,
            "title": self.title,
            "original_title": self.original_title,
            "titles_by_language": self.titles_by_language,
            "tagline": self.tagline,
            "overview": self.overview,
            "overviews_by_language": self.overviews_by_language,
            "release_date": self.release_date,
            "year": self.year,
            "status": self.status,
            "original_language": self.original_language,
            "genres": self.genres,
            "keywords": self.keywords,
            "runtime": self.runtime,
            "number_of_seasons": self.number_of_seasons,
            "number_of_episodes": self.number_of_episodes,
            "cast": [
                {"name": c.name, "character": c.character, "profile_path": c.profile_path}
                for c in self.cast
            ],
            "crew": [
                {"name": c.name, "job": c.job, "department": c.department}
                for c in self.crew
            ],
            "directors": [c.name for c in self.directors],
            "writers": [c.name for c in self.writers],
            "studios": self.studios,
            "production_countries": self.production_countries,
            "spoken_languages": self.spoken_languages,
            "budget": self.budget,
            "revenue": self.revenue,
            "vote_average": self.vote_average,
            "vote_count": self.vote_count,
            "imdb_rating": self.imdb_rating,
            "poster_urls": self.poster_urls,
            "backdrop_urls": self.backdrop_urls,
            "logo_urls": self.logo_urls,
            "collection_name": self.collection_name,
            "trivia": self.trivia,
            "goofs": self.goofs,
            "quotes": self.quotes,
            "certifications": self.certifications,
            "technical_info": self.technical_info,
        }
