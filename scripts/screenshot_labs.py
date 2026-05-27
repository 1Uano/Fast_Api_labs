from __future__ import annotations

import argparse
import os
import socket
import sqlite3
import subprocess
import sys
import time
import urllib.error
import urllib.request
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from playwright.sync_api import Page, sync_playwright


ROOT = Path(__file__).resolve().parents[1]
SCREENSHOTS_DIR = ROOT / "screenshots"
HOST = "127.0.0.1"
VIEWPORT = {"width": 1440, "height": 1000}


@dataclass(frozen=True)
class Lab:
    id: str
    title: str
    path: Path
    preferred_port: int
    framework: str
    dependencies: str
    frontend: str
    default_run: str
    server_kind: str = "uvicorn"


@dataclass
class LabResult:
    lab: Lab
    port: int
    screenshots: list[str] = field(default_factory=list)
    failures: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)


LABS = [
    Lab(
        id="lab1",
        title="LAB1 / city_kharkiv_app",
        path=ROOT / "LAB1" / "city_kharkiv_app",
        preferred_port=8101,
        framework="FastAPI, Jinja2Templates, StaticFiles",
        dependencies="fastapi, uvicorn[standard], jinja2, python-multipart, email-validator",
        frontend="HTML/Jinja frontend + FastAPI backend; отдельной frontend-сборки нет",
        default_run="uvicorn app.main:app --reload",
    ),
    Lab(
        id="lab2",
        title="LAB2 / kharkiv_auth_app",
        path=ROOT / "LAB2" / "kharkiv_auth_app",
        preferred_port=8102,
        framework="FastAPI, Jinja2Templates, SessionMiddleware, SQLite",
        dependencies="fastapi, uvicorn[standard], jinja2, python-multipart, pydantic, itsdangerous",
        frontend="HTML/Jinja frontend с формами авторизации; SQLite backend",
        default_run="uvicorn app.main:app --reload",
    ),
    Lab(
        id="lab3",
        title="LAB3 / movie_crud_app",
        path=ROOT / "LAB3" / "movie_crud_app",
        preferred_port=8103,
        framework="FastAPI, Jinja2Templates, SQLAlchemy, SQLite",
        dependencies="fastapi, uvicorn[standard], sqlalchemy, jinja2, pydantic, python-multipart",
        frontend="HTML/Jinja CRUD frontend; SQLite backend",
        default_run="uvicorn app.main:app --reload",
    ),
    Lab(
        id="lab4",
        title="LAB4 / ip_geo_service",
        path=ROOT / "LAB4" / "ip_geo_service",
        preferred_port=8104,
        framework="FastAPI, Jinja2Templates, JWT auth, MongoDB repository layer",
        dependencies=(
            "fastapi, uvicorn[standard], jinja2, python-multipart, pydantic, "
            "pydantic-settings, email-validator, motor, httpx, PyJWT, bcrypt"
        ),
        frontend="HTML/Jinja frontend + защищенный REST API; в обычном запуске нужен MongoDB",
        default_run="uvicorn app.main:app --reload",
        server_kind="lab4_fake",
    ),
]


