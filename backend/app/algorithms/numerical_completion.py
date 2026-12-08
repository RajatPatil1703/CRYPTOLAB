"""Small-number textbook RSA and explicit elliptic-curve arithmetic."""
from math import gcd
from app.algorithms.asymmetric_labs import step, is_prime, add_points, multiply_point, point_text
from app.algorithms.authentication_labs import result

NOTE="Small parameters, supplied nonces and exposed private values are for classroom arithmetic only; textbook RSA and toy curves are not secure deployment algorithms."

def numeric_keys(v,steps):
    p,q,e=v.p,v.q,v.e
    if p==q or not is_prime(p) or not is_prime(q):
        raise ValueError("p and q must be distinct primes.")
    n,phi=p*q,(p-1)*(q-1)
    if not 1<e<phi or gcd(e,phi)!=1:
        raise ValueError("Use 1 < e < phi(n), with gcd(e, phi(n)) = 1.")
    old,r=phi,e
    while r:
        quotient,remainder=divmod(old,r)
        steps.append(step("Euclidean algorithm",f"{old} = {quotient} * {r} + {remainder}"))
        old,r=r,remainder
    d=pow(e,-1,phi)
    steps.extend([step("Calculate the modulus and totient",f"n={n}; phi(n)={phi}"),
                  step("Invert the public exponent",f"d = {e}^-1 mod {phi} = {d}; e*d mod phi = {e*d%phi}")])
    return n,phi,d

def modexp(base,exponent,modulus,steps,label):
    accumulator=1
    for bit in bin(exponent)[2:]:
        squared=accumulator*accumulator%modulus
        accumulator=squared*base%modulus if bit=="1" else squared
        steps.append(step(label,f"bit={bit}; square={squared}; accumulator={accumulator}"))
    return accumulator

def numeric_rsa(v,operation):
    if operation not in ("demo","encrypt","decrypt"): raise ValueError("Use encrypt or decrypt.")
    steps=[]
    n,phi,d=numeric_keys(v,steps)
    if operation=="decrypt":
        if v.ciphertext is None or not 0<=v.ciphertext<n:
            raise ValueError("Provide ciphertext C with 0 <= C < n.")
        ciphertext=v.ciphertext
        recovered=modexp(ciphertext,d,n,steps,"Decrypt: square-and-multiply")
        matches=None
    else:
        if not 0<=v.message<n: raise ValueError("Numeric plaintext must satisfy 0 <= M < n.")
        ciphertext=modexp(v.message,v.e,n,steps,"Encrypt: square-and-multiply")
        recovered=modexp(ciphertext,d,n,steps,"Recover: square-and-multiply")
        matches=recovered==v.message
    output=result({"n":n,"phi":phi,"public_exponent":v.e,"private_exponent":d,"ciphertext":ciphertext,"recovered_message":recovered},steps)
    if matches is not None: output["matches"]=matches
    output["educational_note"]=NOTE
    return output

def numeric_rsa_signature(v,operation):
    if operation not in ("demo","sign","verify"): raise ValueError("Use sign or verify.")
    steps=[]
    if operation=="verify":
        n=v.n if v.n is not None else v.p*v.q
        if n<3 or v.e<2: raise ValueError("Use a public modulus n >= 3 and exponent e >= 2.")
        if v.signature is None or not 0<=v.signature<n: raise ValueError("Provide signature s in [0,n-1].")
        signature=v.signature
        summary={"n":n,"public_exponent":v.e}
    else:
        n,phi,d=numeric_keys(v,steps)
        if not 0<=v.digest<n: raise ValueError("The supplied textbook digest must be in [0,n-1].")
        signature=modexp(v.digest,d,n,steps,"Sign digest with d")
        summary={"n":n,"phi":phi,"public_exponent":v.e,"private_exponent":d}
    if not 0<=v.digest<n: raise ValueError("The supplied textbook digest must be in [0,n-1].")
    recovered=modexp(signature,v.e,n,steps,"Verify with public exponent e")
    verified=recovered==v.digest
    summary.update(digest=v.digest,signature=signature,recovered_digest=recovered)
    output=result(summary,[*steps,step("Compare digests",f"{recovered} == {v.digest}: {verified}")])
    output.update(verified=verified,educational_note=NOTE+" This numerical exercise signs a supplied small digest with no encoding or padding; retain the RSA-PSS lab for real signature primitives.")
    return output

def validate_curve(v):
    if v.p<5 or not is_prime(v.p): raise ValueError("p must be prime and greater than 3.")
    if not 0<=v.a<v.p or not 0<=v.b<v.p or (4*v.a**3+27*v.b**2)%v.p==0:
        raise ValueError("Use coefficients in [0,p-1] on a nonsingular curve.")

