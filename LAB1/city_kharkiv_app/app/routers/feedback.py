from typing import Annotated

from fastapi import APIRouter, Form, Request, status
from fastapi.responses import HTMLResponse
from pydantic import ValidationError

from app.schemas.feedback import FeedbackCreate


router = APIRouter()


def _validation_messages(error: ValidationError) -> dict[str, str]:
    field_errors: dict[str, str] = {}

    for item in error.errors():
        field = str(item["loc"][0])
        error_type = item["type"]

        if field == "email":
            message = "Введіть коректну email-адресу."
        elif error_type == "string_too_short":
            message = "Поле заповнене занадто коротко."
        elif error_type == "string_too_long":
            message = "Поле містить забагато символів."
        else:
            message = "Перевірте правильність заповнення поля."

        field_errors.setdefault(field, message)

    return field_errors


@router.get("/feedback", response_class=HTMLResponse)
async def feedback_page(request: Request) -> HTMLResponse:
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="feedback.html",
        context={
            "page_title": "Зворотний зв'язок",
            "active_page": "feedback",
            "form_data": {},
            "field_errors": {},
            "is_sent": False,
        },
    )


@router.post("/feedback", response_class=HTMLResponse)
async def submit_feedback(
    request: Request,
    name: Annotated[str, Form()],
    email: Annotated[str, Form()],
    message: Annotated[str, Form()],
) -> HTMLResponse:
    form_data = {
        "name": name,
        "email": email,
        "message": message,
    }

    try:
        feedback = FeedbackCreate(**form_data)
    except ValidationError as error:
        return request.app.state.templates.TemplateResponse(
            request=request,
            name="feedback.html",
            context={
                "page_title": "Зворотний зв'язок",
                "active_page": "feedback",
                "form_data": form_data,
                "field_errors": _validation_messages(error),
                "is_sent": False,
            },
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )

    return request.app.state.templates.TemplateResponse(
        request=request,
        name="feedback.html",
        context={
            "page_title": "Повідомлення надіслано",
            "active_page": "feedback",
            "form_data": {},
            "field_errors": {},
            "is_sent": True,
            "feedback": feedback,
        },
    )
