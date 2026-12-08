"""Interactive protocol models built on real primitives; no network traffic is sent."""
import base64
import hashlib
import hmac
import json
import os
import re
import struct
from cryptography.exceptions import InvalidSignature, InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding, x25519, ed25519
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from app.algorithms.asymmetric_labs import finish, step
from app.algorithms.authentication_labs import hex_bytes, result

def b64(value):
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")

def unb64(value):
    if not value or not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise ValueError("Token segments must be unpadded Base64url.")
    try:
        return base64.b64decode(value + "="*((-len(value))%4), altchars=b"-_", validate=True)
    except ValueError as error:
        raise ValueError("Invalid Base64url token segment.") from error

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()

def jwt_lab(v, operation):
    if operation not in ("demo","generate","verify"):
        raise ValueError("Use generate or verify.")
    key = v.key.encode()
    if operation=="verify":
        if not v.token: raise ValueError("Supply a JWT to verify.")
        token = v.token
    else:
        head = b64(canonical({"alg":"HS256","typ":"JWT"}))
        body = b64(canonical({"sub":v.subject,"iss":v.issuer,"aud":v.audience,"iat":v.issued_at,"nbf":v.issued_at,"exp":v.issued_at+v.lifetime}))
        signature = hmac.new(key,(head+"."+body).encode(),"sha256").digest()
        token = head+"."+body+"."+b64(signature)
    parts = token.split(".")
    if len(parts)!=3: raise ValueError("A JWT must contain exactly three segments.")
    try:
        header,claims = json.loads(unb64(parts[0])),json.loads(unb64(parts[1]))
    except (ValueError,UnicodeError) as error:
        raise ValueError("JWT header and claims must be valid JSON.") from error
    if not isinstance(header,dict) or header.get("alg")!="HS256" or header.get("typ")!="JWT" or "crit" in header or "b64" in header:
        raise ValueError("Only ordinary HS256 JWTs are supported; algorithm selection is pinned.")
    if not isinstance(claims,dict) or any(type(claims.get(k)) is not int for k in ("iat","nbf","exp")):
        raise ValueError("JWT claims must include integer iat, nbf and exp.")
    if any(not isinstance(claims.get(k),str) or not claims[k] for k in ("sub","iss","aud")):
        raise ValueError("JWT claims must include string sub, iss and aud.")
    signature = unb64(parts[2])
    if v.tamper:
        signature = bytes([signature[0]^1])+signature[1:]
    expected = hmac.new(key,(parts[0]+"."+parts[1]).encode(),"sha256").digest()
    checks = {"signature":hmac.compare_digest(signature,expected),"issuer":claims["iss"]==v.issuer,
              "audience":claims["aud"]==v.audience,"not_before":v.now>=claims["nbf"],
              "issued":v.now>=claims["iat"],"not_expired":v.now<claims["exp"],
              "time_order":claims["iat"]<=claims["nbf"]<claims["exp"]}
    verified = all(checks.values())
    output = result({"header":header,"claims":claims,"checks":checks,"claims_trusted":verified},[
        step("Separate header, payload and signature","Base64url(header).Base64url(claims).signature","Decoding is not verification."),
        step("Pin the signing algorithm","HS256 only; never trust an attacker-selected algorithm."),
        step("Verify the signature",str(checks["signature"]),"HMAC-SHA256 with constant-time comparison."),
        step("Validate issuer, audience and time",str(checks)),
        step("Authorize use of claims",str(verified),"Only a verified token with validated claims may be used; this lab does not log users into real services.")])
    output.update(token=token,verified=verified)
    return output

