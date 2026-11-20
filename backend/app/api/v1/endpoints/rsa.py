from fastapi import APIRouter, HTTPException

from app.algorithms.rsa import rsa_decrypt, rsa_demo
from app.schemas.response import SuccessResponse
from app.schemas.rsa import RSARequest

router = APIRouter()


@router.post("/algorithms/rsa/execute", response_model=SuccessResponse, summary="Run educational RSA")
def execute_rsa(request: RSARequest):
    try:
        if request.operation == "decrypt":
            result = rsa_decrypt(
                p_text=request.inputs.p,
                q_text=request.inputs.q,
                e_text=request.inputs.e,
                ciphertext_text=request.inputs.ciphertext,
                show_steps=request.options.get("show_steps", True),
            )
        else:
            result = rsa_demo(
                p_text=request.inputs.p,
                q_text=request.inputs.q,
                e_text=request.inputs.e,
                message=request.inputs.text,
                show_steps=request.options.get("show_steps", True),
            )
        return SuccessResponse(data=result, metadata={"algorithm": "RSA", "educational": True})
    except (ValueError, UnicodeError) as error:
        raise HTTPException(status_code=422, detail={"code": "INVALID_INPUT", "message": str(error)}) from error
