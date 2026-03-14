import os
import json
from datetime import datetime
from models.work import Work

class TextExporter:
    def __init__(self, output_dir: str):
        self.output_dir = output_dir

    def export(self, work: Work, image_stats: dict | None = None) -> str:
        work_dir = os.path.join(self.output_dir, work.slug)
        os.makedirs(work_dir, exist_ok=True)

        txt_path = os.path.join(work_dir, f"{work.slug}_info.txt")
        self._write_txt(work, txt_path, image_stats)

        json_path = os.path.join(work_dir, f"{work.slug}_info.json")
        self._write_json(work, json_path)

        return work_dir

    def _write_txt(self, work: Work, filepath: str, image_stats: dict | None = None):
        sep = "═" * 56
        lines: list[str] = []

        def section(title):
            lines.append("")
            lines.append(f"▸ {title}")

        def field(label, value, indent=2):
            if value:
                pad = " " * indent
                label_padded = f"{label}:".ljust(20)
                lines.append(f"{pad}{label_padded}{value}")

        def multiline(text, indent=2):
            if text:
                pad = " " * indent
                words = text.split()
                current_line = pad
                for word in words:
                    if len(current_line) + len(word) + 1 > 78:
                        lines.append(current_line)
                        current_line = pad + word
                    else:
                        if current_line.strip():
                            current_line += " " + word
                        else:
                            current_line = pad + word
                if current_line.strip():
                    lines.append(current_line)

        lines.append(sep)
        lines.append(f"  {work.display_title.upper()}")
        lines.append("  Informações Completas da Obra")
        lines.append(sep)

        section("INFORMAÇÕES GERAIS")
        field("Título Original", work.original_title)
        field("Título", work.title)
        if work.titles_by_language:
            for i, (lang, title) in enumerate(work.titles_by_language.items()):
                if i >= 10: break
                field(f"Título ({lang})", title)
        media_label = "Filme" if work.media_type == "movie" else "Série"
        field("Tipo", media_label)
        field("Ano", work.year)
        field("Data de Lançamento", work.release_date)
        if work.runtime:
            field("Duração", f"{work.runtime} min")
        field("Gêneros", ", ".join(work.genres))
        field("Classificação", work.certifications)
        field("Status", work.status)
        field("Idioma Original", work.original_language)
        if work.tagline:
            field("Tagline", f'"{work.tagline}"')
        if work.number_of_seasons:
            field("Temporadas", str(work.number_of_seasons))
            field("Episódios", str(work.number_of_episodes))

        section("SINOPSE")
        multiline(work.overview)
        if work.overviews_by_language:
            for i, (lang, overview) in enumerate(work.overviews_by_language.items()):
                if i >= 3: break
                if overview != work.overview:
                    lines.append("")
                    lines.append(f"  Sinopse ({lang}):")
                    multiline(overview)

        if work.cast:
            section("ELENCO COMPLETO")
            for i, c in enumerate(work.cast, 1):
                char = f" {'.' * (30 - len(c.name))} {c.character}" if c.character else ""
                lines.append(f"  {i:3d}. {c.name}{char}")

        if work.crew:
            section("EQUIPE TÉCNICA")
            if work.directors:
                field("Diretor(es)", ", ".join(d.name for d in work.directors))
            if work.writers:
                field("Roteiro", ", ".join(w.name for w in work.writers))
            if work.composers:
                field("Música", ", ".join(c.name for c in work.composers))

            departments = {}
            for c in work.crew:
                if c.job not in ("Director", "Original Music Composer") and c.department != "Writing":
                    dept = c.department or "Outros"
                    if dept not in departments:
                        departments[dept] = []
                    departments[dept].append(f"{c.name} ({c.job})")
            for dept, people in sorted(departments.items()):
                lines.append(f"  [{dept}]")
                for p in people[:10]:
                    lines.append(f"    • {p}")

        section("PRODUÇÃO")
        if work.studios:
            field("Estúdios", ", ".join(work.studios))
        if work.production_countries:
            field("Países", ", ".join(work.production_countries))
        if work.spoken_languages:
            field("Idiomas", ", ".join(work.spoken_languages))
        if work.budget:
            field("Orçamento", f"${work.budget:,.0f}")
        if work.revenue:
            field("Receita", f"${work.revenue:,.0f}")
        if work.collection_name:
            field("Coleção", work.collection_name)

        section("AVALIAÇÕES")
        if work.vote_average:
            field("TMDB", f"{work.vote_average}/10 ({work.vote_count:,} votos)")
        if work.imdb_rating:
            field("IMDb", f"{work.imdb_rating}/10")

        if work.keywords:
            section("PALAVRAS-CHAVE")
            lines.append(f"  {', '.join(work.keywords)}")

        if work.trivia:
            section("CURIOSIDADES")
            for i, t in enumerate(work.trivia, 1):
                lines.append(f"  {i}. {t[:200]}")

        if work.goofs:
            section("ERROS DE PRODUÇÃO")
            for i, g in enumerate(work.goofs, 1):
                lines.append(f"  {i}. {g[:200]}")

        if work.quotes:
            section("FRASES MARCANTES")
            for i, q in enumerate(work.quotes, 1):
                lines.append(f"  {i}. {q[:200]}")

        if work.technical_info:
            section("INFORMAÇÕES TÉCNICAS")
            for key, val in work.technical_info.items():
                field(key.title(), val)

        if image_stats:
            section("IMAGENS BAIXADAS")
            for category, count in image_stats.items():
                field(category.capitalize(), f"{count} arquivo(s)")

        section("IDENTIFICADORES")
        field("TMDB ID", str(work.tmdb_id))
        field("IMDb ID", work.imdb_id)

        lines.append("")
        lines.append(sep)
        lines.append("  Developed by Tutankhamal DEV")
        lines.append(f"  Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(sep)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

    def _write_json(self, work: Work, filepath: str):
        data = work.to_dict()
        data["_meta"] = {
            "generator": "CISE — Content Info Search Engine",
            "author": "Tutankhamal DEV",
            "generated_at": datetime.now().isoformat(),
            "version": "1.0",
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