def oauth_lab(v, operation):
    if operation not in ("demo","simulate"):
        raise ValueError("Use simulate.")
    pattern = r"[A-Za-z0-9._~-]{43,128}"
    if not re.fullmatch(pattern,v.verifier) or not re.fullmatch(pattern,v.submitted_verifier):
        raise ValueError("PKCE verifiers must contain 43-128 unreserved ASCII characters.")
    challenge = b64(hashlib.sha256(v.verifier.encode("ascii")).digest())
    submitted = b64(hashlib.sha256(v.submitted_verifier.encode("ascii")).digest())
    checks = {"state":hmac.compare_digest(v.state.encode(),v.returned_state.encode()),
              "redirect":v.redirect_uri==v.registered_redirect_uri and v.redirect_uri.startswith("https://"),
              "pkce":hmac.compare_digest(challenge,submitted),"consent":v.consent,
              "code_unused":not v.code_used,"code_fresh":not v.expired,
              "scope":set(v.scope.split())<=set(v.granted_scope.split())}
    allowed=all(checks.values())
    output = result({"code_challenge":challenge,"challenge_method":"S256","checks":checks,
                     "scope":v.scope,"token_issued":allowed},[
        step("Prepare authorization request",f"code_challenge = BASE64URL(SHA256(verifier)) = {challenge}"),
        step("Bind the request",f"state={v.state}; redirect={v.redirect_uri}", "The client retains the verifier; only the challenge goes in the authorization request."),
        step("Collect user consent",str(v.consent),"OAuth delegates access; OpenID Connect adds an identity layer."),
        step("Exchange a short-lived single-use code",str(checks),"Bind the code to the client and redirect URI, validate state, and enforce PKCE."),
        step("Return a scoped access token","ISSUED (model)" if allowed else "REJECTED","No external authorization server or real token endpoint is contacted.")], allowed, "protocol simulation")
    output["code_challenge"]=challenge
    return output

def flow_result(summary, messages, allowed, extra_steps=None):
    steps=[step(f"{sender} → {receiver}",message) for sender,receiver,message in messages]
    steps += extra_steps or []
    steps.append(step("Final decision","ACCEPT" if allowed else "REJECT","Messages are an educational model, not standards-compliant protocol packets."))
    output=result(summary,steps,allowed,"protocol simulation")
    output["flow"]=[{"from":s,"to":r,"message":m} for s,r,m in messages]
    return output

def valid_session(v):
    return v.authenticated and v.trusted_peer and v.issued_at<=v.now<v.issued_at+v.lifetime and not v.replay

def identity_flow(v, operation, kind):
    if operation not in ("demo","simulate"):
        raise ValueError("Use simulate.")
    fresh=v.issued_at<=v.now<v.issued_at+v.lifetime
    if kind=="sso":
        assertion={"sub":v.principal,"aud":v.service,"iat":v.issued_at,"exp":v.issued_at+v.lifetime}
        signature=hmac.new(v.psk.encode(),canonical(assertion),"sha256").hexdigest()
        allowed=valid_session(v) and v.audience==v.service and not v.tamper
        return flow_result({"assertion":assertion,"assertion_mac":signature,"idp_authenticated":v.authenticated,"audience_valid":v.audience==v.service,"fresh":fresh,"replayed":v.replay},
            [("Browser","Application","Request a protected resource"),("Application","Identity provider","Redirect for authentication"),("Identity provider","Browser","Authenticate once and issue an audience-bound assertion"),("Browser","Application","Present assertion; application verifies issuer trust, signature, audience, time and replay state")],allowed)
    if kind=="bearer-token":
        stored=hashlib.sha256(v.psk.encode()).digest()
        supplied=hashlib.sha256(v.peer_psk.encode()).digest()
        token_ok=hmac.compare_digest(stored,supplied)
        scopes=set(v.required_scope.split())<=set(v.token_scope.split())
        allowed=valid_session(v) and token_ok and scopes
        return flow_result({"token_fingerprint":stored.hex(),"token_matches":token_ok,"scope_valid":scopes,"fresh":fresh},
            [("Client","Resource server","Send Authorization: Bearer <token> over TLS"),("Resource server","Token store","Compare a digest of the presented token"),("Resource server","Policy engine","Check expiry, revocation and required scope")],allowed)
    allowed=valid_session(v) and abs(v.clock_skew)<=300 and not v.tamper
    session=os.urandom(32)
    ticket={"client":v.principal,"service":v.service,"exp":v.issued_at+v.lifetime,"session_key":session.hex()}
    nonce=os.urandom(12)
    sealed=AESGCM(hashlib.sha256(v.psk.encode()).digest()).encrypt(nonce,canonical(ticket),v.service.encode())
    recovered=json.loads(AESGCM(hashlib.sha256(v.psk.encode()).digest()).decrypt(nonce,sealed,v.service.encode()))
    return flow_result({"ticket_ciphertext":sealed.hex(),"client":recovered["client"],"service":v.service,
                        "ticket_fresh":fresh,"clock_skew_acceptable":abs(v.clock_skew)<=300,"replayed":v.replay},
        [("Client","Authentication server","AS-REQ with pre-authentication"),("Authentication server","Client","AS-REP: encrypted TGT and client/TGS session key"),
         ("Client","Ticket granting server","TGS-REQ: TGT plus fresh authenticator"),
         ("Ticket granting server","Client","TGS-REP: service ticket and client/service session key"),
         ("Client","Service","AP-REQ: service ticket and authenticator"),("Service","Client","Check time, replay cache and identity; return mutual authentication proof")],allowed,
        [step("Protect a model service ticket",f"AES-GCM ciphertext: {len(sealed)} bytes","Ticket encryption is real; this is not a Kerberos ASN.1 ticket or a live KDC.")])

