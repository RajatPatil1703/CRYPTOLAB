"""Real PQC and lightweight reference computations for chapter 8."""
import hashlib
import hmac
import importlib
import os
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from app.algorithms.asymmetric_labs import step, finish
from app.algorithms.authentication_labs import result, hex_bytes
from app.algorithms.vendor.ascon_ref import ascon_encrypt, ascon_decrypt

def kem_lab(v,operation):
    if operation not in ("demo","encapsulate"):
        raise ValueError("Use demo or encapsulate.")
    if v.parameter_set not in ("512","768","1024"):
        raise ValueError("Select ML-KEM-512, ML-KEM-768 or ML-KEM-1024.")
    algorithm=importlib.import_module("pqcrypto.kem.ml_kem_"+v.parameter_set)
    public,private=algorithm.keygen()
    ciphertext,sender_secret=algorithm.encaps(public)
    transmitted=ciphertext if not v.tamper else bytes([ciphertext[0]^1])+ciphertext[1:]
    receiver_secret=algorithm.decaps(private,transmitted)
    extra_a=extra_b=b""
    if v.hybrid:
        a,b=x25519.X25519PrivateKey.generate(),x25519.X25519PrivateKey.generate()
        extra_a,extra_b=a.exchange(b.public_key()),b.exchange(a.public_key())
    def traffic_key(secret,extra):
        return HKDF(algorithm=hashes.SHA256(),length=32,salt=None,info=b"CryptoLab ML-KEM hybrid demo").derive(secret+extra)
    sender_key,receiver_key=traffic_key(sender_secret,extra_a),traffic_key(receiver_secret,extra_b)
    nonce=os.urandom(12)
    protected=AESGCM(sender_key).encrypt(nonce,v.text.encode(),b"CryptoLab PQC")
    recovered=None
    try:
        recovered=AESGCM(receiver_key).decrypt(nonce,protected,b"CryptoLab PQC").decode()
    except InvalidTag:
        pass
    matches=hmac.compare_digest(sender_secret,receiver_secret) and recovered==v.text
    output=result({"algorithm":"ML-KEM-"+v.parameter_set,"public_key_bytes":len(public),"ciphertext_bytes":len(ciphertext),
                   "shared_secret_bytes":len(sender_secret),"hybrid_x25519":v.hybrid,"ciphertext":transmitted.hex(),
                   "encrypted_payload":protected.hex(),"recovered_message":recovered,
                   "key_fingerprint":hashlib.sha256(sender_key).hexdigest()},[
        step("Generate the encapsulation key pair",f"Public key: {len(public)} bytes; private key is not returned."),
        step("Encapsulate",f"KEM ciphertext: {len(ciphertext)} bytes; shared secret: {len(sender_secret)} bytes"),
        step("Decapsulate",f"Secret agreement = {hmac.compare_digest(sender_secret,receiver_secret)}","ML-KEM uses implicit rejection for modified valid-length ciphertexts."),
        step("Derive a traffic key","HKDF-SHA256(ML-KEM secret"+(" || X25519 secret)" if v.hybrid else ")"),"The hybrid combiner is an educational construction, not an interoperable TLS hybrid group."),
        step("Protect application data",f"AES-GCM authenticated recovery = {matches}")])
    output["matches"]=matches
    return output

def pq_signature_lab(v,operation):
    if operation not in ("demo","sign","verify"):
        raise ValueError("Use sign or verify.")
    if v.parameter_set not in ("44","65","87"):
        raise ValueError("Select ML-DSA-44, ML-DSA-65 or ML-DSA-87.")
    algorithm=importlib.import_module("pqcrypto.sign.ml_dsa_"+v.parameter_set)
    message=v.text.encode()
    check_message=message if v.verification_text is None else v.verification_text.encode()
    if operation=="verify":
        public=hex_bytes(v.public_key,label="Public key")
        signature=hex_bytes(v.signature,label="Signature")
        expected={"44":(1312,2420),"65":(1952,3309),"87":(2592,4627)}[v.parameter_set]
        if (len(public),len(signature))!=expected:
            raise ValueError(f"Public key/signature must contain {expected[0]}/{expected[1]} bytes for this parameter set.")
    else:
        public,private=algorithm.keygen()
        signature=algorithm.sign(private,message)
    if v.tamper and signature:
        signature=bytes([signature[0]^1])+signature[1:]
    try:
        algorithm.verify(public,check_message,signature)
        verified=True
    except ValueError:
        verified=False
    output=result({"algorithm":"ML-DSA-"+v.parameter_set,"public_key_bytes":len(public),"signature_bytes":len(signature),
                   "parameter_set":v.parameter_set},[
        step("Select a lattice signature scheme","ML-DSA-"+v.parameter_set,"FIPS 204 family, implemented by pqcrypto; not classical RSA/ECC."),
        step("Prepare the message",f"{len(message)} UTF-8 bytes"),
        step("Sign or load a signature",f"{len(signature)} signature bytes; private key material is not returned."),
        step("Verify with the public key",f"Signature valid = {verified}")])
    output.update(public_key=public.hex(),signature=signature.hex(),verified=verified)
    return output

