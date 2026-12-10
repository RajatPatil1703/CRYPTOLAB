"""Chapter 3/4 execution endpoints with typed OpenAPI request contracts."""
from fastapi import APIRouter, HTTPException
from app.algorithms.asymmetric_labs import diffie_hellman, elgamal, ecc
from app.algorithms.integrity_labs import digest_lab, mac_lab, signature_lab
from app.schemas.chapter_labs import LabRequest, DHInputs, ElGamalInputs, ECCInputs, HashInputs, MACInputs, SignatureInputs
from app.schemas.response import SuccessResponse

router = APIRouter()

def execute(request, function, *args):
    try:
        result = function(request.inputs, request.operation, *args, show_steps=request.options.show_steps)
    except (ValueError, UnicodeError) as error:
        raise HTTPException(status_code=422, detail={"code": "INVALID_INPUT", "message": str(error)}) from error
    return SuccessResponse(data=result, metadata={"educational": True})

@router.post("/algorithms/diffie-hellman/execute", response_model=SuccessResponse)
def run_dh(request: LabRequest[DHInputs]):
    return execute(request, diffie_hellman)

@router.post("/algorithms/elgamal/execute", response_model=SuccessResponse)
def run_elgamal(request: LabRequest[ElGamalInputs]):
    return execute(request, elgamal)

@router.post("/algorithms/ecc/execute", response_model=SuccessResponse)
def run_ecc(request: LabRequest[ECCInputs]):
    return execute(request, ecc)

@router.post("/algorithms/sha512/execute", response_model=SuccessResponse)
def run_sha512(request: LabRequest[HashInputs]):
    return execute(request, digest_lab, "sha512")

@router.post("/algorithms/sha3/execute", response_model=SuccessResponse)
def run_sha3(request: LabRequest[HashInputs]):
    return execute(request, digest_lab, "sha3")

@router.post("/algorithms/mac/execute", response_model=SuccessResponse)
def run_mac(request: LabRequest[MACInputs]):
    return execute(request, mac_lab, "mac")

@router.post("/algorithms/hmac/execute", response_model=SuccessResponse)
def run_hmac(request: LabRequest[MACInputs]):
    return execute(request, mac_lab, "hmac")

@router.post("/algorithms/rsa-signature/execute", response_model=SuccessResponse)
def run_rsa_signature(request: LabRequest[SignatureInputs]):
    return execute(request, signature_lab, "rsa-signature")

@router.post("/algorithms/ecdsa/execute", response_model=SuccessResponse)
def run_ecdsa(request: LabRequest[SignatureInputs]):
    return execute(request, signature_lab, "ecdsa")