def key_exchange(v, operation, kind):
    if operation not in ("demo","simulate"):
        raise ValueError("Use simulate.")
    if kind=="ssl" or v.version=="SSL3.0":
        return flow_result({"version":"SSL3.0","reason":"Obsolete SSL is refused; use modern TLS."},
                           [("Client","Server","Offer obsolete SSL3.0"),("Server","Client","Reject insecure legacy negotiation")],False)
    allowed=valid_session(v) and not v.tamper
    if kind=="ike":
        allowed=allowed and hmac.compare_digest(v.psk.encode(),v.peer_psk.encode())
    a,b=x25519.X25519PrivateKey.generate(),x25519.X25519PrivateKey.generate()
    public_a=a.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)
    public_b=b.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)
    shared_a,shared_b=a.exchange(b.public_key()),b.exchange(a.public_key())
    transcript=kind.encode()+public_a+public_b+v.service.encode()
    signer=ed25519.Ed25519PrivateKey.generate()
    proof=signer.sign(transcript)
    signer.public_key().verify(proof,transcript)
    key=HKDF(algorithm=hashes.SHA256(),length=32,salt=hashlib.sha256(transcript).digest(),info=b"CryptoLab protocol model/"+kind.encode()).derive(shared_a)
    summary={"version":v.version if kind=="tls" else kind.upper(),"shared_secrets_match":hmac.compare_digest(shared_a,shared_b),
             "client_public":public_a.hex(),"server_public":public_b.hex(),"transcript_hash":hashlib.sha256(transcript).hexdigest(),
             "peer_trusted":v.trusted_peer,"principal":v.principal}
    if allowed:
        nonce=os.urandom(12)
        ciphertext=AESGCM(key).encrypt(nonce,v.text.encode(),transcript)
        recovered=AESGCM(key).decrypt(nonce,ciphertext,transcript).decode()
        summary.update(ciphertext=ciphertext.hex(),recovered_message=recovered)
    flows={
      "tls":[("Client","Server","ClientHello: version, random, cipher suites and key share"),("Server","Client","ServerHello: selected suite and ephemeral key share"),("Server","Client","EncryptedExtensions, Certificate, CertificateVerify and Finished (TLS 1.3)"),("Client","Server","Validate the certificate chain and hostname; verify Finished and send client Finished"),("Client","Server","AEAD-protected application data after authentication")],
      "ssh":[("Client","Server","Exchange SSH versions and KEXINIT algorithms"),("Client","Server","Ephemeral key exchange"),("Server","Client","Sign exchange hash with the server host key"),("Client","Server","Verify host-key trust and authenticate the user"),("Client","Server","Open an authenticated encrypted channel")],
      "ike":[("Initiator","Responder","IKE_SA_INIT: proposals, nonces and DH key shares"),("Responder","Initiator","Select proposal and return responder key share"),("Initiator","Responder","IKE_AUTH: authenticated identities and traffic selectors"),("Responder","Initiator","Authenticate peer and establish an IKE SA plus a CHILD_SA")],
      "distributed":[("Service A","Service B","Authenticate both workload identities with trusted certificates"),("Service B","Policy engine","Authorize the requested operation for this workload"),("Service A","Service B","Send encrypted records with freshness and replay protection"),("Service B","Audit log","Record identity, operation and decision")],
    }
    if kind=="tls" and v.version=="TLS1.2":
        flows["tls"]=[
            ("Client","Server","ClientHello: supported TLS 1.2 version and cipher suites"),
            ("Server","Client","ServerHello, Certificate, signed ephemeral ServerKeyExchange and ServerHelloDone"),
            ("Client","Server","Validate the server identity and send ClientKeyExchange"),
            ("Client","Server","ChangeCipherSpec and Finished after deriving record keys"),
            ("Server","Client","ChangeCipherSpec and Finished; then exchange protected application records"),
        ]
    return flow_result(summary,flows[kind],allowed,
        [step("Compute real primitive results",f"X25519 shared secrets match: {shared_a==shared_b}; Ed25519 transcript signature verified",
              "Illustrative HKDF/AES-GCM record protection; not a TLS, SSH or IKE wire-compatible key schedule.")])

