"""Export actual API results for frontend visualization integration checks."""
import argparse
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from app.main import app

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("payloads",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--variants",action="store_true")
    parser.add_argument("--quiet",action="store_true")
    args=parser.parse_args()
    payloads=json.loads(args.payloads.read_text(encoding="utf-8-sig"))
    payloads += [
        {"slug":"caesar","operation":"encrypt","inputs":{"text":"HELLO","key":3}},
        {"slug":"monoalphabetic","operation":"encrypt","inputs":{"text":"HELLO!","key":"QWERTYUIOPASDFGHJKLZXCVBNM"}},
        {"slug":"playfair","operation":"encrypt","inputs":{"text":"INSTRUMENTS","key":"MONARCHY"}},
        {"slug":"hill","operation":"encrypt","inputs":{"text":"HELP","key_matrix":[[3,3],[2,5]]}},
        {"slug":"transposition","operation":"encrypt","inputs":{"text":"ATTACKATDAWN","key":[3,1,4,2]}},
        {"slug":"rc4","operation":"encrypt","inputs":{"text":"Plaintext","key":"Key"}},
        {"slug":"rsa","operation":"demo","inputs":{"p":"61","q":"53","e":"17","text":"A"}},
    ]
    client=TestClient(app)
    output=[]
    for payload in payloads:
        response=client.post("/api/v1/algorithms/"+payload["slug"]+"/execute",json={"inputs":payload["inputs"],"operation":payload["operation"],"options":{"show_steps":True}})
        assert response.status_code==200,(payload["slug"],response.text)
        output.append({**payload,"result":response.json()["data"]})
    if args.variants:
        by_slug={item["slug"]:item for item in output}
        def add(slug,inputs,operation):
            response=client.post("/api/v1/algorithms/"+slug+"/execute",json={"inputs":inputs,"operation":operation,"options":{"show_steps":True}})
            assert response.status_code==200,(slug,response.text)
            output.append({"slug":slug,"inputs":inputs,"operation":operation,"result":response.json()["data"]})
        for slug in ("columnar","double-transposition"):
            old=by_slug[slug]
            add(slug,{**old["inputs"],"text":old["result"]["summary"]["output_text"]},"decrypt")
        for slug in ("caesar","monoalphabetic","playfair","hill","transposition","rc4"):
            old=by_slug[slug]
            add(slug,{**old["inputs"],"text":old["result"]["output_text"]},"decrypt")
        old=by_slug["present"]
        add("present",{**old["inputs"],"block":old["result"]["summary"]["output_block"]},"decrypt")
        old=by_slug["ascon"]
        add("ascon",{**old["inputs"],"nonce":old["result"]["summary"]["nonce"],"ciphertext":old["result"]["summary"]["ciphertext"],"associated_data":"changed"},"decrypt")
        add("mfa",{"candidate":"wrong","code":"000000"},"verify")
        add("zero-trust",{**by_slug["zero-trust"]["inputs"],"device_compliant":False},"evaluate")
        add("jwt",{**by_slug["jwt"]["inputs"],"token":by_slug["jwt"]["result"]["token"],"key":"x"*32},"verify")
        add("ecc-arithmetic",by_slug["ecc-arithmetic"]["inputs"],"double")
        add("x509",{"expected_hostname":"wrong.example"},"issue")
        add("ipsec",{"tamper":True},"simulate")
        add("ml-kem",{"tamper":True},"encapsulate")
        add("ecdsa-numeric",{**by_slug["ecdsa-numeric"]["inputs"],"digest":8,"r":10,"s":1},"verify")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(output,ensure_ascii=True),encoding="utf-8")
    print("Exported",len(output),"actual algorithm responses.")
    for example in ([] if args.quiet else output[-7:]):
        data=example["result"]
        trace=data.get("execution_steps") or data.get("steps") or []
        print(example["slug"],"keys:",list(data),"first step:",json.dumps(trace[0],ensure_ascii=True) if trace else None)

if __name__=="__main__":
    main()

