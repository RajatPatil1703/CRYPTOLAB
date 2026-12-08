"""Known answers and rejection cases for the audited syllabus gaps."""
import hashlib
import json
import random
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.registry.completion_catalog import COMPLETION_LABS
from app.algorithms.sha512_trace import constants
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
client=TestClient(app)

def call(slug,inputs=None,operation="demo",steps=True):
    return client.post("/api/v1/algorithms/"+slug+"/execute",json={"inputs":inputs or {},"operation":operation,"options":{"show_steps":steps}})

def run(slug,inputs=None,operation="demo"):
    response=call(slug,inputs,operation)
    assert response.status_code==200,response.text
    return response.json()["data"]

@pytest.mark.parametrize("slug",[item["slug"] for item in COMPLETION_LABS])
def test_completion_catalog_and_typed_endpoints(slug):
    item=client.get("/api/v1/algorithms/"+slug).json()["data"]
    assert item["available"] is True
    assert item["chapter"] in (1,2,3,4)
    response=call(slug,steps=False)
    assert response.status_code==200,response.text
    assert response.json()["data"]["steps"]==[]
    assert call(slug,{"unknown":True}).status_code==422

@pytest.mark.parametrize("text,key,expected",[
    ("CRYPTOGRAPHY","SECURITY","YHRPOTCAGPYR"),
    ("WEAREDISCOVEREDFLEEATONCE","ZEBRAS","EVLNACDTESEAROFODEECWIREE"),
])
def test_known_keyword_columnar_examples(text,key,expected):
    result=run("columnar",{"text":text,"keyword":key},"encrypt")
    assert result["summary"]["output_text"]==expected
    assert run("columnar",{"text":expected,"keyword":key},"decrypt")["summary"]["output_text"]==text

@pytest.mark.parametrize("text,key",[("ABC","BALLOON"),("HELLOWORLD","BALLOON"),("A","SECURITY"),("SAMELETTER","AAAA")])
def test_columnar_ragged_and_duplicate_keyword_roundtrip(text,key):
    ciphertext=run("columnar",{"text":text,"keyword":key},"encrypt")["summary"]["output_text"]
    assert run("columnar",{"text":ciphertext,"keyword":key},"decrypt")["summary"]["output_text"]==text

def test_syllabus_double_transposition_and_padding():
    assert run("double-transposition")["summary"]["output_text"]=="LEALETHRAWERGTOE"
    recovered=run("double-transposition",{"text":"LEALETHRAWERGTOE"},"decrypt")
    assert recovered["summary"]["output_text"]=="WEAREALLTOGETHER"
    encrypted=run("double-transposition",{"text":"ABC"})
    assert encrypted["summary"]["padding_added"]==13
    assert run("double-transposition",{"text":encrypted["summary"]["output_text"]},"decrypt")["summary"]["output_text"]=="ABC"+"X"*13

def test_cryptanalysis_outputs_and_frequency_counts():
    result=run("caesar-analysis",{"text":"CSYEVIXIVQMREXIH"})
    candidates=result["summary"]["ranked_candidates"]
    assert len(candidates)==26
    assert next(row for row in candidates if row["shift"]==4)["plaintext"]=="YOUARETERMINATED"
    assert [row["chi_square"] for row in candidates]==sorted(row["chi_square"] for row in candidates)
    frequency=run("frequency-analysis",{"text":"EEE TTA!"})["summary"]
    histogram={row["letter"]:row for row in frequency["histogram"]}
    assert frequency["letter_count"]==6 and histogram["E"]["count"]==3
    assert histogram["E"]["observed_percent"]==50
    assert len(histogram)==26

def test_a51_briceno_goldberg_wagner_vector_and_roundtrip():
    result=run("a51")["summary"]
    assert result["downlink_hex"]=="534eaa582fe8151ab6e1855a728c00"
    assert result["uplink_hex"]=="24fd35a35d5fb6526d32f906df1ac0"
    assert result["output_hex"]=="1b2bc63440c4355de5aca4"
    decrypted=run("a51",{"ciphertext":result["output_hex"]},"decrypt")
    assert decrypted["summary"]["recovered_text"]=="Hello, GSM!"

