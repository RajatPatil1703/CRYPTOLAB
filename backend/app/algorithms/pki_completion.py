"""Real local certificate issuance/path validation and a symmetric KDC teaching model."""
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
import os
import re
from cryptography import x509
from cryptography.exceptions import InvalidTag, UnsupportedAlgorithm
from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID
from cryptography.x509.verification import PolicyBuilder, Store, VerificationError
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
from app.algorithms.asymmetric_labs import step
from app.algorithms.authentication_labs import result, hex_bytes

def name(common):
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,common)])

def issue(subject,public,issuer,issuer_key,start,days,ca,path_length=None,hostname=None):
    builder=(x509.CertificateBuilder().subject_name(subject).issuer_name(issuer).public_key(public)
             .serial_number(x509.random_serial_number()).not_valid_before(start-timedelta(days=1))
             .not_valid_after(start+timedelta(days=days))
             .add_extension(x509.BasicConstraints(ca=ca,path_length=path_length),critical=True)
             .add_extension(x509.SubjectKeyIdentifier.from_public_key(public),critical=False)
             .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(issuer_key.public_key()),critical=False)
             .add_extension(x509.KeyUsage(digital_signature=not ca,content_commitment=False,key_encipherment=not ca,
                         data_encipherment=False,key_agreement=False,key_cert_sign=ca,crl_sign=ca,
                         encipher_only=False,decipher_only=False),critical=True))
    if not ca:
        builder=builder.add_extension(x509.SubjectAlternativeName([x509.DNSName(hostname)]),critical=False)
        builder=builder.add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]),critical=False)
    return builder.sign(issuer_key,hashes.SHA256())

def cert_pem(certificate):
    return certificate.public_bytes(serialization.Encoding.PEM).decode()

def certificate_lab(v,operation):
    if operation not in ("demo","issue","verify"): raise ValueError("Use issue or verify.")
    dns=r"(?!-)[A-Za-z0-9-]{1,63}(?<!-)(?:\.(?!-)[A-Za-z0-9-]{1,63}(?<!-))*"
    if not re.fullmatch(dns,v.hostname) or not re.fullmatch(dns,v.expected_hostname):
        raise ValueError("Use ASCII DNS hostnames without wildcards.")
    now=datetime.fromtimestamp(v.now,timezone.utc)
    if operation=="verify":
        if not all((v.root_pem,v.intermediate_pem,v.leaf_pem)):
            raise ValueError("Supply root, intermediate and leaf PEM certificates.")
        try:
            root,intermediate,leaf=[x509.load_pem_x509_certificate(value.encode()) for value in (v.root_pem,v.intermediate_pem,v.leaf_pem)]
            crl=x509.load_pem_x509_crl(v.crl_pem.encode()) if v.crl_pem else None
        except ValueError as error:
            raise ValueError("Certificate/CRL inputs must be valid PEM.") from error
    else:
        root_key,intermediate_key,leaf_key=[rsa.generate_private_key(public_exponent=65537,key_size=2048) for _ in range(3)]
        root_name,intermediate_name=name("CryptoLab root CA"),name("CryptoLab intermediate CA")
        root=issue(root_name,root_key.public_key(),root_name,root_key,now,3650,True,1)
        intermediate=issue(intermediate_name,intermediate_key.public_key(),root_name,root_key,now,1095,True,0)
        leaf=issue(name(v.hostname),leaf_key.public_key(),intermediate_name,intermediate_key,now,365,False,hostname=v.hostname)
        crl_builder=(x509.CertificateRevocationListBuilder().issuer_name(intermediate.subject)
                     .last_update(now-timedelta(hours=1)).next_update(now+timedelta(days=7)))
        if v.revoked:
            revoked=(x509.RevokedCertificateBuilder().serial_number(leaf.serial_number)
                     .revocation_date(now-timedelta(minutes=1)).build())
            crl_builder=crl_builder.add_revoked_certificate(revoked)
        crl=crl_builder.sign(intermediate_key,hashes.SHA256())
    verification_time=now+timedelta(days=366) if v.expired else now
    anchor=root
    if not v.trusted:
        unrelated=rsa.generate_private_key(public_exponent=65537,key_size=2048)
        anchor=issue(name("Unrelated root"),unrelated.public_key(),name("Unrelated root"),unrelated,now,3650,True,1)
    chain_valid=False;failure="";verified_chain=[]
    try:
        verifier=PolicyBuilder().store(Store([anchor])).time(verification_time).max_chain_depth(1).build_server_verifier(x509.DNSName(v.expected_hostname))
        verified_chain=verifier.verify(leaf,[intermediate])
        chain_valid=True
    except VerificationError as error:
        failure=str(error)
    revoked=False;crl_valid=None
    if crl is not None:
        try:
            crl_valid=crl.issuer==intermediate.subject and crl.is_signature_valid(intermediate.public_key()) and crl.next_update_utc is not None and crl.last_update_utc<=verification_time<crl.next_update_utc
        except (ValueError,UnsupportedAlgorithm):
            crl_valid=False
        revoked=crl.get_revoked_certificate_by_serial_number(leaf.serial_number) is not None
    verified=chain_valid and (crl_valid is not False) and not revoked
    summary={"expected_hostname":v.expected_hostname,"verification_time":verification_time.isoformat(),"path_valid":chain_valid,
             "validated_subjects":[cert.subject.rfc4514_string() for cert in verified_chain],"failure":failure,
             "revocation_checked":crl is not None,"crl_valid":crl_valid,"leaf_revoked":revoked,
             "leaf_subject":leaf.subject.rfc4514_string(),"leaf_issuer":leaf.issuer.rfc4514_string(),
             "leaf_serial":str(leaf.serial_number),"leaf_sha256":leaf.fingerprint(hashes.SHA256()).hex(),
             "valid_from":leaf.not_valid_before_utc.isoformat(),"valid_to":leaf.not_valid_after_utc.isoformat()}
    output=result(summary,[step("Obtain a local chain","Leaf → Intermediate CA → Trusted root CA","Issue mode creates real RSA-signed X.509 certificates, with SAN, key usages and CA constraints."),
                           step("Select the trust anchor",anchor.subject.rfc4514_string(),"Trust comes from the configured root, not from the subject name or self-signature alone."),
                           step("Validate the certificate path",str(chain_valid),failure or "Signatures, issuer links, time, DNS identity, constraints and usages passed the PyCA verifier."),
                           step("Check the supplied CRL",f"checked={crl is not None}; signature/time valid={crl_valid}; revoked={revoked}"),
                           step("Certificate verdict",str(verified))])
    output.update(verified=verified,root_pem=cert_pem(root),intermediate_pem=cert_pem(intermediate),leaf_pem=cert_pem(leaf),
                  crl_pem=crl.public_bytes(serialization.Encoding.PEM).decode() if crl is not None else "")
    output["educational_note"]="Ephemeral local CAs; no certificate is installed in a trust store and no private key is returned. Revocation uses only the supplied local CRL; no OCSP or network retrieval is performed. Without a CRL, revocation is explicitly reported as unchecked."
    return output

