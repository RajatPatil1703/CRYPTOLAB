import { completionDefinitions } from '../../pages/algorithms/completionDefinitions.js'
import { securityDefinitions } from '../../pages/algorithms/securityLabDefinitions.js'
export const lessons = [
  { slug: 'caesar', name: 'Caesar Cipher', description: 'Start with a shift. Discover the foundations of substitution.' },
  { slug: 'monoalphabetic', name: 'Monoalphabetic Cipher', description: 'One alphabet, scrambled. Build your own secret mapping.' },
  { slug: 'playfair', name: 'Playfair Cipher', description: 'Pair up letters and explore the keyword matrix.' },
  { slug: 'hill', name: 'Hill Cipher', description: 'Meet the mathematics behind matrix encryption.' },
  { slug: 'transposition', name: 'Transposition Cipher', description: 'Same letters, new order. Experiment with permutations.' },
  { slug: 'rc4', name: 'RC4', description: 'Follow a stream cipher, one byte at a time.' },
  { slug: 'rsa', name: 'RSA', description: 'Build a public and private key, then follow each RSA calculation.' },
  { slug: 'aes', name: 'AES', description: 'Explore AES-128 state transformations, key expansion, and round-by-round encryption.', chapter: 2 },
  { slug: 'des', name: 'DES', description: 'Explore the 16-round Data Encryption Standard Feistel network and key schedule.', chapter: 2 },
  {"slug": "diffie-hellman", "name": "Diffie-Hellman Key Exchange", "chapter": 3, "description": "Compute both public values and verify the shared secret."},
  {"slug": "elgamal", "name": "ElGamal Cryptosystem", "chapter": 3, "description": "Generate a public key, encrypt a numeric message, and recover it."},
  {"slug": "ecc", "name": "Elliptic Curve Cryptography", "chapter": 3, "description": "Explore point addition, doubling, key generation, and EC ElGamal encryption."},
  {"slug": "sha512", "name": "SHA-512", "chapter": 4, "description": "Hash a message with SHA-512 and verify an expected digest."},
  {"slug": "sha3", "name": "SHA-3 (Keccak)", "chapter": 4, "description": "Explore SHA-3 with 224-, 256-, 384-, and 512-bit digests."},
  {"slug": "mac", "name": "MAC (AES-CMAC)", "chapter": 4, "description": "Generate and verify a block-cipher message authentication code."},
  {"slug": "hmac", "name": "HMAC", "chapter": 4, "description": "Follow the inner and outer hashes of a keyed message authentication code."},
  {"slug": "rsa-signature", "name": "RSA Digital Signature", "chapter": 4, "description": "Sign with RSA-PSS and independently verify signed messages."},
  {"slug": "ecdsa", "name": "ECDSA", "chapter": 4, "description": "Create elliptic-curve signatures and detect message tampering."},
  ...securityDefinitions.map(({ slug, name, chapter, description }) => ({ slug, name, chapter, description })),
  ...completionDefinitions.map(({ slug, name, chapter, description }) => ({ slug, name, chapter, description })),
].map((lesson) => ({ ...lesson, chapter: lesson.chapter || ({ caesar: 1, monoalphabetic: 1, playfair: 1, hill: 1, transposition: 1, rc4: 2, rsa: 3 }[lesson.slug]) })).sort((left, right) => left.chapter - right.chapter)