def serve_lab4(port: int) -> None:
    lab_path = ROOT / "LAB4" / "ip_geo_service"
    sys.path.insert(0, str(lab_path))

    from bson import ObjectId
    from pymongo.errors import DuplicateKeyError
    import uvicorn

    class InsertOneResult:
        def __init__(self, inserted_id: ObjectId) -> None:
            self.inserted_id = inserted_id

    class InMemoryCursor:
        def __init__(self, documents: list[dict[str, Any]]) -> None:
            self.documents = documents

        def sort(self, field: str, direction: int) -> "InMemoryCursor":
            self.documents.sort(key=lambda document: document.get(field), reverse=direction < 0)
            return self

        def limit(self, value: int) -> "InMemoryCursor":
            self.documents = self.documents[:value]
            return self

        async def to_list(self, length: int | None = None) -> list[dict[str, Any]]:
            if length is None:
                return deepcopy(self.documents)
            return deepcopy(self.documents[:length])

    class InMemoryCollection:
        def __init__(self, name: str) -> None:
            self.name = name
            self.documents: list[dict[str, Any]] = []

        async def create_index(self, *args: Any, **kwargs: Any) -> None:
            return None

        async def insert_one(self, document: dict[str, Any]) -> InsertOneResult:
            stored_document = deepcopy(document)
            stored_document.setdefault("_id", ObjectId())

            if self.name == "users":
                for existing in self.documents:
                    same_username = existing.get("username") == stored_document.get("username")
                    same_email = existing.get("email") == stored_document.get("email")
                    if same_username or same_email:
                        raise DuplicateKeyError("duplicate user")

            self.documents.append(stored_document)
            return InsertOneResult(stored_document["_id"])

        async def find_one(self, query: dict[str, Any]) -> dict[str, Any] | None:
            for document in self.documents:
                if self._matches(document, query):
                    return deepcopy(document)
            return None

        def find(self, query: dict[str, Any]) -> InMemoryCursor:
            return InMemoryCursor(
                [deepcopy(document) for document in self.documents if self._matches(document, query)]
            )

        def _matches(self, document: dict[str, Any], query: dict[str, Any]) -> bool:
            for key, value in query.items():
                if key == "$or":
                    return any(self._matches(document, item) for item in value)
                if document.get(key) != value:
                    return False
            return True

    class InMemoryDatabase:
        def __init__(self) -> None:
            self.collections = {
                "users": InMemoryCollection("users"),
                "geo_requests": InMemoryCollection("geo_requests"),
            }

        def __getitem__(self, name: str) -> InMemoryCollection:
            if name not in self.collections:
                self.collections[name] = InMemoryCollection(name)
            return self.collections[name]

    fake_database = InMemoryDatabase()

    import app.db.mongodb as mongodb

    async def fake_connect_to_mongo() -> None:
        mongodb.database = fake_database

    async def fake_close_mongo_connection() -> None:
        mongodb.database = None

    def fake_get_database() -> InMemoryDatabase:
        return fake_database

    mongodb.connect_to_mongo = fake_connect_to_mongo
    mongodb.close_mongo_connection = fake_close_mongo_connection
    mongodb.get_database = fake_get_database

    from app.services.geo_service import GeoService

    async def fake_fetch_geo_data(self: GeoService, ip_address: str) -> dict[str, Any]:
        return {
            "status": "success",
            "query": ip_address,
            "country": "United States",
            "countryCode": "US",
            "region": "CA",
            "regionName": "California",
            "city": "Mountain View",
            "zip": "94043",
            "lat": 37.386,
            "lon": -122.0838,
            "timezone": "America/Los_Angeles",
            "isp": "Google LLC",
            "org": "Google Public DNS",
            "as": "AS15169 Google LLC",
        }

    GeoService._fetch_geo_data = fake_fetch_geo_data

    from app.main import app

    uvicorn.run(app, host=HOST, port=port, log_level="warning")


def find_free_port(preferred_port: int) -> int:
    for port in range(preferred_port, preferred_port + 100):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind((HOST, port))
            except OSError:
                continue
            return port
    raise RuntimeError(f"No free port found near {preferred_port}")


def wait_for_server(base_url: str, process: subprocess.Popen[Any], timeout: float = 45.0) -> None:
    deadline = time.monotonic() + timeout
    last_error: str | None = None
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"Server exited before startup with code {process.returncode}")
        try:
            with urllib.request.urlopen(base_url + "/", timeout=2) as response:
                if response.status < 500:
                    return
        except (OSError, urllib.error.URLError) as exc:
            last_error = str(exc)
        time.sleep(0.5)
    raise TimeoutError(f"Server did not respond at {base_url}: {last_error}")


def start_server(lab: Lab, port: int) -> subprocess.Popen[Any]:
    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONPATH"] = str(lab.path) + os.pathsep + env.get("PYTHONPATH", "")

    if lab.server_kind == "lab4_fake":
        command = [sys.executable, str(Path(__file__).resolve()), "--serve-lab4", "--port", str(port)]
        cwd = ROOT
    else:
        command = [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            HOST,
            "--port",
            str(port),
            "--log-level",
            "warning",
        ]
        cwd = lab.path

    return subprocess.Popen(
        command,
        cwd=str(cwd),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.STDOUT,
    )


def stop_server(process: subprocess.Popen[Any]) -> None:
    if process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=8)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=8)


def prepare_output_dirs() -> None:
    SCREENSHOTS_DIR.mkdir(exist_ok=True)
    for lab in LABS:
        lab_dir = SCREENSHOTS_DIR / lab.id
        lab_dir.mkdir(parents=True, exist_ok=True)
        for png in lab_dir.glob("*.png"):
            png.unlink()


