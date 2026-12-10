import { completionLabs } from './completionLabConfig.js'
import { securityLabs } from './securityLabConfig.js'
const number = (name, label, value, extra = {}) => ({ name, label, value: String(value), type: 'number', ...extra })
const text = (name, label, value = '', extra = {}) => ({ name, label, value, type: 'text', ...extra })
const area = (name, label, value = '', extra = {}) => text(name, label, value, { type: 'textarea', ...extra })
const select = (name, label, value, options) => ({ name, label, value, type: 'select', options })
const encoding = select('encoding', 'Message encoding', 'utf8', [['utf8', 'UTF-8 text'], ['hex', 'Hexadecimal bytes']])
const message = area('text', 'Message (empty messages are supported)', 'abc', { optional: true, maxLength: 65536 })
const keyEncoding = select('key_encoding', 'Key encoding', 'utf8', [['utf8', 'UTF-8 text'], ['hex', 'Hexadecimal bytes']])
const verifyOnly = (values, operation) => operation === 'verify'
const signingOnly = (values, operation) => operation === 'sign'
const decryptOnly = (values, operation) => operation === 'decrypt'
const encryptOnly = (values, operation) => operation !== 'decrypt'
const hashInstructions = [
  ['Enter a message', 'Use UTF-8 text or hexadecimal bytes. An empty message is also valid.'],
  ['Choose the output', 'Select the digest size where available. Paste an expected digest to test integrity.'],
  ['Hash and compare', 'Run the lab and inspect the digest and processing workflow in the terminal.'],
]
const signatureFields = [
  message, encoding,
  area('verification_text', 'Optional different message to verify (tampering test)', '', { optional: true, includeEmpty: false, maxLength: 65536, show: signingOnly }),
  area('signature', 'Signature (hexadecimal)', '', { show: verifyOnly, maxLength: 2048 }),
  area('public_key', 'Public key (PEM)', '', { show: verifyOnly, maxLength: 8192 }),
]
const signatureInstructions = [
  ['Write the message', 'Choose Sign to generate a fresh signing key and sign the message bytes.'],
  ['Test authenticity', 'Optionally enter a different verification message to demonstrate tampering.'],
  ['Verify independently', 'Select Verify. The last signature and public key are copied into the verification inputs.'],
]
export const chapterLabs = {
  'diffie-hellman': {
    title: 'Diffie-Hellman Key Exchange', chapter: 3, operations: [['demo', 'Exchange & derive secret']],
    intro: 'Establish the same secret on two sides of a public channel using modular exponentiation.',
    theory: ['Alice and Bob agree on a prime p and primitive root g. Each keeps a private exponent and exchanges only a public value. Raising the other party’s public value to the private exponent yields the same secret.',
      'The small fields in this lab expose the arithmetic. Unauthenticated Diffie-Hellman does not establish who is on the other end: authenticate the exchange with a trusted signature or certificate.',
      'Key distribution connects the mathematics to identities. Shared symmetric keys require a trusted delivery channel or key-distribution center; public keys can be announced, placed in trusted directories, or bound to identities by certificates. A PKI manages issuance, trust, expiry, and revocation.'],
    formulas: ['A = g^a mod p', 'B = g^b mod p', 'K_A = B^a mod p = A^b mod p = K_B'],
    fields: [number('p', 'Prime modulus p', 23), number('g', 'Primitive root g', 5), number('alice_private', 'Alice’s private exponent a', 6), number('bob_private', 'Bob’s private exponent b', 15)],
    instructions: [['Choose public parameters', 'Enter a prime p and a primitive root g.'], ['Set private exponents', 'Choose a and b between 1 and p − 2.'], ['Compare the secrets', 'Compute A, B, and both copies of K.']],
    tip: 'Keep p = 23 and g = 5. Change Alice’s private exponent and compare both public values and secrets.',
  },
  elgamal: {
    title: 'ElGamal Cryptosystem', chapter: 3, operations: [['demo', 'Encrypt & recover'], ['decrypt', 'Decrypt a ciphertext pair']],
    intro: 'Follow key generation, encryption, and recovery of a numeric message.',
    theory: ['ElGamal uses the discrete-logarithm problem. The public key y = g^x mod p allows a sender to mask a message using an ephemeral exponent k. The receiver’s private exponent x recovers the mask.',
      'This is a numeric textbook demonstration with deliberately small parameters. A real sender chooses a fresh unpredictable k for every message; textbook ElGamal does not authenticate ciphertext.'],
    formulas: ['y = g^x mod p', 'c1 = g^k mod p; c2 = M · y^k mod p', 'M = c2 · (c1^x)^−1 mod p'],
    fields: [number('p', 'Prime modulus p', 23), number('g', 'Primitive root g', 5), number('private_key', 'Receiver’s private exponent x', 6),
      number('message', 'Numeric message M (0 ≤ M < p)', 10, { show: encryptOnly }), number('k', 'Ephemeral exponent k (educational input)', 3, { show: encryptOnly }),
      number('c1', 'Ciphertext c1', 10, { show: decryptOnly }), number('c2', 'Ciphertext c2', 14, { show: decryptOnly })],
    instructions: [['Set the group and key', 'Enter a prime p, primitive root g, and receiver’s private exponent.'], ['Supply a message or ciphertext', 'Encrypt a number smaller than p, or enter c1 and c2 to decrypt.'], ['Follow the mask', 'Inspect the public key, ciphertext pair, and recovered message.']],
    tip: 'The syllabus example p = 23, g = 5, x = 6, M = 10, k = 3 produces (10, 14).',
  },
  ecc: {
    title: 'Elliptic Curve Cryptography', chapter: 3, operations: [['demo', 'Encrypt & recover a point'], ['decrypt', 'Decrypt ciphertext points']],
    intro: 'Explore finite-field point arithmetic and an EC ElGamal encryption round trip.',
    theory: ['An elliptic curve over a prime field satisfies y² = x³ + ax + b mod p. Point addition and doubling build scalar multiplication; the public key Q = dG is a multiple of a chosen base point.',
      'EC ElGamal encrypts a point M as C1 = kG and C2 = M + kQ. Decryption subtracts dC1. This lab accepts an existing message point rather than inventing a text-to-curve mapping.',
      'The curve must be nonsingular and G must have the supplied prime order. The point at infinity O is the group identity. Small educational curves are separate from the standard P-256/P-384 curves used in the ECDSA lab.'],
    formulas: ['Q = dG', 'λ = (y2 − y1)/(x2 − x1), or (3x1² + a)/(2y1), mod p', 'x3 = λ² − x1 − x2; y3 = λ(x1 − x3) − y1 (mod p)', '(C1, C2) = (kG, M + kQ); M = C2 − dC1'],
    fields: [number('p', 'Prime field p', 17), number('a', 'Curve coefficient a', 2), number('b', 'Curve coefficient b', 2), number('gx', 'Base point G.x', 5), number('gy', 'Base point G.y', 1), number('order', 'Prime order n of G', 19), number('private_key', 'Private scalar d', 5),
      number('k', 'Ephemeral scalar k', 3, { show: encryptOnly }), number('mx', 'Message point M.x', 6, { show: encryptOnly }), number('my', 'Message point M.y', 3, { show: encryptOnly }),
      number('c1x', 'C1.x', 10, { show: decryptOnly }), number('c1y', 'C1.y', 6, { show: decryptOnly }),
      number('c2x', 'C2.x (leave both C2 fields empty for O)', 6, { show: decryptOnly, optional: true, nullWhenEmpty: true }),
      number('c2y', 'C2.y', 14, { show: decryptOnly, optional: true, nullWhenEmpty: true })],
    instructions: [['Define the curve', 'Set p, a, b, a base point, and its prime order.'], ['Choose a key and message point', 'Use a private scalar and ephemeral scalar below the point order.'], ['Inspect the group operations', 'Run the lab, inspect the point plot, and step through addition and doubling.']],
    tip: 'On the default curve, 2G = (6, 3). The default key d = 5 gives Q = (9, 16).',
  },
  sha512: {
    title: 'SHA-512', chapter: 4, operations: [['hash', 'Compute digest'], ['verify', 'Verify an expected digest']],
    intro: 'Compute a 512-bit message digest and test whether bytes have changed.',
    theory: ['SHA-512 is a SHA-2 hash function with a 512-bit output. It pads the message, processes 1024-bit blocks, and maintains eight 64-bit chaining words through 80 rounds per block.',
      'The trace shows real byte counts, padding lengths, block counts, and the final digest. Internal compression is performed by Python hashlib; the trace does not fabricate internal round states.',
      'Hashes support file-integrity checks, content fingerprints, and signature preprocessing. An unkeyed hash cannot authenticate its sender: an attacker who can replace both a file and its digest can still fool an unchecked comparison.'],
    formulas: ['L = input length in bits', 'M || 1 || 0^k || [L]128, padded to a multiple of 1024 bits', 'digest = H0 || H1 || ... || H7 (512 bits)'],
    fields: [message, encoding, text('expected_digest', 'Expected hexadecimal digest', '', { optional: true, requiredFor: 'verify', maxLength: 256 })],
    instructions: hashInstructions, tip: 'Hash “abc”, then “abd”. The digest changes even though only one input byte changed.',
  },
  sha3: {
    title: 'SHA-3 (Keccak)', chapter: 4, operations: [['hash', 'Compute digest'], ['verify', 'Verify an expected digest']],
    intro: 'Explore the absorb-and-squeeze structure of standardized SHA-3.',
    theory: ['SHA-3 uses a 1600-bit Keccak sponge state split into rate and capacity. Padded message blocks are absorbed at the rate, the Keccak-f permutation mixes the state, and digest bits are squeezed out.',
      'Choose SHA3-224, SHA3-256, SHA3-384, or SHA3-512. The lab uses standardized SHA-3 domain separation, which differs from original Keccak digests used by some applications.',
      'Hashlib computes the real digest. The workflow trace explains the state size, rate, capacity, and padding without claiming to expose internal permutation states.'],
    formulas: ['state size = rate + capacity = 1600 bits', 'capacity = 2 × digest bits', 'Absorb padded input → Keccak-f[1600] → Squeeze digest'],
    fields: [message, encoding, select('bits', 'Digest size', '256', [['224', 'SHA3-224'], ['256', 'SHA3-256'], ['384', 'SHA3-384'], ['512', 'SHA3-512']]), text('expected_digest', 'Expected hexadecimal digest', '', { optional: true, requiredFor: 'verify', maxLength: 256 })],
    instructions: hashInstructions, tip: 'Compare SHA3-256 and SHA3-512. Their capacity and rate change along with the output size.',
  },
  mac: {
    title: 'MAC · AES-CMAC', chapter: 4, operations: [['generate', 'Generate a tag'], ['verify', 'Verify a received tag']],
    intro: 'Authenticate message bytes using a shared AES key.',
    theory: ['A message authentication code binds a message to a shared secret. Both parties can generate and verify tags; outsiders without the secret should not be able to forge them.',
      'MAC names a family of constructions, not a single algorithm. This lab demonstrates AES-CMAC as a concrete block-cipher MAC. HMAC is provided as its own separate lab.',
      'AES-CMAC derives subkeys, processes 128-bit blocks, and handles a complete final block differently from an incomplete or empty one. It produces a 128-bit tag regardless of AES key length.'],
    formulas: ['L = AES_K(0^128); derive K1 and K2 in GF(2^128)', 'Complete last block XOR K1; otherwise pad and XOR K2', 'Tag = AES_K(chained final block)'],
    fields: [message, encoding, text('key', 'Shared key (16, 24, or 32 bytes)', '2b7e151628aed2a6abf7158809cf4f3c'), { ...keyEncoding, value: 'hex' }, text('expected_tag', 'Expected hexadecimal authentication tag', '', { optional: true, requiredFor: 'verify', maxLength: 256 })],
    instructions: [['Enter message bytes', 'Use text or hexadecimal, including an empty message.'], ['Provide a shared AES key', 'Use 16, 24, or 32 bytes. Hex encoding requires two digits per byte.'], ['Generate or verify a tag', 'Copy the tag, change the message, and verify the old tag to detect tampering.']],
    tip: 'With the default key and an empty message, the RFC 4493 tag begins bb1d6929.',
  },
  hmac: {
    title: 'HMAC', chapter: 4, operations: [['generate', 'Generate a tag'], ['verify', 'Verify a received tag']],
    intro: 'Follow a keyed hash through its inner and outer digest computations.',
    theory: ['HMAC combines a secret key with a cryptographic hash using distinct inner and outer pads. This avoids the problems of simply concatenating a key and message into a raw hash.',
      'The lab supports SHA-256, SHA-512, SHA3-256, and SHA3-512. Keys longer than the hash block size are hashed first; shorter keys are zero-padded to the block size.',
      'A valid HMAC supports message integrity and shared-key authentication. Since both participants know the key, it does not provide the public verification or non-repudiation associated with digital signatures.'],
    formulas: ['K0 = normalized key', 'inner = H((K0 XOR ipad) || M)', 'HMAC = H((K0 XOR opad) || inner)'],
    fields: [message, encoding, text('key', 'Shared secret key', 'secret'), keyEncoding, select('hash_algorithm', 'Underlying hash', 'sha512', [['sha256', 'SHA-256'], ['sha512', 'SHA-512'], ['sha3_256', 'SHA3-256'], ['sha3_512', 'SHA3-512']]), text('expected_tag', 'Expected hexadecimal authentication tag', '', { optional: true, requiredFor: 'verify', maxLength: 256 })],
    instructions: [['Set the message and secret', 'Choose encodings for both message and key.'], ['Choose a hash', 'Inspect how the hash block size affects key normalization.'], ['Authenticate the message', 'Generate a tag, or paste a received tag to verify it.']],
    tip: 'Generate a tag, switch to Verify, and change one character of the message. The old tag should fail.',
  },
  'rsa-signature': {
    title: 'RSA Digital Signature', chapter: 4, operations: [['sign', 'Sign & verify'], ['verify', 'Verify with a public key']],
    intro: 'Sign message bytes with RSA-PSS and verify them independently.',
    theory: ['Digital signatures use a private key to sign and the corresponding public key to verify. RSA signing is a separate operation from RSA encryption and requires an appropriate encoding scheme.',
      'This lab uses the cryptography library for RSA-PSS with SHA-256, MGF1-SHA256, and a 32-byte salt. Choose a 2048- or 3072-bit signing key. Each signing run creates a fresh ephemeral key; only the public key is returned.',
      'X.509 certificates bind a public key to an identity under a certificate authority’s signature. Trust also requires checking the issuer chain, validity, intended key usage, and revocation. A mathematical signature check alone does not establish an identity.',
      'Signatures can authenticate software releases, documents, and certificates. Verification requires trusted public-key distribution and careful private-key custody.'],
    formulas: ['h = SHA-256(M)', 'EM = PSS-ENCODE(h, random salt)', 'Signature: s = EM^d mod n; verification uses (e, n)'],
    fields: [select('key_size', 'RSA key size', '2048', [['2048', '2048 bits'], ['3072', '3072 bits']]), ...signatureFields],
    instructions: signatureInstructions, tip: 'Sign once, switch to Verify, then change the message without changing the signature or public key.',
  },
  ecdsa: {
    title: 'ECDSA', chapter: 4, operations: [['sign', 'Sign & verify'], ['verify', 'Verify with a public key']],
    intro: 'Generate and verify elliptic-curve digital signatures.',
    theory: ['ECDSA combines elliptic-curve arithmetic with a message hash. A signature is a pair of integers (r, s), encoded as DER in this lab.',
      'This lab uses fresh P-256 or P-384 signing keys and SHA-256 through the cryptography library. The library handles nonce generation; nonce reuse can expose the private key.',
      'The workflow displays the public point, digest, DER signature, and decoded r and s. No private key or nonce is returned. Public keys still need an authenticated identity binding, such as a validated certificate.'],
    formulas: ['Q = dG; z = hash of the message', 'R = kG; r = R.x mod n; s = k^−1(z + rd) mod n', 'w = s^−1; X = (zw)G + (rw)Q; verify X.x mod n = r'],
    fields: [select('curve', 'Signing curve', 'P-256', [['P-256', 'P-256'], ['P-384', 'P-384']]), ...signatureFields],
    instructions: signatureInstructions, tip: 'Compare the DER signature and public-key sizes with the RSA signature lab.',
  },
}

export function initialValues(config) {
  return Object.fromEntries(config.fields.map((field) => [field.name, field.value]))
}


Object.assign(chapterLabs, securityLabs, completionLabs)

export function buildLabInputs(fields, values, operation) {
  const inputs = {}
  for (const field of fields) {
    const value = values[field.name]
    if (field.nullWhenEmpty && value === '') { inputs[field.name] = null; continue }
    if (field.optional && !field.includeEmpty && value === '' && field.name !== 'text') continue
    if (field.type === 'json') {
      try { inputs[field.name] = JSON.parse(value) }
      catch { throw new Error(field.label + ' must contain valid JSON.') }
    } else if (field.valueType === 'boolean') inputs[field.name] = value === 'true'
    else if (field.type === 'number' || field.valueType === 'number' || field.name === 'bits' || field.name === 'key_size') inputs[field.name] = Number(value)
    else inputs[field.name] = value
  }
  return inputs
}
