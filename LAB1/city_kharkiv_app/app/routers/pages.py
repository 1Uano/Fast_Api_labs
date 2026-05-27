from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from app.services.city_service import get_city_information, get_home_highlights


router = APIRouter()


@router.get("/", response_class=HTMLResponse)
async def home_page(request: Request) -> HTMLResponse:
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "page_title": "Головна",
            "active_page": "home",
            "highlights": get_home_highlights(),
        },
    )


@router.get("/city", response_class=HTMLResponse)
async def city_page(request: Request) -> HTMLResponse:
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="city.html",
        context={
            "page_title": "Про Харків",
            "active_page": "city",
            "city": get_city_information(),
        },
    )
