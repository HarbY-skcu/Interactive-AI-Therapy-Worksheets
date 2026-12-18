import logging
import pathlib
import time
from contextlib import AsyncExitStack, asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request

from backend.presentation.database_lifespan import item_lifespan
from backend.presentation.storage_lifespan import storage_lifespan
from backend.presentation.login_router import login_router
from backend.presentation.make_account_router import account_maker_router
from backend.presentation.redirection_router import redirection_router
from backend.presentation.worksheet_router import worksheet_router

from backend.presentation.validation_handlers import register_validation_handlers
from backend.infrastructure.loggers.json_logger import setup_logging
from backend.infrastructure.loggers.helpers.request_context \
    import REQUEST_ID_HEADER, request_id_var, resolve_request_id

log_dir = pathlib.Path(__file__).resolve().parents[3] / "logs"
log_dir.mkdir(exist_ok=True)
setup_logging()



@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[dict, None]:
  """Open every shared resource once and expose it through request.state.

  Resources are entered in order and closed in reverse. If any fails to
  open, the exception propagates and the application refuses to start.
  """
  async with AsyncExitStack() as stack:
    state: dict = {}
    for resource in (item_lifespan, storage_lifespan):
      state.update(await stack.enter_async_context(resource(app)))
    yield state


app = FastAPI(lifespan=lifespan)
register_validation_handlers(app)
app.include_router(login_router)
app.include_router(account_maker_router)
app.include_router(redirection_router)
app.include_router(worksheet_router)

@app.middleware("http")
async def request_context(request: Request, call_next):
    logger = logging.getLogger(__name__)
    request_id = resolve_request_id(request.headers.get(REQUEST_ID_HEADER))
    token = request_id_var.set(request_id)
    start = time.perf_counter()
    try:
        try:
          response = await call_next(request)
        except Exception:
          logger.exception(
            "unhandled exception",
            extra={
              "method": request.method,
              "path": request.url.path,
              "duration_ms": round((time.perf_counter() - start) * 1000, 1),
            },
          )
          raise
        response.headers[REQUEST_ID_HEADER] = request_id
        level = set_level(response.status_code)
        logger.log(
            level = level,
            msg = "request completed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status": response.status_code,
                "duration_ms": round((time.perf_counter() - start) * 1000, 1),
            },
        )
        return response
    finally:
        request_id_var.reset(token)


def set_level(status_code: int) -> int:
  if status_code >= 500:
    return logging.ERROR
  elif status_code >= 400:
    return logging.WARNING
  else:
    return logging.INFO