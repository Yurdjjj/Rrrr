from fastapi import APIRouter, Depends, FastAPI, Request, Response
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.routers import auth, health, tests, users
from app.services import errors

app = FastAPI(
    title=settings.app_name,
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
    swagger_ui_init_oauth={
        "clientId": settings.keycloak_client_id,
        "usePkceWithAuthorizationCodeGrant": True,
        "scopes": "openid",
    },
)

# Маппинг доменных ошибок сервиса в HTTP статус-коды
_ERROR_CODES = {
    errors.NotFoundError: 404,
    errors.ForbiddenError: 403,
    errors.ConflictError: 409,
    errors.AuthError: 401,
    errors.BadRequestError: 400,
}


def _create_error_handler(status_code: int):
    async def handler(_: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(status_code=status_code, content={"detail": str(exc)})

    return handler


for exc_class, code in _ERROR_CODES.items():
    app.add_exception_handler(exc_class, _create_error_handler(code))

# Подключение всех модулей API
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(tests.router)

# Алиас /api/quizzes для совместимости с материалами и слайдами курса
quizzes_router = APIRouter(prefix="/api/quizzes", tags=["Quizzes"])


@quizzes_router.get("", response_model=list[tests.TestRead], status_code=200)
def list_quizzes(
    is_published: bool | None = None,
    service: tests.TestService = Depends(tests.get_test_service),
    current_user: tests.User = Depends(tests.get_current_user),
) -> list[tests.TestRead]:
    return service.list_tests(is_published=is_published)


@quizzes_router.post("", response_model=tests.TestRead, status_code=201)
def create_quiz(
    test_in: tests.TestCreate,
    current_user: tests.User = Depends(tests.require_role("teacher", "admin")),
    service: tests.TestService = Depends(tests.get_test_service),
) -> tests.TestRead:
    return service.create_test(test_in=test_in, current_user=current_user)


@quizzes_router.get("/{id}", response_model=tests.TestRead, status_code=200)
def get_quiz(
    id: int,
    service: tests.TestService = Depends(tests.get_test_service),
    current_user: tests.User = Depends(tests.get_current_user),
) -> tests.TestRead:
    return service.get_test_or_404(test_id=id)


@quizzes_router.patch("/{id}", response_model=tests.TestRead, status_code=200)
def update_quiz(
    id: int,
    test_in: tests.TestUpdate,
    current_user: tests.User = Depends(tests.get_current_user),
    service: tests.TestService = Depends(tests.get_test_service),
) -> tests.TestRead:
    return service.update_test(test_id=id, test_in=test_in, current_user=current_user)


@quizzes_router.delete("/{id}", status_code=204)
def delete_quiz(
    id: int,
    current_user: tests.User = Depends(tests.get_current_user),
    service: tests.TestService = Depends(tests.get_test_service),
) -> Response:
    service.delete_test(test_id=id, current_user=current_user)
    return Response(status_code=204)


app.include_router(quizzes_router)
