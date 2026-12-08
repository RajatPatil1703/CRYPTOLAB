"""Typed API endpoints for the remaining syllabus exercises."""
from typing import Literal
from fastapi import APIRouter, HTTPException
from pydantic import create_model
from app.schemas import completion_labs as schema
from app.schemas.chapter_labs import LabOptions
from app.schemas.response import SuccessResponse
from app.algorithms import classical_completion as classical, numerical_completion as numeric, pki_completion as pki
from app.algorithms.sha512_trace import sha512_trace

router=APIRouter()
HANDLERS={
 "columnar":(schema.ColumnarInputs,classical.columnar),
 "double-transposition":(schema.DoubleInputs,classical.double_transposition),
 "caesar-analysis":(schema.AnalysisInputs,classical.caesar_analysis),
 "frequency-analysis":(schema.AnalysisInputs,classical.frequency_analysis),
 "a51":(schema.A51Inputs,classical.a51),
 "rc4-ksa":(schema.RC4KSAInputs,classical.rc4_ksa),
 "rsa-numeric":(schema.NumericRSAInputs,numeric.numeric_rsa),
 "rsa-signature-numeric":(schema.NumericRSAInputs,numeric.numeric_rsa_signature),
 "ecc-arithmetic":(schema.PointInputs,numeric.point_arithmetic),
 "ecdh":(schema.ECDHInputs,numeric.ecdh),
 "ecdsa-numeric":(schema.NumericECDSAInputs,numeric.numeric_ecdsa),
 "x509":(schema.CertificateLabInputs,pki.certificate_lab),
 "kdc":(schema.KDCLabInputs,pki.kdc_lab),
 "sha512-trace":(schema.SHA512TraceInputs,sha512_trace),
}
Operation=Literal["demo","encrypt","decrypt","generate","analyze","trace","sign","verify","add","double","multiply","exchange","issue","distribute"]

def register(slug,input_model,function):
    request_model=create_model(slug.replace("-","_").title()+"Request",inputs=(input_model,...),operation=(Operation,"demo"),options=(LabOptions,LabOptions()))
    def execute(request:request_model):
        try:
            output=function(request.inputs,request.operation)
        except (ValueError,UnicodeError) as error:
            raise HTTPException(status_code=422,detail={"code":"INVALID_INPUT","message":str(error)}) from error
        if not request.options.show_steps: output["steps"]=[]
        return SuccessResponse(data=output,metadata={"algorithm":slug,"educational":True})
    execute.__name__="execute_"+slug.replace("-","_")
    router.add_api_route("/algorithms/"+slug+"/execute",execute,methods=["POST"],response_model=SuccessResponse,summary="Run "+slug)
for slug,(model,function) in HANDLERS.items():
    register(slug,model,function)