def cleanup_generated_test_data(lab: Lab) -> None:
    if lab.id == "lab2":
        db_path = lab.path / "kharkiv_auth.sqlite3"
        if not db_path.exists():
            return
        try:
            with sqlite3.connect(db_path) as connection:
                connection.execute(
                    """
                    DELETE FROM users
                    WHERE role = 'user'
                      AND username LIKE 'screenuser%'
                      AND email LIKE 'screenuser%@example.com'
                    """
                )
                connection.commit()
        except sqlite3.Error:
            return

    if lab.id == "lab3":
        db_path = lab.path / "movies.sqlite3"
        if not db_path.exists():
            return
        try:
            with sqlite3.connect(db_path) as connection:
                connection.execute("DELETE FROM movies WHERE title LIKE 'Screenshot Movie %'")
                connection.commit()
        except sqlite3.Error:
            return


def wait_for_page(page: Page) -> None:
    try:
        page.wait_for_load_state("networkidle", timeout=8000)
    except Exception:
        pass
    page.wait_for_timeout(500)


def capture_path(page: Page, base_url: str, route: str, output_path: Path) -> None:
    response = page.goto(base_url + route, wait_until="domcontentloaded", timeout=45000)
    wait_for_page(page)
    if response is not None and response.status >= 400:
        raise RuntimeError(f"{route} returned HTTP {response.status}")
    page.screenshot(path=str(output_path), full_page=True)


def capture_current(page: Page, output_path: Path) -> None:
    wait_for_page(page)
    page.screenshot(path=str(output_path), full_page=True)


def record_capture(
    result: LabResult,
    page: Page,
    name: str,
    action: Callable[[], None],
) -> None:
    output_path = SCREENSHOTS_DIR / result.lab.id / name
    try:
        action()
        result.screenshots.append(name)
        print(f"{result.lab.id}: saved {name}")
    except Exception as exc:
        result.failures.append(f"{name}: {exc}")
        print(f"{result.lab.id}: failed {name}: {exc}")


def screenshot_lab1(result: LabResult, page: Page, base_url: str) -> None:
    routes = [
        ("home.png", "/"),
        ("city.png", "/city"),
        ("feedback_form.png", "/feedback"),
        ("api_docs.png", "/docs"),
        ("redoc.png", "/redoc"),
    ]
    for filename, route in routes:
        record_capture(
            result,
            page,
            filename,
            lambda route=route, filename=filename: capture_path(
                page, base_url, route, SCREENSHOTS_DIR / result.lab.id / filename
            ),
        )

    def submit_feedback() -> None:
        page.goto(base_url + "/feedback", wait_until="domcontentloaded", timeout=45000)
        page.locator('input[name="name"]').fill("Screenshot User")
        page.locator('input[name="email"]').fill("screenshot.user@example.com")
        page.locator('textarea[name="message"]').fill("Test feedback created by screenshot_labs.py.")
        page.locator('button[type="submit"]').click()
        capture_current(page, SCREENSHOTS_DIR / result.lab.id / "feedback_success.png")

    record_capture(result, page, "feedback_success.png", submit_feedback)


def screenshot_lab2(result: LabResult, page: Page, base_url: str) -> None:
    routes = [
        ("home.png", "/"),
        ("city.png", "/city"),
        ("login.png", "/login"),
        ("register.png", "/register"),
        ("api_docs.png", "/docs"),
        ("redoc.png", "/redoc"),
    ]
    for filename, route in routes:
        record_capture(
            result,
            page,
            filename,
            lambda route=route, filename=filename: capture_path(
                page, base_url, route, SCREENSHOTS_DIR / result.lab.id / filename
            ),
        )

    suffix = datetime.now().strftime("%Y%m%d%H%M%S")
    username = f"screenuser{suffix}"
    password = "screenpass123"

    def register_user() -> None:
        page.goto(base_url + "/register", wait_until="domcontentloaded", timeout=45000)
        page.locator('input[name="username"]').fill(username)
        page.locator('input[name="email"]').fill(f"{username}@example.com")
        page.locator('input[name="password"]').fill(password)
        page.locator('button[type="submit"]').click()
        page.wait_for_url("**/login?registered=1", timeout=10000)
        capture_current(page, SCREENSHOTS_DIR / result.lab.id / "login_registered.png")

    record_capture(result, page, "login_registered.png", register_user)

    def user_profile() -> None:
        page.locator('input[name="username"]').fill(username)
        page.locator('input[name="password"]').fill(password)
        page.locator('button[type="submit"]').click()
        page.wait_for_url("**/profile", timeout=10000)
        capture_current(page, SCREENSHOTS_DIR / result.lab.id / "profile.png")

    record_capture(result, page, "profile.png", user_profile)

    def admin_panel() -> None:
        page.goto(base_url + "/logout", wait_until="domcontentloaded", timeout=45000)
        page.goto(base_url + "/login", wait_until="domcontentloaded", timeout=45000)
        page.locator('input[name="username"]').fill("admin")
        page.locator('input[name="password"]').fill("admin123")
        page.locator('button[type="submit"]').click()
        page.wait_for_url("**/profile", timeout=10000)
        capture_path(page, base_url, "/admin", SCREENSHOTS_DIR / result.lab.id / "admin.png")

    record_capture(result, page, "admin.png", admin_panel)
    result.notes.append(f"Через форму регистрации создан тестовый пользователь `{username}`.")
    result.notes.append("Тестовые пользователи с префиксом `screenuser` очищаются после снятия скриншотов.")


