"""Known-answer, rejection-path and API coverage for chapters 5 through 8."""
import base64
import hashlib
import hmac
import json
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.registry.security_catalog import SECURITY_LABS
from app.algorithms.authentication_labs import otp_value
from app.algorithms.vendor.ascon_ref import ascon_encrypt, ascon_decrypt
from app.algorithms.protocol_labs import milenage
client=TestClient(app)

def call(slug,inputs=None,operation="demo",steps=True):
    return client.post(f"/api/v1/algorithms/{slug}/execute",json={"inputs":inputs or {},"operation":operation,"options":{"show_steps":steps}})

def run(slug,inputs=None,operation="demo"):
    response=call(slug,inputs,operation)
    assert response.status_code==200,response.text
    return response.json()["data"]

@pytest.mark.parametrize("slug",[entry["slug"] for entry in SECURITY_LABS])
def test_all_new_endpoints_available_and_bounded_steps(slug):
    entry=client.get("/api/v1/algorithms/"+slug).json()["data"]
    assert entry["available"] is True
    assert entry["chapter"] in (5,6,7,8)
    value=call(slug,steps=False)
    assert value.status_code==200,value.text
    assert value.json()["data"]["steps"]==[]
    assert value.json()["data"]["implementation"]
    invalid=call(slug,{"unknown_field":True})
    assert invalid.status_code==422
    assert invalid.json()["success"] is False

def test_pbkdf2_and_candidate_verification():
    result=run("password")
    expected=hashlib.pbkdf2_hmac("sha256",b"correct horse battery staple",bytes(range(16)),100000,32).hex()
    assert result["summary"]["derived_key"]==expected
    assert result["allowed"] is True
    assert run("password",{"candidate":"wrong"})["allowed"] is False
    assert call("password",{"iterations":9999}).status_code==422

@pytest.mark.parametrize("counter,expected",list(enumerate(["755224","287082","359152","969429","338314","254676","287922","162583","399871","520489"])))
def test_rfc4226_hotp(counter,expected):
    assert otp_value(b"12345678901234567890",counter,6,"sha1")[0]==expected

@pytest.mark.parametrize("timestamp,expected",[(59,"94287082"),(1111111109,"07081804"),(1111111111,"14050471"),(1234567890,"89005924"),(2000000000,"69279037"),(20000000000,"65353130")])
def test_rfc6238_totp(timestamp,expected):
    assert run("otp",{"timestamp":timestamp,"digits":8},"generate")["summary"]["code"]==expected

def test_otp_windows_and_mfa_factors():
    assert run("otp",{"code":"287082"},"verify")["verified"] is True
    assert run("otp",{"timestamp":89,"code":"287082","window":0},"verify")["verified"] is False
    assert run("otp",{"timestamp":89,"code":"287082","window":1},"verify")["verified"] is True
    assert run("mfa")["allowed"] is True
    assert run("mfa",{"candidate":"wrong"})["allowed"] is False
    assert run("mfa",{"code":"000000"})["allowed"] is False
    assert call("otp",{"secret":"not base32!"}).status_code==422

def test_schnorr_known_arithmetic_and_bad_transcript():
    result=run("zero-knowledge")
    assert result["summary"]["public_value"]==8
    assert result["summary"]["commitment"]==16
    assert result["summary"]["response"]==3
    assert result["verified"] is True
    assert run("zero-knowledge",{"tamper":True})["verified"] is False
    assert call("zero-knowledge",{"q":7}).status_code==422

@pytest.mark.parametrize("slug",["access-control","rbac","cloud-iam","zero-trust"])
def test_policy_grants_default_deny_and_explicit_deny(slug):
    assert run(slug)["allowed"] is True
    assert run(slug,{"action":"delete"})["allowed"] is False
    assert run(slug,{"resource":"Unknown"})["allowed"] is False
    assert run(slug,{"explicit_deny":True})["allowed"] is False
    assert run(slug,{"authenticated":False})["allowed"] is False

def test_policy_context_and_user_assignment():
    assert run("rbac",{"user":"unknown"})["allowed"] is False
    assert run("rbac",{"user":"bob","resource":"Student Records"})["allowed"] is True
    assert run("cloud-iam",{"mfa":False})["allowed"] is False
    assert run("zero-trust",{"device_compliant":False})["allowed"] is False
    assert run("zero-trust",{"risk":50,"risk_limit":50})["allowed"] is False

def test_firewall_first_match_cidr_and_default():
    assert run("firewall")["allowed"] is False
    assert run("firewall",{"source":"192.0.2.10"})["allowed"] is True
    assert run("firewall",{"source":"192.0.2.10","port":22})["allowed"] is False
    assert run("firewall",{"rules":[],"default_action":"allow"})["allowed"] is True
    assert call("firewall",{"source":"invalid-ip"}).status_code==422

