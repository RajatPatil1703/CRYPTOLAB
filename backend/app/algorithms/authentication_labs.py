"""Authentication and policy evaluation; no real accounts or firewall rules are changed."""
import base64
import hashlib
import hmac
import ipaddress
import os
import struct
from collections import Counter
from app.algorithms.asymmetric_labs import finish, step, is_prime

def result(summary, steps, allowed=None, mode="computation"):
    output = {"summary": summary, "implementation": mode,
              "educational_note": "Local educational computation; sample credentials and parameters are not production configuration."}
    if allowed is not None:
        output["allowed"] = allowed
        output["decision"] = "ALLOW" if allowed else "DENY"
    return finish(output, steps)

def hex_bytes(value, size=None, label="Hex value"):
    try:
        output = bytes.fromhex(value)
    except ValueError as error:
        raise ValueError(f"{label} must be hexadecimal.") from error
    if size is not None and len(output) != size:
        raise ValueError(f"{label} must contain exactly {size} bytes.")
    return output

def password_lab(v, operation):
    if operation not in ("demo", "generate", "verify"):
        raise ValueError("Use demo, generate, or verify.")
    salt = hex_bytes(v.salt, label="Salt") if v.salt else os.urandom(16)
    if not 16 <= len(salt) <= 64:
        raise ValueError("Salt must contain 16 to 64 bytes.")
    stored = hashlib.pbkdf2_hmac("sha256", v.password.encode(), salt, v.iterations, 32)
    candidate = hashlib.pbkdf2_hmac("sha256", v.candidate.encode(), salt, v.iterations, 32)
    verified = hmac.compare_digest(stored, candidate)
    return result({"scheme": "PBKDF2-HMAC-SHA256", "salt": salt.hex(), "iterations": v.iterations,
                   "derived_key": stored.hex(), "candidate_matches": verified},
                  [step("Enroll a password", f"Salt: {salt.hex()}", "Use a random salt per account; the fixed default supports reproducible classroom examples."),
                   step("Derive a stored verifier", f"PBKDF2-HMAC-SHA256, {v.iterations} iterations, 32 bytes", "Passwords themselves are not returned or logged."),
                   step("Verify a candidate", f"Constant-time comparison: {verified}")], verified)

def otp_value(secret, counter, digits, algorithm):
    digest = hmac.new(secret, struct.pack(">Q", counter), algorithm).digest()
    offset = digest[-1] & 15
    binary = int.from_bytes(digest[offset:offset+4], "big") & 0x7fffffff
    return str(binary % (10**digits)).zfill(digits), offset

def otp_lab(v, operation):
    if operation not in ("demo", "generate", "verify"):
        raise ValueError("Use generate or verify.")
    try:
        raw = v.secret.strip().replace(" ", "").upper()
        secret = base64.b32decode(raw + "="*((-len(raw)) % 8), casefold=True)
    except (ValueError, base64.binascii.Error) as error:
        raise ValueError("Secret must be valid Base32.") from error
    if not 10 <= len(secret) <= 128:
        raise ValueError("Use a secret of 10 to 128 bytes.")
    moving = v.timestamp // v.period if v.kind == "totp" else v.counter
    code, offset = otp_value(secret, moving, v.digits, v.hash_algorithm)
    verified = None
    if operation == "verify":
        if len(v.code) != v.digits or not v.code.isascii() or not v.code.isdigit():
            raise ValueError(f"Supply exactly {v.digits} ASCII digits.")
        counters = range(max(0, moving-v.window), moving+v.window+1) if v.kind == "totp" else [moving]
        matches = [hmac.compare_digest(v.code, otp_value(secret, count, v.digits, v.hash_algorithm)[0]) for count in counters]
        verified = any(matches)
    output = result({"kind": v.kind.upper(), "moving_factor": moving, "code": code,
                     "digits": v.digits, "dynamic_offset": offset, "verified": verified},
                    [step("Calculate the moving factor", f"Counter = {moving}", "TOTP uses floor(Unix time / period); HOTP uses a synchronized counter."),
                     step("Compute the keyed digest", f"HMAC-{v.hash_algorithm.upper()}(secret, 8-byte big-endian counter)"),
                     step("Dynamically truncate", f"offset = {offset}; retain a positive 31-bit value"),
                     step("Format the one-time password", code, "Verification checks the allowed time window; this stateless lab does not persist used OTPs.")])
    if verified is not None:
        output["verified"] = verified
    return output

def mfa_lab(v, operation):
    if operation not in ("demo", "verify"):
        raise ValueError("Use demo or verify.")
    otp = otp_lab(v, "verify")
    salt = b"CryptoLab-MFA-demo"
    first = hashlib.pbkdf2_hmac("sha256", v.password.encode(), salt, 100000)
    second = hashlib.pbkdf2_hmac("sha256", v.candidate.encode(), salt, 100000)
    password_ok = hmac.compare_digest(first, second)
    otp_ok = otp["verified"]
    return result({"password_factor": password_ok, "possession_factor": otp_ok, "factors_required": 2},
        [step("Verify knowledge factor", f"Password valid = {password_ok}"),
         step("Verify possession factor", f"{v.kind.upper()} valid = {otp_ok}"),
         step("Require both factors", f"{password_ok} AND {otp_ok} = {password_ok and otp_ok}", "Two passwords are not two different factor types.")], password_ok and otp_ok)

