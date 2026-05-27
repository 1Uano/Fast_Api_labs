from typing import TypeAlias, TypeVar

from fastapi import HTTPException, status
from pydantic import ValidationError

from app.models.movie import Movie
from app.repositories.movie_repository import MovieRepository
from app.schemas.movie import MovieCreate, MovieUpdate


MovieSchema = TypeVar("MovieSchema", MovieCreate, MovieUpdate)
FormValues: TypeAlias = dict[str, str]
FormErrors: TypeAlias = dict[str, str]


class MovieService:
    def __init__(self, repository: MovieRepository) -> None:
        self.repository = repository

    def count_movies(self) -> int:
        return self.repository.count()

    def list_movies(self) -> list[Movie]:
        return self.repository.get_all()

    def get_movie(self, movie_id: int) -> Movie:
        movie = self.repository.get_by_id(movie_id)
        if movie is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Фільм не знайдено.",
            )
        return movie

    def create_movie(self, movie_data: MovieCreate) -> Movie:
        return self.repository.create(movie_data)

    def update_movie(self, movie_id: int, movie_data: MovieUpdate) -> Movie:
        movie = self.get_movie(movie_id)
        return self.repository.update(movie, movie_data)

    def delete_movie(self, movie_id: int) -> None:
        movie = self.get_movie(movie_id)
        self.repository.delete(movie)

    def validate_movie_form(
        self,
        schema_class: type[MovieSchema],
        title: str,
        director: str,
        genre: str,
        duration: str,
    ) -> tuple[MovieSchema | None, FormErrors, FormValues]:
        values: FormValues = {
            "title": title.strip(),
            "director": director.strip(),
            "genre": genre.strip(),
            "duration": duration.strip(),
        }
        errors: FormErrors = {}

        if not values["title"]:
            errors["title"] = "Вкажіть назву фільму."
        if not values["director"]:
            errors["director"] = "Вкажіть режисера фільму."
        if not values["genre"]:
            errors["genre"] = "Вкажіть жанр фільму."

        try:
            parsed_duration = int(values["duration"])
        except ValueError:
            errors["duration"] = "Тривалість має бути цілим додатним числом."
        else:
            if parsed_duration <= 0:
                errors["duration"] = "Тривалість має бути більшою за 0 хвилин."
            elif parsed_duration > 600:
                errors["duration"] = "Тривалість не може перевищувати 600 хвилин."

        if errors:
            return None, errors, values

        try:
            movie_data = schema_class(
                title=values["title"],
                director=values["director"],
                genre=values["genre"],
                duration=parsed_duration,
            )
        except ValidationError:
            return None, {"form": "Перевірте правильність заповнення форми."}, values

        return movie_data, {}, values

    @staticmethod
    def movie_to_form_values(movie: Movie) -> FormValues:
        return {
            "title": movie.title,
            "director": movie.director,
            "genre": movie.genre,
            "duration": str(movie.duration),
        }
