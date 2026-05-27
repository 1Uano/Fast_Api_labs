from app.db.database import Base, SessionLocal, engine
from app.models.movie import Movie
from app.repositories.movie_repository import MovieRepository
from app.schemas.movie import MovieCreate


STARTER_MOVIES = [
    MovieCreate(
        title="Тіні забутих предків",
        director="Сергій Параджанов",
        genre="Драма",
        duration=97,
    ),
    MovieCreate(
        title="Земля",
        director="Олександр Довженко",
        genre="Поетичне кіно",
        duration=76,
    ),
    MovieCreate(
        title="Мої думки тихі",
        director="Антоніо Лукіч",
        genre="Трагікомедія",
        duration=104,
    ),
    MovieCreate(
        title="Кіборги",
        director="Ахтем Сеітаблаєв",
        genre="Воєнна драма",
        duration=112,
    ),
]


def init_db() -> None:
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        repository = MovieRepository(db)
        if repository.count() == 0:
            for movie in STARTER_MOVIES:
                repository.create(movie)
    finally:
        db.close()
