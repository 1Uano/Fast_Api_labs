from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.movie import Movie
from app.schemas.movie import MovieCreate, MovieUpdate


class MovieRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def count(self) -> int:
        statement = select(func.count(Movie.id))
        return self.db.scalar(statement) or 0

    def get_all(self) -> list[Movie]:
        statement = select(Movie).order_by(Movie.id.desc())
        return list(self.db.scalars(statement).all())

    def get_by_id(self, movie_id: int) -> Movie | None:
        return self.db.get(Movie, movie_id)

    def create(self, movie_data: MovieCreate) -> Movie:
        movie = Movie(**movie_data.model_dump())
        self.db.add(movie)
        self.db.commit()
        self.db.refresh(movie)
        return movie

    def update(self, movie: Movie, movie_data: MovieUpdate) -> Movie:
        for field, value in movie_data.model_dump().items():
            setattr(movie, field, value)

        self.db.commit()
        self.db.refresh(movie)
        return movie

    def delete(self, movie: Movie) -> None:
        self.db.delete(movie)
        self.db.commit()
