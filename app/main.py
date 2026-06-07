from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError

from app.config import settings
from app.exceptions import CustomExceptionA, CustomExceptionB
from app.handlers import (
    custom_exception_a_handler,
    custom_exception_b_handler,
    global_exception_handler,
    http_exception_handler,
    validation_exception_handler,
)
import app.logging_config  # noqa: F401
from app.middleware import request_id_middleware
from app.routers import test_router, users_router

app = FastAPI(title=settings.app_name)
app.middleware("http")(request_id_middleware)
app.add_exception_handler(CustomExceptionA, custom_exception_a_handler)
app.add_exception_handler(CustomExceptionB, custom_exception_b_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.include_router(users_router)
app.include_router(test_router)


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "Hello, Error Handling Lab!"}