def test_a51_independent_libosmocore_vector():
    # libosmocore uses reversed key-byte loading and converts absolute FN to COUNT.
    frame_number=123456
    count=((frame_number//(26*51))<<11)|((frame_number%51)<<5)|(frame_number%26)
    value=run("a51",{"key":"efcdab8967452301","frame":count},"generate")["summary"]
    assert value["downlink_hex"]=="cba25576175d3b1c7b2f29a8c1b600"
    assert value["uplink_hex"]=="d9035e0f2aec139a05d4a87bb16480"

def test_a51_zero_state_and_input_bounds():
    assert run("a51",{"key":"00"*8,"frame":0})["summary"]["downlink_hex"]=="00"*15
    assert call("a51",{"text":"\U0001f9e0"*4}).status_code==422
    assert call("a51",{"frame":4194304}).status_code==422

def test_syllabus_small_rc4_ksa():
    result=run("rc4-ksa")["summary"]
    assert result["ksa_state"]==[1,2,3,0]
    assert result["keystream_values"][0]==3
    assert len(result["keystream_values"])==8
    assert call("rc4-ksa",{"initial_state":[0,0,2,3]}).status_code==422

@pytest.mark.parametrize("p,q,e,message,ciphertext,d",[(5,11,3,9,14,27),(11,17,7,8,134,23)])
def test_syllabus_numeric_rsa_examples(p,q,e,message,ciphertext,d):
    inputs={"p":p,"q":q,"e":e,"message":message}
    summary=run("rsa-numeric",inputs)["summary"]
    assert summary["private_exponent"]==d
    assert summary["ciphertext"]==ciphertext
    assert summary["recovered_message"]==message
    assert run("rsa-numeric",{**inputs,"ciphertext":ciphertext},"decrypt")["summary"]["recovered_message"]==message

def test_numeric_rsa_signature_public_only_and_tampering():
    signed=run("rsa-signature-numeric")
    assert signed["summary"]["signature"]==4
    assert signed["summary"]["private_exponent"]==27
    inputs={"n":55,"e":3,"digest":9,"signature":4,"p":0,"q":0}
    assert run("rsa-signature-numeric",inputs,"verify")["verified"] is True
    assert run("rsa-signature-numeric",{**inputs,"digest":8},"verify")["verified"] is False
    assert run("rsa-numeric",{"message":0})["summary"]["ciphertext"]==0

def test_exam_point_addition_doubling_identity_and_scalar():
    assert run("ecc-arithmetic",operation="add")["summary"]["result_point"]==[6,12]
    assert run("ecc-arithmetic",operation="double")["summary"]["result_point"] is None
    assert run("ecc-arithmetic",{"px":None,"py":None},"add")["summary"]["result_point"]==[1,3]
    assert run("ecc-arithmetic",{"scalar":0},"multiply")["summary"]["result_point"] is None
    assert run("ecc-arithmetic",{"p":17,"a":2,"b":2,"px":5,"py":1,"scalar":5},"multiply")["summary"]["result_point"]==[9,16]

def test_toy_ecdh_known_values():
    output=run("ecdh")
    assert output["summary"]["alice_public"]==[9,16]
    assert output["summary"]["bob_public"]==[0,6]
    assert output["summary"]["alice_shared"]==output["summary"]["bob_shared"]==[10,11]
    assert output["matches"] is True

def test_numeric_ecdsa_known_components_and_public_verification():
    signed=run("ecdsa-numeric")
    assert signed["summary"]["public_point"]==[0,6]
    assert (signed["summary"]["r"],signed["summary"]["s"])==(10,1)
    inputs={"qx":0,"qy":6,"digest":9,"r":10,"s":1}
    assert run("ecdsa-numeric",inputs,"verify")["verified"] is True
    assert run("ecdsa-numeric",{**inputs,"digest":8},"verify")["verified"] is False
    assert run("ecdsa-numeric",{**inputs,"s":0},"verify")["verified"] is False
    assert call("ecdsa-numeric",{"digest":6},"sign").status_code==422

@pytest.fixture(scope="module")
def issued_chain():
    return run("x509",operation="issue")

def test_real_rsa_certificate_signatures_and_external_path_validation(issued_chain):
    assert issued_chain["verified"] is True
    root,intermediate,leaf=[x509.load_pem_x509_certificate(issued_chain[key].encode()) for key in ("root_pem","intermediate_pem","leaf_pem")]
    root.public_key().verify(intermediate.signature,intermediate.tbs_certificate_bytes,padding.PKCS1v15(),hashes.SHA256())
    intermediate.public_key().verify(leaf.signature,leaf.tbs_certificate_bytes,padding.PKCS1v15(),hashes.SHA256())
    inputs={key:issued_chain[key] for key in ("root_pem","intermediate_pem","leaf_pem","crl_pem")}
    assert run("x509",inputs,"verify")["verified"] is True
    assert run("x509",{**inputs,"expected_hostname":"wrong.example"},"verify")["verified"] is False
    assert run("x509",{**inputs,"expired":True},"verify")["verified"] is False
    assert run("x509",{**inputs,"trusted":False},"verify")["verified"] is False
    without_crl=run("x509",{**inputs,"crl_pem":""},"verify")
    assert without_crl["verified"] is True and without_crl["summary"]["revocation_checked"] is False

def test_certificate_revocation_with_actual_signed_crl():
    issued=run("x509",{"revoked":True},"issue")
    assert issued["summary"]["path_valid"] is True
    assert issued["summary"]["crl_valid"] is True
    assert issued["summary"]["leaf_revoked"] is True
    assert issued["verified"] is False

def test_kdc_key_scaling_and_protection():
    output=run("kdc")
    assert output["allowed"] is True
    assert output["summary"]["pairwise_keys_without_kdc"]==4950
    assert output["summary"]["master_keys_with_kdc"]==100
    assert output["summary"]["session_key_agreed"] is True
    assert output["summary"]["recovered_message"]=="Private employee message"
    for inputs in ({"tamper":True},{"replay":True},{"now":300}):
        denied=run("kdc",inputs)
        assert denied["allowed"] is False
        assert denied["summary"]["recovered_message"] is None

@pytest.mark.parametrize("text",["","abc","a"*111,"a"*112,"a"*127,"a"*128,"a"*129,"a"*255,"a"*256,"a"*4096,"Hello \u2603"],ids=["empty","abc","111","112","127","128","129","255","256","4096","unicode"])
def test_explicit_sha512_matches_independent_hashlib(text):
    output=run("sha512-trace",{"text":text})
    assert output["digest"]==hashlib.sha512(text.encode()).hexdigest()
    assert len(output["summary"]["schedule_words"])==80
    assert len([row for row in output["steps"] if row["title"].startswith("Compression round")])==80

def test_sha512_known_constants_words_and_second_block():
    initial,rounds=constants()
    assert initial[0]==0x6a09e667f3bcc908
    assert rounds[0]==0x428a2f98d728ae22
    output=run("sha512-trace",{"text":"abc"})
    assert output["summary"]["schedule_words"][0]=="6162638000000000"
    assert output["summary"]["schedule_words"][15]=="0000000000000018"
    second=run("sha512-trace",{"text":"a"*112,"trace_block":1})
    assert second["summary"]["blocks"]==2
    assert second["digest"]==hashlib.sha512(b"a"*112).hexdigest()
    assert call("sha512-trace",{"text":"abc","trace_block":1}).status_code==422

@pytest.mark.parametrize("slug,inputs",[
    ("columnar",{"keyword":"A1"}),("columnar",{"text":"123"}),
    ("double-transposition",{"row_order":[1,1,3,4]}),
    ("double-transposition",{"row_order":[True,2,3,4]}),
    ("frequency-analysis",{"text":""}),("rc4-ksa",{"key":[True,1]}),
    ("rsa-numeric",{"p":5,"q":5}),("rsa-numeric",{"e":4}),("rsa-numeric",{"message":55}),
    ("ecc-arithmetic",{"px":1,"py":1}),("ecdh",{"alice_private":19}),
    ("x509",{"expected_hostname":"bad host"}),("kdc",{"master_bob":"00"}),("kdc",{"alice":"bob"}),
])
def test_invalid_parameters_return_structured_errors(slug,inputs):
    response=call(slug,inputs)
    assert response.status_code==422,response.text
    assert response.json()["success"] is False

