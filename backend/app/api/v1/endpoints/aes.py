from collections.abc import Awaitable, Callable

from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute

from app.algorithms.symmetric.aes import aes_cipher
from app.schemas.aes import AESRequest
from app.schemas.response import ErrorResponse, SuccessResponse


class AESRoute(APIRoute):
    def get_route_handler(self) -> Callable[[Request], Awaitable[Response]]:
        handler = super().get_route_handler()

        async def handle(request: Request) -> Response:
            try:
                response = await handler(request)
            except RequestValidationError as exc:
                # The shared handler returns these details. Omit submitted values
                # and unknown field names, which could contain a key or message.
                details = []
                for error in exc.errors():
                    location = error["loc"]
                    if error["type"] == "extra_forbidden":
                        location = location[:-1]
                    details.append({"loc": location, "msg": error["msg"], "type": error["type"]})
                raise RequestValidationError(details) from None
            response.headers["Cache-Control"] = "no-store"
            return response

        return handle


router = APIRouter(route_class=AESRoute)


@router.post(
    "/algorithms/aes/execute",
    response_model=SuccessResponse,
    responses={422: {"model": ErrorResponse}},
    summary="Execute one AES-128 block (educational)",
)
def execute_aes(request: AESRequest) -> SuccessResponse:
    try:
        result = aes_cipher(
            text=request.inputs.text,
            key=request.inputs.key,
            operation=request.operation,
            show_steps=request.options.show_steps,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail={"code": "INVALID_INPUT", "message": str(exc)}) from exc
    return SuccessResponse(data=result, metadata={"algorithm": "AES-128", "version": "1.0", "educational": True})