def schnorr_lab(v, operation):
    if operation not in ("demo", "verify"):
        raise ValueError("Use demo or verify.")
    p,q,g = v.p,v.q,v.g
    if not is_prime(p) or not is_prime(q) or (p-1)%q or not 1 < g < p or pow(g,q,p) != 1:
        raise ValueError("Use prime p and q, q dividing p-1, and a generator g of order q.")
    if not (1 <= v.secret < q and 1 <= v.nonce < q and 0 <= v.challenge < q):
        raise ValueError("Secret and nonce must be in [1,q-1]; challenge in [0,q-1].")
    y,t = pow(g,v.secret,p),pow(g,v.nonce,p)
    response = (v.nonce + v.challenge*v.secret)%q if v.response is None else v.response
    if not 0 <= response < q:
        raise ValueError("Response must be in [0,q-1].")
    if v.tamper:
        response = (response+1)%q
    left,right = pow(g,response,p),(t*pow(y,v.challenge,p))%p
    output = result({"public_value": y, "commitment": t, "challenge": v.challenge, "response": response,
                     "left": left, "right": right}, [
        step("Publish the public value", f"y = g^x mod p = {y}", "This is a Schnorr identification transcript over a small subgroup."),
        step("Commit", f"t = g^r mod p = {t}"),
        step("Receive a verifier challenge", f"c = {v.challenge}", "A real verifier chooses a fresh unpredictable challenge; supplied inputs support classroom arithmetic."),
        step("Respond", f"s = (r + cx) mod q = {response}"),
        step("Verify the proof equation", f"g^s = {left}; t*y^c = {right} (mod {p})", "Do not reuse the commitment nonce across challenges.")])
    output["verified"] = left == right
    return output

def validate_policy(v):
    for role, resources in v.matrix.items():
        if len(role)>128 or len(resources)>64:
            raise ValueError("Policy roles and resource counts exceed the lab limit.")
        for resource, actions in resources.items():
            if len(resource)>128 or len(actions)>16 or any(len(action)>32 for action in actions):
                raise ValueError("Policy resource or action limits exceeded.")
    if any(len(user)>128 or len(roles)>32 or any(len(role)>128 for role in roles) for user,roles in v.assignments.items()):
        raise ValueError("Assignment limits exceeded.")

def authorization_lab(v, operation, kind):
    if operation not in ("demo", "evaluate"):
        raise ValueError("Use evaluate.")
    validate_policy(v)
    roles = [v.role] if kind == "access-control" else v.assignments.get(v.user, [])
    matched = [role for role in roles if v.action in v.matrix.get(role, {}).get(v.resource, [])]
    identity_ok = v.authenticated
    conditions = {"identity_authenticated": identity_ok, "permission_granted": bool(matched), "no_explicit_deny": not v.explicit_deny}
    if kind in ("cloud-iam", "zero-trust"):
        conditions["mfa"] = v.mfa
    if kind == "zero-trust":
        conditions.update(device_compliant=v.device_compliant, risk_acceptable=v.risk < v.risk_limit)
    allowed = all(conditions.values())
    return result({"user": v.user, "roles": roles, "resource": v.resource, "action": v.action,
                   "matched_roles": matched, "checks": conditions, "access_matrix": v.matrix},
                  [step("Resolve the subject", f"{v.user}: roles {roles}"),
                   step("Evaluate permissions", f"Matching grants: {matched}", "Unknown roles/resources/actions have no grant."),
                   step("Apply conditions and deny precedence", str(conditions)),
                   step("Return the decision", "ALLOW" if allowed else "DENY", "A simplified policy evaluator, not a live cloud IAM or zero-trust deployment.")], allowed, "policy simulation")

def firewall_lab(v, operation):
    if operation not in ("demo", "evaluate"):
        raise ValueError("Use evaluate.")
    try:
        address = ipaddress.ip_address(v.source)
        networks = [ipaddress.ip_network(rule.source, strict=False) for rule in v.rules]
    except ValueError as error:
        raise ValueError("Use valid source IP addresses and CIDR networks.") from error
    steps, matched, action = [], None, v.default_action
    for index,(rule,network) in enumerate(zip(v.rules,networks)):
        matches = address.version == network.version and address in network and (rule.port is None or rule.port == v.port) and rule.protocol in ("any",v.protocol)
        steps.append(step(f"Evaluate rule {index+1}", f"{rule.source}, {rule.protocol}, port {rule.port}: match = {matches}"))
        if matches:
            matched,action = index+1,rule.action
            break
    steps.append(step("Apply first-match decision", action.upper(), "This evaluates sample packets only; it does not modify the operating-system firewall."))
    return result({"matched_rule": matched, "action": action, "default_action": v.default_action}, steps, action=="allow", "policy simulation")

def ids_lab(v, operation):
    if operation not in ("demo", "evaluate"):
        raise ValueError("Use evaluate.")
    if any(len(signature)>128 for signature in v.signatures):
        raise ValueError("Signatures must be at most 128 characters.")
    counts, alerts = Counter(), []
    for event in v.events:
        try:
            ipaddress.ip_address(event.source)
        except ValueError as error:
            raise ValueError("Event sources must be valid IP addresses.") from error
        if v.now-v.window <= event.timestamp <= v.now:
            if event.failed: counts[event.source] += 1
            if event.signature and event.signature in v.signatures:
                alerts.append({"source":event.source,"reason":"signature match","signature":event.signature})
    for source,count in sorted(counts.items()):
        if count >= v.threshold:
            alerts.append({"source":source,"reason":"failed-authentication threshold","count":count})
    return result({"failed_attempts":dict(counts),"alerts":alerts,"alert_count":len(alerts)},
                  [step("Select events in the time window", f"[{max(0,v.now-v.window)}, {v.now}]"),
                   step("Match known signatures", f"{len(v.signatures)} signatures configured"),
                   step("Count failures per source", str(dict(counts))),
                   step("Raise alerts", f"{len(alerts)} alert(s)", "Detection raises alerts; blocking would be a separate IPS or firewall action.")], mode="detection simulation")