def test_ids_window_counts_and_signature_detection():
    assert run("ids")["summary"]["alert_count"]==1
    assert run("ids",{"now":120})["summary"]["alert_count"]==0
    assert run("ids",{"events":[{"source":"192.0.2.1","timestamp":55,"failed":False,"signature":"known-malware"}]})["summary"]["alert_count"]==1
    assert run("ids",{"events":[{"source":"192.0.2.1","timestamp":61,"signature":"known-malware"}]})["summary"]["alert_count"]==0

@pytest.mark.parametrize("slug",["sso","tls","ssh","kerberos","distributed"])
def test_identity_protocol_rejects_untrusted_expired_and_replayed(slug):
    assert run(slug)["allowed"] is True
    for inputs in ({"trusted_peer":False},{"authenticated":False},{"now":300},{"replay":True},{"tamper":True}):
        assert run(slug,inputs)["allowed"] is False

def test_special_protocol_decisions():
    assert run("sso",{"audience":"wrong-app"})["allowed"] is False
    assert run("kerberos",{"clock_skew":301})["allowed"] is False
    assert run("ssl")["allowed"] is False
    assert run("tls",{"version":"SSL3.0"})["allowed"] is False
    assert run("bearer-token",{"peer_psk":"wrong"})["allowed"] is False
    assert run("bearer-token",{"required_scope":"write","token_scope":"read"})["allowed"] is False
    assert run("ike",{"peer_psk":"wrong"})["allowed"] is False

@pytest.mark.parametrize("slug",["pgp","smime"])
def test_email_cryptography_tamper_and_trust(slug):
    assert run(slug,{"text":"signed confidential mail"})["summary"]["recovered_message"]=="signed confidential mail"
    assert run(slug,{"tamper":True})["allowed"] is False
    assert run(slug,{"trusted_peer":False})["summary"]["recovered_message"] is None

def test_jwt_roundtrip_signature_claims_and_pinned_algorithm():
    minted=run("jwt",operation="generate")
    token=minted["token"]
    assert run("jwt",{"token":token},"verify")["verified"] is True
    for inputs in ({"key":"x"*32},{"issuer":"https://wrong.example"},{"audience":"wrong"},{"now":300},{"now":0,"tamper":True}):
        assert run("jwt",{"token":token,**inputs},"verify")["verified"] is False
    assert run("jwt",{"issued_at":61,"now":60},"generate")["verified"] is False
    parts=token.split(".")
    parts[0]=base64.urlsafe_b64encode(b'{"alg":"none","typ":"JWT"}').rstrip(b"=").decode()
    assert call("jwt",{"token":".".join(parts)},"verify").status_code==422
    assert call("jwt",{"token":"a.b.c"},"verify").status_code==422

def test_rfc7636_pkce_challenge_and_rejections():
    assert run("oauth")["code_challenge"]=="E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM"
    for inputs in ({"returned_state":"wrong"},{"submitted_verifier":"x"*43},{"redirect_uri":"https://attacker.example"},
                   {"consent":False},{"code_used":True},{"expired":True},{"scope":"admin","granted_scope":"read"}):
        assert run("oauth",inputs)["allowed"] is False

@pytest.mark.parametrize("protection",["esp","ah"])
def test_ipsec_integrity_modes_and_anti_replay(protection):
    assert run("ipsec",{"protection":protection})["allowed"] is True
    assert run("ipsec",{"protection":protection,"tamper":True})["allowed"] is False
    assert run("ipsec",{"protection":protection,"sequence":5,"highest_sequence":5})["allowed"] is False
    assert run("ipsec",{"protection":protection})["summary"]["plaintext_visible"]==(protection=="ah")

def test_wpa2_pmk_published_vector_and_wrong_password():
    result=run("wpa2")
    assert result["summary"]["pmk"]=="f42c6fc52df0ebef9ebb4b90b38a5f902e83fe1b135a70e23aed762e9710a12e"
    assert result["summary"]["ptk_bytes"]==64
    assert run("wpa2",{"peer_passphrase":"wrong-passphrase"})["allowed"] is False
    assert run("wpa2",{"replay":True})["allowed"] is False
    assert run("wpa3")["allowed"] is True
    assert run("wpa3",{"protected_management":False})["allowed"] is False