def screenshot_lab3(result: LabResult, page: Page, base_url: str) -> None:
    routes = [
        ("home.png", "/"),
        ("movies_list.png", "/movies"),
        ("create_movie.png", "/movies/create"),
        ("api_docs.png", "/docs"),
        ("redoc.png", "/redoc"),
    ]
    for filename, route in routes:
        record_capture(
            result,
            page,
            filename,
            lambda route=route, filename=filename: capture_path(
                page, base_url, route, SCREENSHOTS_DIR / result.lab.id / filename
            ),
        )

    suffix = datetime.now().strftime("%Y%m%d%H%M%S")
    title = f"Screenshot Movie {suffix}"

    def create_and_detail() -> None:
        page.goto(base_url + "/movies/create", wait_until="domcontentloaded", timeout=45000)
        page.locator('input[name="title"]').fill(title)
        page.locator('input[name="director"]').fill("Screenshot Director")
        page.locator('input[name="genre"]').fill("Test Drama")
        page.locator('input[name="duration"]').fill("101")
        page.locator('button[type="submit"]').click()
        page.wait_for_url("**/movies/*", timeout=10000)
        capture_current(page, SCREENSHOTS_DIR / result.lab.id / "movie_detail.png")

    record_capture(result, page, "movie_detail.png", create_and_detail)

    def edit_page() -> None:
        detail_url = page.url
        page.goto(detail_url.rstrip("/") + "/edit", wait_until="domcontentloaded", timeout=45000)
        capture_current(page, SCREENSHOTS_DIR / result.lab.id / "edit_movie.png")

    record_capture(result, page, "edit_movie.png", edit_page)
    result.notes.append(f"Через форму создания добавлен тестовый фильм `{title}`.")
    result.notes.append("Тестовые фильмы с названием `Screenshot Movie ...` очищаются после снятия скриншотов.")


def screenshot_lab4(result: LabResult, page: Page, base_url: str) -> None:
    routes = [
        ("home.png", "/"),
        ("login.png", "/login"),
        ("register.png", "/register"),
        ("api_docs.png", "/docs"),
        ("redoc.png", "/redoc"),
    ]
    for filename, route in routes:
        record_capture(
            result,
            page,
            filename,
            lambda route=route, filename=filename: capture_path(
                page, base_url, route, SCREENSHOTS_DIR / result.lab.id / filename
            ),
        )

    suffix = datetime.now().strftime("%Y%m%d%H%M%S")
    username = f"geo{suffix}"
    password = "screenpass123"

    def register_and_dashboard() -> None:
        page.goto(base_url + "/register", wait_until="domcontentloaded", timeout=45000)
        page.locator('input[name="username"]').fill(username)
        page.locator('input[name="email"]').fill(f"{username}@example.com")
        page.locator('input[name="password"]').fill(password)
        page.locator('button[type="submit"]').click()
        page.wait_for_url("**/dashboard", timeout=10000)
        capture_current(page, SCREENSHOTS_DIR / result.lab.id / "dashboard_empty.png")

    record_capture(result, page, "dashboard_empty.png", register_and_dashboard)

    def lookup_ip() -> None:
        page.locator('input[name="ip_address"]').fill("8.8.8.8")
        page.locator('button[type="submit"]').click()
        capture_current(page, SCREENSHOTS_DIR / result.lab.id / "dashboard_result.png")

    record_capture(result, page, "dashboard_result.png", lookup_ip)

    def history() -> None:
        capture_path(page, base_url, "/history", SCREENSHOTS_DIR / result.lab.id / "history.png")

    record_capture(result, page, "history.png", history)
    result.notes.append(
        "Локальный MongoDB недоступен, поэтому для скриншотов LAB4 использовала встроенную "
        "в скрипт in-memory тестовую базу и стабильный geo-ответ."
    )
    result.notes.append(f"Через web UI создан тестовый пользователь `{username}` и выполнен lookup `8.8.8.8`.")


