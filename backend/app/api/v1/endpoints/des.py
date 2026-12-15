from collections.abc import Awaitable, Callable

from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute

from app.algorithms.symmetric.des import des_cipher
from app.schemas.des import DESRequest
from app.schemas.response import ErrorResponse, SuccessResponse


class DESRoute(APIRoute):
    def get_route_handler(self) -> Callable[[Request], Awaitable[Response]]:
        handler = super().get_route_handler()

        async def handle(request: Request) -> Response:
            try:
                response = await handler(request)
            except RequestValidationError as exc:
                details = []
                for error in exc.errors():
                    location = error["loc"]
                    if error["type"] == "extra_forbidden":
                        location = location[:-1]
                    details.append({
                        "loc": location,
                        "msg": error["msg"],
                        "type": error["type"],
                    })
                raise RequestValidationError(details) from None
            response.headers["Cache-Control"] = "no-store"
            return response

        return handle


router = APIRouter(route_class=DESRoute)


@router.post(
    "/algorithms/des/execute",
    response_model=SuccessResponse,
    responses={422: {"model": ErrorResponse}},
    summary="Execute one DES block (educational)",
)
def execute_des(request: DESRequest) -> SuccessResponse:
    try:
        result = des_cipher(
            text=request.inputs.text,
            key=request.inputs.key,
            operation=request.operation,
            show_steps=request.options.show_steps,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail={"code": "INVALID_INPUT", "message": str(exc)},
        ) from exc
    return SuccessResponse(
        data=result,
        metadata={"algorithm": "DES", "version": "1.0", "educational": True},
    )