def email_lab(v, operation, kind):
    if operation not in ("demo","simulate"):
        raise ValueError("Use simulate.")
    sender=rsa.generate_private_key(public_exponent=65537,key_size=2048)
    receiver=rsa.generate_private_key(public_exponent=65537,key_size=2048)
    message=v.text.encode()
    signature=sender.sign(message,padding.PSS(mgf=padding.MGF1(hashes.SHA256()),salt_length=32),hashes.SHA256())
    key,nonce=os.urandom(32),os.urandom(12)
    protected=AESGCM(key).encrypt(nonce,canonical({"message":v.text,"signature":signature.hex()}),v.service.encode())
    wrapped=receiver.public_key().encrypt(key,padding.OAEP(mgf=padding.MGF1(hashes.SHA256()),algorithm=hashes.SHA256(),label=None))
    if v.tamper: protected=protected[:-1]+bytes([protected[-1]^1])
    verified=False
    recovered=None
    try:
        unwrapped=receiver.decrypt(wrapped,padding.OAEP(mgf=padding.MGF1(hashes.SHA256()),algorithm=hashes.SHA256(),label=None))
        payload=json.loads(AESGCM(unwrapped).decrypt(nonce,protected,v.service.encode()))
        sender.public_key().verify(bytes.fromhex(payload["signature"]),payload["message"].encode(),padding.PSS(mgf=padding.MGF1(hashes.SHA256()),salt_length=32),hashes.SHA256())
        verified=True
        if v.trusted_peer and v.authenticated: recovered=payload["message"]
    except (InvalidSignature,InvalidTag):
        pass
    allowed=verified and v.trusted_peer and v.authenticated
    trust="PGP key fingerprint and web-of-trust policy" if kind=="pgp" else "X.509 chain, certificate validity, email identity and key usage"
    return flow_result({"format":"CryptoLab hybrid envelope; not OpenPGP packets or CMS/S-MIME","wrapped_key_bytes":len(wrapped),
                        "ciphertext":protected.hex(),"signature_valid":verified,"recovered_message":recovered,"trust_model":trust},
        [("Sender","Sender","Sign message bytes with the signing key"),("Sender","Sender","Generate a random content-encryption key and encrypt the signed payload"),("Sender","Recipient","Wrap the content key with the recipient public key and send the envelope"),("Recipient","Trust store",f"Validate {trust}"),("Recipient","Recipient","Unwrap key, authenticate ciphertext, decrypt and verify the sender signature")],allowed)