SCREENSHOTTERS: dict[str, Callable[[LabResult, Page, str], None]] = {
    "lab1": screenshot_lab1,
    "lab2": screenshot_lab2,
    "lab3": screenshot_lab3,
    "lab4": screenshot_lab4,
}


def run_all() -> list[LabResult]:
    prepare_output_dirs()
    results: list[LabResult] = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            for lab in LABS:
                cleanup_generated_test_data(lab)
                port = find_free_port(lab.preferred_port)
                result = LabResult(lab=lab, port=port)
                results.append(result)
                base_url = f"http://{HOST}:{port}"
                print(f"Starting {lab.id} at {base_url}")
                process = start_server(lab, port)
                try:
                    wait_for_server(base_url, process)
                    context = browser.new_context(viewport=VIEWPORT, device_scale_factor=1)
                    page = context.new_page()
                    try:
                        SCREENSHOTTERS[lab.id](result, page, base_url)
                    finally:
                        context.close()
                except Exception as exc:
                    result.failures.append(f"server/run: {exc}")
                    print(f"{lab.id}: server/run failed: {exc}")
                finally:
                    stop_server(process)
                    cleanup_generated_test_data(lab)
        finally:
            browser.close()

    write_readme(results)
    return results


def write_readme(results: list[LabResult]) -> None:
    lines = [
        "# Скриншоты лабораторных работ",
        "",
        f"Скриншоты сгенерированы скриптом `{relative(ROOT / 'scripts' / 'screenshot_labs.py')}`.",
        "Все приложения запускались локально через FastAPI/Uvicorn; для снятия изображений использовался Playwright Chromium.",
        "",
        "Повторный запуск:",
        "",
        "```powershell",
        "python scripts\\screenshot_labs.py",
        "```",
        "",
        "Если Playwright отсутствует в окружении:",
        "",
        "```powershell",
        "python -m pip install playwright",
        "python -m playwright install chromium",
        "```",
        "",
        "## Найденные лабораторные работы",
        "",
    ]

    for result in results:
        lab = result.lab
        lines.extend(
            [
                f"### {lab.id.upper()}: {lab.title}",
                "",
                f"- Путь: `{relative(lab.path)}`",
                f"- Framework: {lab.framework}",
                f"- Зависимости: {lab.dependencies}",
                f"- Frontend/API: {lab.frontend}",
                f"- Запуск по README: `{lab.default_run}` (порт по умолчанию Uvicorn: 8000)",
                f"- Запуск для скриншотов: `http://{HOST}:{result.port}`",
                f"- Папка скриншотов: `{relative(SCREENSHOTS_DIR / lab.id)}/`",
                "",
                "Снятые страницы:",
            ]
        )
        if result.screenshots:
            for screenshot in result.screenshots:
                lines.append(f"- `{relative(SCREENSHOTS_DIR / lab.id / screenshot)}`")
        else:
            lines.append("- Нет успешно созданных скриншотов.")

        if result.notes:
            lines.extend(["", "Примечания:"])
            for note in result.notes:
                lines.append(f"- {note}")

        if result.failures:
            lines.extend(["", "Не удалось открыть/снять:"])
            for failure in result.failures:
                lines.append(f"- {failure}")
        else:
            lines.extend(["", "Проблемы при открытии страниц: не обнаружены."])

        lines.append("")

    total = sum(len(result.screenshots) for result in results)
    failures = sum(len(result.failures) for result in results)
    lines.extend(
        [
            "## Итого",
            "",
            f"- Обработано лабораторных работ: {len(results)}",
            f"- Всего создано скриншотов: {total}",
            f"- Ошибок открытия/снятия: {failures}",
            "",
        ]
    )

    (SCREENSHOTS_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8")


def relative(path: Path) -> str:
    return path.resolve().relative_to(ROOT.resolve()).as_posix()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--serve-lab4", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--port", type=int, default=8104, help=argparse.SUPPRESS)
    args = parser.parse_args()

    if args.serve_lab4:
        serve_lab4(args.port)
        return 0

    results = run_all()
    total = sum(len(result.screenshots) for result in results)
    failures = sum(len(result.failures) for result in results)
    print("")
    print(f"Processed labs: {len(results)}")
    print(f"Total screenshots: {total}")
    print(f"Failures: {failures}")
    print(f"README: {relative(SCREENSHOTS_DIR / 'README.md')}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