def ascon_lab(v,operation):
    if operation not in ("demo","encrypt","decrypt"):
        raise ValueError("Use encrypt or decrypt.")
    key=hex_bytes(v.key,16,"Key")
    nonce=hex_bytes(v.nonce,16,"Nonce") if v.nonce else os.urandom(16)
    aad=v.associated_data.encode()
    if operation=="decrypt":
        if not v.nonce: raise ValueError("Decryption requires the original nonce.")
        protected=hex_bytes(v.ciphertext,label="Ciphertext and tag")
        if len(protected)<16: raise ValueError("Ciphertext must include a 16-byte tag.")
    else:
        protected=ascon_encrypt(key,nonce,aad,v.text.encode())
    supplied=protected if not v.tamper else protected[:-1]+bytes([protected[-1]^1])
    recovered=ascon_decrypt(key,nonce,aad,supplied)
    valid=recovered is not None
    if valid:
        try: recovered=recovered.decode()
        except UnicodeError as error: raise ValueError("Recovered bytes are not valid UTF-8.") from error
    output=result({"algorithm":"Ascon-AEAD128","key_bits":128,"nonce":nonce.hex(),"ciphertext":protected.hex(),
                   "tag":protected[-16:].hex(),"recovered_message":recovered,
                   "overhead_bytes":16,"associated_data_bytes":len(aad)},[
        step("Initialize the permutation","320-bit state, 128-bit key, 128-bit nonce"),
        step("Authenticate associated data",f"{len(aad)} bytes; data is authenticated but not encrypted."),
        step("Encrypt and finalize",f"{len(protected)-16} ciphertext bytes + 16-byte tag"),
        step("Authenticate before release",f"Tag valid = {valid}","A changed message, associated data, key, nonce or tag is rejected.")])
    output["verified"]=valid
    output["educational_note"]="NIST Ascon-AEAD128 reference code, CC0, vendored from the designers' linked Python implementation. This readable reference is for education and is not a side-channel-hardened production implementation. Never reuse a nonce with the same key."
    return output

SBOX=(12,5,6,11,9,0,10,13,3,14,15,8,4,7,1,2)
INV=tuple(SBOX.index(i) for i in range(16))

def permute(value,inverse=False):
    output=0
    for bit in range(64):
        target=bit if bit==63 else ((4*bit)%63 if inverse else (16*bit)%63)
        output|=((value>>bit)&1)<<target
    return output

def substitute(value,table):
    return sum(table[(value>>(4*i))&15]<<(4*i) for i in range(16))

def present_keys(key):
    keys=[]
    for round_number in range(1,33):
        keys.append(key>>16)
        key=((key<<61)|(key>>19))&((1<<80)-1)
        key=(key&((1<<76)-1))|(SBOX[key>>76]<<76)
        key^=round_number<<15
    return keys

def present_lab(v,operation):
    if operation not in ("demo","encrypt","decrypt"):
        raise ValueError("Use encrypt or decrypt.")
    block=hex_bytes(v.block,8,"Block")
    key=hex_bytes(v.key,10,"PRESENT-80 key")
    keys=present_keys(int.from_bytes(key,"big"))
    value=int.from_bytes(block,"big")
    steps=[]
    if operation=="decrypt":
        value^=keys[31]
        for index in range(30,-1,-1):
            value=substitute(permute(value,True),INV)^keys[index]
            steps.append(step(f"Inverse round {index+1}",f"{value:016x}","Inverse bit permutation, inverse S-box, then AddRoundKey."))
    else:
        for index in range(31):
            before=value
            after_key=value^keys[index]
            after_sbox=substitute(after_key,SBOX)
            value=permute(after_sbox)
            steps.append(dict(step(f"Round {index+1}",f"{value:016x}","AddRoundKey, 4-bit S-box layer, then bit permutation."),
                              visual={"kind":"present","round":index+1,"input":f"{before:016x}","round_key":f"{keys[index]:016x}",
                                      "after_key":f"{after_key:016x}","after_sbox":f"{after_sbox:016x}","after_permutation":f"{value:016x}"}))
        value^=keys[31]
        steps.append(step("Final whitening",f"{value:016x}"))
    output=result({"algorithm":"PRESENT-80","operation":operation,"output_block":f"{value:016x}",
                   "block_bits":64,"key_bits":80,"rounds":31},steps)
    output["educational_note"]="A historical lightweight block cipher for single-block arithmetic. It provides no authentication, has an 80-bit key and a 64-bit block; use modern authenticated encryption such as Ascon-AEAD128 for the IoT confidentiality-and-integrity scenario."
    return output