def kdc_lab(v,operation):
    if operation not in ("demo","distribute"): raise ValueError("Use distribute.")
    if v.alice==v.bob: raise ValueError("Use two distinct employee identities.")
    key_a,key_b=hex_bytes(v.master_alice,32,"Alice master key"),hex_bytes(v.master_bob,32,"Bob master key")
    session=os.urandom(32)
    expires=v.issued_at+v.lifetime
    ticket={"alice":v.alice,"bob":v.bob,"expires":expires,"issued":v.issued_at,"request_nonce":v.request_nonce,"session_key":session.hex()}
    encode=lambda value:json.dumps(value,sort_keys=True,separators=(",",":")).encode()
    nonce_b=os.urandom(12)
    ticket_cipher=ChaCha20Poly1305(key_b).encrypt(nonce_b,encode(ticket),b"CryptoLab KDC -> Bob")
    envelope={"session_key":session.hex(),"bob":v.bob,"request_nonce":v.request_nonce,"expires":expires,"bob_ticket":ticket_cipher.hex()}
    nonce_a=os.urandom(12)
    encrypted=ChaCha20Poly1305(key_a).encrypt(nonce_a,encode(envelope),b"CryptoLab KDC -> Alice")
    opened=json.loads(ChaCha20Poly1305(key_a).decrypt(nonce_a,encrypted,b"CryptoLab KDC -> Alice"))
    supplied=ticket_cipher if not v.tamper else ticket_cipher[:-1]+bytes([ticket_cipher[-1]^1])
    bob_ticket=None
    try:
        bob_ticket=json.loads(ChaCha20Poly1305(key_b).decrypt(nonce_b,supplied,b"CryptoLab KDC -> Bob"))
    except InvalidTag:
        pass
    agreed=bob_ticket is not None and hmac.compare_digest(bytes.fromhex(opened["session_key"]),bytes.fromhex(bob_ticket["session_key"]))
    fresh=v.issued_at<=v.now<expires
    allowed=agreed and fresh and not v.replay
    recovered=None
    if allowed:
        message_nonce=os.urandom(12)
        aad=(v.alice+"|"+v.bob+"|"+v.request_nonce).encode()
        protected=ChaCha20Poly1305(session).encrypt(message_nonce,v.text.encode(),aad)
        recovered=ChaCha20Poly1305(bytes.fromhex(bob_ticket["session_key"])).decrypt(message_nonce,protected,aad).decode()
    output=result({"employees":v.employees,"pairwise_keys_without_kdc":v.employees*(v.employees-1)//2,
                   "master_keys_with_kdc":v.employees,"session_key_agreed":agreed,"session_key_fingerprint":hashlib.sha256(session).hexdigest(),
                   "ticket_ciphertext":ticket_cipher.hex(),"alice_envelope":encrypted.hex(),"ticket_fresh":fresh,"replay_rejected":v.replay,
                   "recovered_message":recovered},[
        step("Provision distinct master keys","Alice and Bob each share one master key with the KDC."),
        step("Request a session key",f"{v.alice} requests {v.bob}; request nonce={v.request_nonce}"),
        step("Generate and wrap the session key","The KDC creates a random 256-bit session key; the Bob ticket and Alice envelope are authenticated/encrypted under their separate master keys."),
        step("Open and forward the ticket",f"Bob ticket authenticated={bob_ticket is not None}; key agreement={agreed}"),
        step("Enforce validity and replay policy",f"fresh={fresh}; replay={v.replay}","Replay-cache state is an explicit simulation input; the lab does not persist identities or issued tickets."),
        step("Protect the employee message",str(allowed))],allowed,"protocol simulation with real AEAD")
    output["educational_note"]="A symmetric KDC teaching model using ChaCha20-Poly1305. It is not a deployed KDC or an exact Needham-Schroeder/Kerberos message format; no account keys are installed or persisted."
    return output