def wifi_lab(v, operation, kind):
    if operation not in ("demo","simulate"):
        raise ValueError("Use simulate.")
    if len(v.ssid.encode())>32:
        raise ValueError("SSID is limited to 32 bytes.")
    if not v.passphrase.isascii() or not v.peer_passphrase.isascii():
        raise ValueError("This lab accepts ASCII WPA passphrases.")
    password_ok=hmac.compare_digest(v.passphrase.encode(),v.peer_passphrase.encode())
    allowed=password_ok and not v.replay and (v.protected_management if kind=="wpa3" else True)
    if kind=="wpa2":
        pmk=hashlib.pbkdf2_hmac("sha1",v.passphrase.encode(),v.ssid.encode(),4096,32)
        peer_pmk=hashlib.pbkdf2_hmac("sha1",v.peer_passphrase.encode(),v.ssid.encode(),4096,32)
        mac_a,mac_b=bytes.fromhex("001122334455"),bytes.fromhex("aabbccddeeff")
        nonce_a,nonce_b=os.urandom(32),os.urandom(32)
        context=min(mac_a,mac_b)+max(mac_a,mac_b)+min(nonce_a,nonce_b)+max(nonce_a,nonce_b)
        ptk=b"".join(hmac.new(pmk,b"Pairwise key expansion\0"+context+bytes([counter]),"sha1").digest() for counter in range(4))[:64]
        summary={"ssid":v.ssid,"pmk":pmk.hex(),"ptk_bytes":len(ptk),"pmk_matches":hmac.compare_digest(pmk,peer_pmk),"replay_detected":v.replay}
        messages=[("Station","Access point","Associate using an IEEE 802.11 RSN security policy"),("Access point","Station","Message 1: ANonce and replay counter"),("Station","Access point","Message 2: SNonce and MIC derived from the PTK"),("Access point","Station","Message 3: protected group key and replay counter"),("Station","Access point","Message 4: confirm key installation; protect data with CCMP")]
    else:
        summary={"ssid":v.ssid,"authentication":"SAE","password_agreement":password_ok,"protected_management_frames":v.protected_management,"replay_detected":v.replay,"sae_arithmetic":"Model only; password-element mapping and SAE group operations are not implemented."}
        messages=[("Station","Access point","SAE commit exchange bound to the selected group"),("Access point","Station","SAE confirm exchange proves possession of the same password"),("Station","Access point","Derive a PMK and run the four-way handshake"),("Access point","Station","Require protected management frames and install traffic keys")]
    return flow_result(summary,messages,allowed)

def ipsec_lab(v, operation):
    if operation not in ("demo","simulate"):
        raise ValueError("Use simulate.")
    key=hex_bytes(v.key,label="Key")
    if len(key) not in (16,24,32): raise ValueError("Use a 16-, 24-, or 32-byte key.")
    header=struct.pack(">II",v.spi,v.sequence)
    message=v.text.encode()
    payload=canonical({"inner_ip":"192.0.2.1 → 192.0.2.2","payload":v.text}) if v.mode=="tunnel" else message
    if v.protection=="esp":
        nonce=os.urandom(12)
        protected=AESGCM(key).encrypt(nonce,payload,header)
        supplied=protected if not v.tamper else protected[:-1]+bytes([protected[-1]^1])
        try:
            recovered=AESGCM(key).decrypt(nonce,supplied,header)
            authentic=True
        except InvalidTag:
            recovered=None
            authentic=False
        summary={"protection":"ESP model with AES-GCM","ciphertext":protected.hex(),"nonce":nonce.hex(),"plaintext_visible":False}
    else:
        tag=hmac.new(key,header+payload,"sha256").digest()[:16]
        supplied_payload=payload if not v.tamper else payload+b"!"
        authentic=hmac.compare_digest(tag,hmac.new(key,header+supplied_payload,"sha256").digest()[:16])
        recovered=payload if authentic else None
        summary={"protection":"AH model with HMAC-SHA256-128","authentication_tag":tag.hex(),"plaintext_visible":True}
    replay=v.sequence<=v.highest_sequence
    allowed=authentic and not replay
    summary.update(mode=v.mode,spi=v.spi,sequence=v.sequence,anti_replay_passed=not replay,integrity_valid=authentic,
                   recovered_message=recovered.decode() if allowed else None,
                   packet_format="Illustrative SPI/sequence header, not an RFC-formatted IP packet")
    return flow_result(summary,[("Sender","Security association","Select keys, SPI, mode and increasing sequence number"),("Sender","Receiver",f"Protect {v.mode} payload using {v.protection.upper()}"),("Receiver","Replay window","Reject already-seen or old sequence numbers in this simplified monotonic window"),("Receiver","Receiver","Verify integrity before delivering protected content")],allowed)