def test_3gpp_ts35208_milenage_test_set_1():
    result=run("5g-aka")["summary"]["milenage"]
    assert result=={"mac_a":"4a9ffac354dfafb3","res":"a54211d5e3ba50bf","ck":"b40ba9a3c58b2a05bbf0d987b21bf8cb",
                    "ik":"f769bcd751044604127672711c6d3441","ak":"aa689c648370","ak_star":"451e8beca43b"}
    assert run("5g-aka",{"minimum_sqn":"ffffffffffff"})["allowed"] is False
    assert run("5g-aka",{"tamper":True})["allowed"] is False

@pytest.mark.parametrize("parameter",["512","768","1024"])
def test_real_mlkem_roundtrip_implicit_rejection_and_sizes(parameter):
    result=run("ml-kem",{"parameter_set":parameter,"text":"private sensor data"})
    assert result["matches"] is True
    assert result["summary"]["recovered_message"]=="private sensor data"
    assert result["summary"]["public_key_bytes"]=={"512":800,"768":1184,"1024":1568}[parameter]
    assert run("ml-kem",{"parameter_set":parameter,"tamper":True})["matches"] is False
    assert run("ml-kem",{"parameter_set":parameter,"hybrid":True})["matches"] is True

@pytest.mark.parametrize("parameter",["44","65","87"])
def test_mldsa_signature_external_verification_and_tamper(parameter):
    signed=run("ml-dsa",{"parameter_set":parameter,"text":"signed reading"},"sign")
    assert signed["verified"] is True
    inputs={"parameter_set":parameter,"text":"signed reading","signature":signed["signature"],"public_key":signed["public_key"]}
    assert run("ml-dsa",inputs,"verify")["verified"] is True
    assert run("ml-dsa",{**inputs,"text":"changed"},"verify")["verified"] is False
    assert run("ml-dsa",{**inputs,"tamper":True},"verify")["verified"] is False

def test_ascon_api_supplied_ciphertext_and_tamper():
    encrypted=run("ascon",{"text":"sensor"})
    assert encrypted["verified"] is True
    summary=encrypted["summary"]
    inputs={"nonce":summary["nonce"],"ciphertext":summary["ciphertext"]}
    assert run("ascon",inputs,"decrypt")["summary"]["recovered_message"]=="sensor"
    assert run("ascon",{**inputs,"tamper":True},"decrypt")["verified"] is False
    assert run("ascon",{**inputs,"associated_data":"wrong"},"decrypt")["verified"] is False
    assert call("ascon",{"key":"00"}).status_code==422

VECTORS=json.loads((Path(__file__).parent/"vectors/ascon_aead128.json").read_text())
@pytest.mark.parametrize("vector",VECTORS,ids=lambda v:"kat-"+v["Count"])
def test_official_ascon_known_answers(vector):
    key,nonce,aad,pt,ct=(bytes.fromhex(vector[k]) for k in ("Key","Nonce","AD","PT","CT"))
    assert ascon_encrypt(key,nonce,aad,pt)==ct
    assert ascon_decrypt(key,nonce,aad,ct)==pt
    assert ascon_decrypt(key,nonce,aad,ct[:-1]+bytes([ct[-1]^1])) is None

@pytest.mark.parametrize("key,block,cipher",[
    ("00000000000000000000","0000000000000000","5579c1387b228445"),
    ("ffffffffffffffffffff","0000000000000000","e72c46c0f5945049"),
    ("00000000000000000000","ffffffffffffffff","a112ffc72f68417b"),
    ("ffffffffffffffffffff","ffffffffffffffff","3333dcd3213210d2"),
])
def test_present_original_paper_vectors(key,block,cipher):
    assert run("present",{"key":key,"block":block},"encrypt")["summary"]["output_block"]==cipher
    assert run("present",{"key":key,"block":cipher},"decrypt")["summary"]["output_block"]==block

@pytest.mark.parametrize("slug,inputs",[
    ("password",{"iterations":True}),("otp",{"digits":7}),("zero-trust",{"risk":101}),
    ("ids",{"threshold":0}),("ipsec",{"sequence":0}),("wpa2",{"passphrase":"short"}),
    ("5g-aka",{"serving_network":"invalid"}),("ml-kem",{"parameter_set":"65"}),("present",{"block":"zz"}),
])
def test_invalid_inputs_return_structured_errors(slug,inputs):
    response=call(slug,inputs)
    assert response.status_code==422
    assert response.json()["success"] is False



def test_tls12_model_uses_tls12_message_order():
    output=run("tls",{"version":"TLS1.2"})
    assert output["allowed"] is True
    messages=" ".join(item["message"] for item in output["flow"])
    assert "ServerHelloDone" in messages
    assert "EncryptedExtensions" not in messages
