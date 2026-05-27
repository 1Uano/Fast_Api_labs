from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from starlette.responses import Response

from app.core.config import settings
from app.db.database import get_db
from app.repositories.movie_repository import MovieRepository
from app.schemas.movie import MovieCreate, MovieUpdate
from app.services.movie_service import MovieService


router = APIRouter()
templates = Jinja2Templates(directory=str(settings.templates_dir))


def get_movie_service(db: Session = Depends(get_db)) -> MovieService:
    return MovieService(MovieRepository(db))


@router.get("/", response_class=HTMLResponse, name="home")
def index(
    request: Request,
    service: MovieService = Depends(get_movie_service),
) -> HTMLResponse:
    movies_count = service.count_movies()
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "request": request,
            "movies_count": movies_count,
            "page_title": "Головна",
        },
    )


@router.get("/movies", response_class=HTMLResponse, name="movies_list")
def list_movies(
    request: Request,
    service: MovieService = Depends(get_movie_service),
) -> HTMLResponse:
    movies = service.list_movies()
    return templates.TemplateResponse(
        request=request,
        name="movies/list.html",
        context={
            "request": request,
            "movies": movies,
            "page_title": "Каталог фільмів",
        },
    )


@router.get("/movies/create", response_class=HTMLResponse, name="movie_create_form")
def create_movie_form(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="movies/create.html",
        context={
            "request": request,
            "errors": {},
            "values": {},
            "page_title": "Додати фільм",
        },
    )


@router.post("/movies/create", response_class=HTMLResponse, name="movie_create")
def create_movie(
    request: Request,
    title: str = Form(""),
    director: str = Form(""),
    genre: str = Form(""),
    duration: str = Form(""),
    service: MovieService = Depends(get_movie_service),
) -> Response:
    movie_data, errors, values = service.validate_movie_form(
        schema_class=MovieCreate,
        title=title,
        director=director,
        genre=genre,
        duration=duration,
    )

    if errors:
        return templates.TemplateResponse(
            request=request,
            name="movies/create.html",
            context={
                "request": request,
                "errors": errors,
                "values": values,
                "page_title": "Додати фільм",
            },
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    created_movie = service.create_movie(movie_data)
    return RedirectResponse(
        url=request.url_for("movie_detail", movie_id=created_movie.id),
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/movies/{movie_id}", response_class=HTMLResponse, name="movie_detail")
def movie_detail(
    request: Request,
    movie_id: int,
    service: MovieService = Depends(get_movie_service),
) -> HTMLResponse:
    movie = service.get_movie(movie_id)
    return templates.TemplateResponse(
        request=request,
        name="movies/detail.html",
        context={
            "request": request,
            "movie": movie,
            "page_title": movie.title,
        },
    )


@router.get("/movies/{movie_id}/edit", response_class=HTMLResponse, name="movie_edit_form")
def edit_movie_form(
    request: Request,
    movie_id: int,
    service: MovieService = Depends(get_movie_service),
) -> HTMLResponse:
    movie = service.get_movie(movie_id)
    return templates.TemplateResponse(
        request=request,
        name="movies/edit.html",
        context={
            "request": request,
            "movie": movie,
            "errors": {},
            "values": service.movie_to_form_values(movie),
            "page_title": "Редагувати фільм",
        },
    )


@router.post("/movies/{movie_id}/edit", response_class=HTMLResponse, name="movie_edit")
def edit_movie(
    request: Request,
    movie_id: int,
    title: str = Form(""),
    director: str = Form(""),
    genre: str = Form(""),
    duration: str = Form(""),
    service: MovieService = Depends(get_movie_service),
) -> Response:
    movie = service.get_movie(movie_id)
    movie_data, errors, values = service.validate_movie_form(
        schema_class=MovieUpdate,
        title=title,
        director=director,
        genre=genre,
        duration=duration,
    )

    if errors:
        return templates.TemplateResponse(
            request=request,
            name="movies/edit.html",
            context={
                "request": request,
                "movie": movie,
                "errors": errors,
                "values": values,
                "page_title": "Редагувати фільм",
            },
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    updated_movie = service.update_movie(movie_id, movie_data)
    return RedirectResponse(
        url=request.url_for("movie_detail", movie_id=updated_movie.id),
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.post("/movies/{movie_id}/delete", name="movie_delete")
def delete_movie(
    request: Request,
    movie_id: int,
    service: MovieService = Depends(get_movie_service),
) -> RedirectResponse:
    service.delete_movie(movie_id)
    return RedirectResponse(
        url=request.url_for("movies_list"),
        status_code=status.HTTP_303_SEE_OTHER,
    )