def xor(a,b):
    return bytes(x^y for x,y in zip(a,b))

def aes_block(key,data):
    encryptor=Cipher(algorithms.AES(key),modes.ECB()).encryptor()
    return encryptor.update(data)+encryptor.finalize()

def milenage(key,opc,rand,sqn,amf):
    temp=aes_block(key,xor(rand,opc))
    in1=sqn+amf+sqn+amf
    mixed=xor(in1,opc)
    mixed=mixed[8:]+mixed[:8]
    out1=xor(aes_block(key,xor(mixed,temp)),opc)
    outputs=[]
    for rotation,constant in ((0,1),(4,2),(8,4),(12,8)):
        value=xor(temp,opc)
        value=value[rotation:]+value[:rotation]
        value=value[:-1]+bytes([value[-1]^constant])
        outputs.append(xor(aes_block(key,value),opc))
    return {"mac_a":out1[:8],"res":outputs[0][8:],"ck":outputs[1],"ik":outputs[2],"ak":outputs[0][:6],"ak_star":outputs[3][:6]}

def kdf_5g(key,fc,*values):
    context=bytes([fc])+b"".join(value+len(value).to_bytes(2,"big") for value in values)
    return hmac.new(key,context,"sha256").digest()

def aka_lab(v,operation):
    if operation not in ("demo","simulate"):
        raise ValueError("Use simulate.")
    key,opc,rand=hex_bytes(v.key,16,"K"),hex_bytes(v.opc,16,"OPc"),hex_bytes(v.rand,16,"RAND")
    sqn,minimum,amf=hex_bytes(v.sqn,6,"SQN"),hex_bytes(v.minimum_sqn,6,"Minimum SQN"),hex_bytes(v.amf,2,"AMF")
    values=milenage(key,opc,rand,sqn,amf)
    snn=v.serving_network.encode()
    if not re.fullmatch(r"5G:mnc[0-9]{3}\.mcc[0-9]{3}\.3gppnetwork\.org",v.serving_network):
        raise ValueError("Use a serving-network name such as 5G:mnc001.mcc001.3gppnetwork.org.")
    autn=xor(sqn,values["ak"])+amf+values["mac_a"]
    res_star=kdf_5g(values["ck"]+values["ik"],0x6b,snn,rand,values["res"])[16:]
    kausf=kdf_5g(values["ck"]+values["ik"],0x6a,snn,xor(sqn,values["ak"]))
    kseaf=kdf_5g(kausf,0x6c,snn)
    fresh=int.from_bytes(sqn,"big")>=int.from_bytes(minimum,"big")
    allowed=fresh and not v.tamper
    return flow_result({"milenage":{name:value.hex() for name,value in values.items()},"autn":autn.hex(),"res_star":res_star.hex(),
                        "k_seaf":kseaf.hex(),"sequence_fresh":fresh,"network_authentication":not v.tamper,
                        "implementation_note":"Real Milenage and 5G KDF computations inside a simplified 5G-AKA flow; no live USIM or core."},
        [("UE","Serving network","Register using a privacy-protected subscriber identity (SUCI concept)"),("Serving network","AUSF / UDM","Request an authentication vector for the serving network"),("AUSF / UDM","UE","Send RAND and AUTN via the serving network"),("UE","Serving network","Validate MAC and SQN, then return RES*"),("AUSF","Serving network","Verify response and derive serving-network keys"),("UE","Base station / core","Activate integrity and encryption with derived traffic keys")],allowed)

