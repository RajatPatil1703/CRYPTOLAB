"""Chapter 5-8 endpoints. Each registered lab has a typed OpenAPI request body."""
from functools import partial
from typing import Literal
from fastapi import APIRouter, HTTPException
from pydantic import create_model
from app.schemas.chapter_labs import LabOptions
from app.schemas import security_labs as schema
from app.schemas.response import SuccessResponse
from app.algorithms import authentication_labs as auth, protocol_labs as protocol, emerging_labs as emerging

router = APIRouter()
LAB_HANDLERS = {
 "password": (schema.PasswordInputs,auth.password_lab),
 "otp": (schema.OTPInputs,auth.otp_lab),
 "mfa": (schema.MFAInputs,auth.mfa_lab),
 "zero-knowledge": (schema.ZKPInputs,auth.schnorr_lab),
 "access-control": (schema.AuthorizationInputs,partial(auth.authorization_lab,kind="access-control")),
 "rbac": (schema.AuthorizationInputs,partial(auth.authorization_lab,kind="rbac")),
 "cloud-iam": (schema.AuthorizationInputs,partial(auth.authorization_lab,kind="cloud-iam")),
 "zero-trust": (schema.AuthorizationInputs,partial(auth.authorization_lab,kind="zero-trust")),
 "firewall": (schema.FirewallInputs,auth.firewall_lab),
 "ids": (schema.IDSInputs,auth.ids_lab),
 "sso": (schema.FlowInputs,partial(protocol.identity_flow,kind="sso")),
 "pgp": (schema.FlowInputs,partial(protocol.email_lab,kind="pgp")),
 "smime": (schema.FlowInputs,partial(protocol.email_lab,kind="smime")),
 "ssl": (schema.FlowInputs,partial(protocol.key_exchange,kind="ssl")),
 "tls": (schema.FlowInputs,partial(protocol.key_exchange,kind="tls")),
 "ssh": (schema.FlowInputs,partial(protocol.key_exchange,kind="ssh")),
 "kerberos": (schema.FlowInputs,partial(protocol.identity_flow,kind="kerberos")),
 "bearer-token": (schema.FlowInputs,partial(protocol.identity_flow,kind="bearer-token")),
 "jwt": (schema.JWTInputs,protocol.jwt_lab),
 "oauth": (schema.OAuthInputs,protocol.oauth_lab),
 "ipsec": (schema.IPsecInputs,protocol.ipsec_lab),
 "ike": (schema.FlowInputs,partial(protocol.key_exchange,kind="ike")),
 "wpa2": (schema.WiFiInputs,partial(protocol.wifi_lab,kind="wpa2")),
 "wpa3": (schema.WiFiInputs,partial(protocol.wifi_lab,kind="wpa3")),
 "5g-aka": (schema.AKAInputs,protocol.aka_lab),
 "distributed": (schema.FlowInputs,partial(protocol.key_exchange,kind="distributed")),
 "ml-kem": (schema.PQInputs,emerging.kem_lab),
 "ml-dsa": (schema.PQSignatureInputs,emerging.pq_signature_lab),
 "ascon": (schema.AsconInputs,emerging.ascon_lab),
 "present": (schema.PresentInputs,emerging.present_lab),
}

Operation = Literal["demo","generate","verify","simulate","evaluate","sign","encrypt","decrypt","encapsulate"]
def register_lab(slug, input_model, function):
    request_model = create_model(slug.replace("-","_").title()+"Request", inputs=(input_model,...), operation=(Operation,"demo"), options=(LabOptions,LabOptions()))
    def handler(request: request_model):
        try:
            output = function(request.inputs,request.operation)
        except (ValueError,UnicodeError) as error:
            raise HTTPException(status_code=422,detail={"code":"INVALID_INPUT","message":str(error)}) from error
        if not request.options.show_steps:
            output["steps"]=[]
        return SuccessResponse(data=output,metadata={"educational":True,"algorithm":slug,"implementation":output.get("implementation")})
    handler.__name__="execute_"+slug.replace("-","_")
    router.add_api_route("/algorithms/"+slug+"/execute",handler,methods=["POST"],response_model=SuccessResponse,summary="Run "+slug)

for slug,(model,function) in LAB_HANDLERS.items():
    register_lab(slug,model,function)