def valid_point(x,y,v,label,allow_infinity=True):
    if x is None and y is None and allow_infinity: return None
    if x is None or y is None or not 0<=x<v.p or not 0<=y<v.p or (y*y-x*x*x-v.a*x-v.b)%v.p:
        raise ValueError(f"{label} must be on the curve with coordinates in [0,p-1].")
    return (x,y)

def subgroup(v):
    validate_curve(v)
    base=valid_point(v.gx,v.gy,v,"G",False)
    if not is_prime(v.order) or multiply_point(v.order,base,v.a,v.p) is not None:
        raise ValueError("G must have the supplied prime order n.")
    return base

def point_arithmetic(v,operation):
    if operation not in ("demo","add","double","multiply"): raise ValueError("Use add, double or multiply.")
    validate_curve(v)
    p=valid_point(v.px,v.py,v,"P")
    q=valid_point(v.qx,v.qy,v,"Q") if operation in ("demo","add") else None
    steps=[step("Validate the curve and points",f"y^2=x^3+{v.a}x+{v.b} mod {v.p}; P={point_text(p)}")]
    if operation=="double": value=add_points(p,p,v.a,v.p,steps)
    elif operation=="multiply": value=multiply_point(v.scalar,p,v.a,v.p,steps)
    else: value=add_points(p,q,v.a,v.p,steps)
    steps.append(step("Result",point_text(value),"O denotes the point at infinity, the additive identity."))
    output=result({"P":p,"Q":q,"operation":operation,"scalar":v.scalar,"result_point":value},steps)
    output["educational_note"]=NOTE
    return output

def ecdh(v,operation):
    if operation not in ("demo","exchange"): raise ValueError("Use exchange.")
    base=subgroup(v)
    if not (1<=v.alice_private<v.order and 1<=v.bob_private<v.order):
        raise ValueError("Both private scalars must be in [1,n-1].")
    steps=[step("Validate subgroup",f"G={point_text(base)}; order={v.order}")]
    a=multiply_point(v.alice_private,base,v.a,v.p,steps)
    b=multiply_point(v.bob_private,base,v.a,v.p,steps)
    shared_a=multiply_point(v.alice_private,b,v.a,v.p,steps)
    shared_b=multiply_point(v.bob_private,a,v.a,v.p,steps)
    steps.append(step("Compare shared points",f"aB={point_text(shared_a)}; bA={point_text(shared_b)}","A real scheme authenticates peers and derives traffic keys with a KDF."))
    output=result({"alice_public":a,"bob_public":b,"alice_shared":shared_a,"bob_shared":shared_b},steps)
    output.update(matches=shared_a==shared_b,educational_note=NOTE)
    return output

def numeric_ecdsa(v,operation):
    if operation not in ("demo","sign","verify"): raise ValueError("Use sign or verify.")
    base=subgroup(v);n=v.order
    steps=[step("Select curve and subgroup",f"G={point_text(base)}; n={n}; digest representative z={v.digest}")]
    if operation=="verify":
        public=valid_point(v.qx,v.qy,v,"Public point Q",False)
        if multiply_point(n,public,v.a,v.p) is not None: raise ValueError("Q must be in the subgroup.")
        if v.r is None or v.s is None: raise ValueError("Provide both signature values r and s.")
        r,s=v.r,v.s
    else:
        if not (1<=v.private_key<n and 1<=v.nonce<n): raise ValueError("Private key d and nonce k must be in [1,n-1].")
        public=multiply_point(v.private_key,base,v.a,v.p,steps)
        point=multiply_point(v.nonce,base,v.a,v.p,steps)
        r=point[0]%n
        s=pow(v.nonce,-1,n)*(v.digest+r*v.private_key)%n
        if not r or not s: raise ValueError("This nonce produces a zero signature component. Choose a different nonce.")
        steps.extend([step("Generate public point",f"Q=dG={point_text(public)}"),
                      step("Compute ephemeral point",f"R=kG={point_text(point)}; r=R.x mod n={r}"),
                      step("Compute s",f"s=k^-1*(z+r*d) mod n={s}")])
    verified=False
    check_point=None
    if 1<=r<n and 1<=s<n:
        w=pow(s,-1,n);u1=v.digest*w%n;u2=r*w%n
        steps.append(step("Compute verification scalars",f"w=s^-1={w}; u1=z*w mod n={u1}; u2=r*w mod n={u2}"))
        left=multiply_point(u1,base,v.a,v.p,steps)
        right=multiply_point(u2,public,v.a,v.p,steps)
        check_point=add_points(left,right,v.a,v.p,steps)
        verified=check_point is not None and check_point[0]%n==r
    steps.append(step("Check signature",f"X={point_text(check_point)}; valid={verified}","Reject zero/out-of-range components and a verification point at infinity."))
    output=result({"public_point":public,"digest_representative":v.digest,"r":r,"s":s,"verification_point":check_point},steps)
    output.update(verified=verified,educational_note=NOTE+" Supply an already-truncated digest representative z, as in textbook exercises; this lab does not claim to perform standard hash-to-z conversion.")
    return output

