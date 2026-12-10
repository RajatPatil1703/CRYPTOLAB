import { completionDefinitions } from './completionDefinitions.js'
const t=(name,label,value='',extra={})=>({name,label,value,type:'text',...extra})
const a=(name,label,value='',extra={})=>t(name,label,value,{type:'textarea',...extra})
const n=(name,label,value,extra={})=>({name,label,value:String(value),type:'number',min:0,max:1000000,...extra})
const j=(name,label,value)=>t(name,label,JSON.stringify(value),{type:'json',maxLength:4096})
const f=(name,label,value=false)=>({name,label,value:String(value),type:'select',options:[['true','Yes'],['false','No']],valueType:'boolean'})
const signing=(v,op)=>op!=='verify'
const verifying=(v,op)=>op==='verify'
const encrypting=(v,op)=>op!=='decrypt'
const decrypting=(v,op)=>op==='decrypt'
const fieldsRSA=[n('p','Prime p',5,{show:signing}),n('q','Prime q',11,{show:signing}),n('e','Public exponent e',3,{max:1000000000000})]
const curve=[n('p','Prime field p',17),n('a','Curve coefficient a',2),n('b','Curve coefficient b',2),n('gx','Base point G.x',5),n('gy','Base point G.y',1),n('order','Prime order n of G',19)]
const opLabels={encrypt:'Encrypt & recover',decrypt:'Decrypt',analyze:'Analyze',generate:'Generate keystream',trace:'Trace computation',sign:'Sign & verify',verify:'Verify supplied values',add:'P + Q',double:'2P',multiply:'Scalar × P',exchange:'Exchange public points',issue:'Issue & verify certificates',distribute:'Distribute a session key'}
const meta=Object.fromEntries(completionDefinitions.map(d=>[d.slug,d]))
function lab(slug,fields,theory,formulas,extra={}){
 const d=meta[slug]
 return {title:d.name,chapter:d.chapter,category:d.category,intro:d.description,fields,theory,formulas,
 operations:d.operations.map(op=>[op,opLabels[op]]),
 hint:'Textbook arithmetic and local educational exercises. Small fields, obsolete ciphers and supplied private values are not production cryptography.',
 instructions:[['Choose the parameters','Use the supplied syllabus example, or enter your own valid values.'],['Run the computation','Inspect the result and follow the actual calculations in the terminal.'],['Compare or reverse','Change an input, verify a supplied value, or select decryption where available.']],
 tip:'Keep the example inputs for a reproducible starting point, then change one parameter at a time.',...extra}
}
export const completionLabs={
 columnar:lab('columnar',[a('text','Plaintext or ciphertext','CRYPTOGRAPHY',{maxLength:4096}),t('keyword','Column-order keyword','SECURITY',{maxLength:32})],
 ['Keyword columnar transposition writes letters into rows and reads columns in alphabetical keyword order. Repeated keyword letters retain left-to-right ordering.','This lab retains an incomplete last row without padding. Decryption uses the original column heights rather than treating every column as equally long.'],
 ['Order columns by (keyword letter, original position).','Encrypt: fill rows, read sorted columns. Decrypt: reconstruct columns, read rows.'],
 {prefill:(r,op)=>op==='decrypt'&&r?.summary?.output_text?{text:r.summary.output_text}:{},copyValue:r=>r.summary.output_text}),
 'double-transposition':lab('double-transposition',[a('text','Plaintext or ciphertext','WE ARE ALL TOGETHER',{maxLength:4096}),n('rows','Rows per grid',4,{min:1,max:12}),n('columns','Columns per grid',4,{min:1,max:12}),j('row_order','Source row order (JSON, 1-based)',[2,4,1,3]),j('column_order','Source column order (JSON, 1-based)',[3,1,2,4])],
 ['This follows the syllabus exercise: permute the rows and columns of each fixed-size grid, then read the result row by row. Each supplied order selects source positions.','Encryption fills incomplete grids with X. Decryption retains fillers because a final X might have been part of the original message. This differs from applying two keyword-columnar ciphers consecutively.'],
 ['Output[i,j] = Input[row_order[i], column_order[j]]','Decryption assigns each output position back to its original coordinates.'],
 {prefill:(r,op)=>op==='decrypt'&&r?.summary?.output_text?{text:r.summary.output_text}:{},copyValue:r=>r.summary.output_text}),
 'caesar-analysis':lab('caesar-analysis',[a('text','Intercepted ciphertext','CSYEVIXIVQMREXIH',{maxLength:32768})],
 ['A Caesar key can be searched exhaustively. This lab lists all 26 shifts, including the identity, and ranks candidates with an English chi-square heuristic.','Scoring does not guarantee the plaintext. Short messages, proper names and non-English text can rank poorly; inspect the complete candidate list.'],
 ['Candidate_k[i] = (ciphertext[i] − k) mod 26','Chi-square = sum((observed − expected)^2 / expected)'],
 {tip:'The syllabus ciphertext uses shift 4. Compare the readable candidate with the statistical ranking.'}),
 'frequency-analysis':lab('frequency-analysis',[a('text','Text to analyze','Q Q Q Q Q T T A B C D E E E',{maxLength:32768})],
 ['Monoalphabetic substitution preserves letter-frequency patterns. Count letters and common digraphs, then form hypotheses such as a frequent ciphertext Q representing plaintext E.','This tool reports observations and an English reference distribution. It does not automatically solve arbitrary substitutions or prove any particular mapping.'],
 ['Observed percentage = count(letter) / total English letters × 100']),
 a51:lab('a51',[t('key','64-bit key (hex)','1223456789abcdef',{maxLength:16}),n('frame','22-bit GSM COUNT (decimal)',308,{max:4194303}),a('text','Optional message (maximum 14 UTF-8 bytes)','Hello, GSM!',{optional:true,maxLength:14,show:encrypting}),t('ciphertext','Ciphertext (hex)','',{show:decrypting,maxLength:28})],
 ['A5/1 combines 19-, 22- and 23-bit linear-feedback shift registers using majority-controlled clocking. Key bits and a 22-bit frame COUNT initialize the registers before 100 discarded cycles.','The lab generates 114 downlink and 114 uplink bits and exposes every clock decision. The last packed hex byte has only two valid bits. A message is limited to 14 bytes within the downlink burst.','A5/1 is obsolete and vulnerable. The numeric input is the 22-bit COUNT, not an absolute GSM frame number; supplied values support reference-test arithmetic.'],
 ['Majority of R1[8], R2[10], R3[10] selects which registers clock.','Keystream bit = R1[18] XOR R2[21] XOR R3[22].'],
 {prefill:(r,op)=>op==='decrypt'&&r?.summary?{ciphertext:r.summary.output_hex}:{},copyValue:r=>r.summary.output_hex,
 tip:'The default key and COUNT 308 produce downlink 534eaa582fe8151ab6e1855a728c00.'}),
 'rc4-ksa':lab('rc4-ksa',[n('size','State size N',4,{min:2,max:256}),j('key','Key values (JSON, each 0 through N−1)',[2,1,3,0]),j('initial_state','Initial permutation (JSON)',[0,1,2,3]),n('output_count','Number of PRGA output symbols',8,{max:256})],
 ['RC4 key scheduling swaps entries in a permutation using the key and running index j. This parameterized model supports the four-element KSA exercise from the syllabus.','PRGA continues from the scheduled state. With N smaller than 256, outputs are symbols modulo N rather than standard RC4 bytes. RC4 is obsolete.'],
 ['KSA: j = (j + S[i] + K[i mod key length]) mod N; swap S[i],S[j]','PRGA: update i,j, swap, then output S[(S[i]+S[j]) mod N].']),
 'rsa-numeric':lab('rsa-numeric',[n('p','Prime p',5),n('q','Prime q',11),n('e','Public exponent e',3,{max:1000000000000}),n('message','Numeric plaintext M',9,{show:encrypting,max:1000000000000}),n('ciphertext','Numeric ciphertext C',14,{show:decrypting,max:1000000000000})],
 ['This textbook mode accepts a numeric block smaller than n, so it can reproduce small-prime exam questions without UTF-8 encoding restrictions.','It shows the Euclidean algorithm, modular inverse and actual square-and-multiply steps. Textbook RSA without padding is for arithmetic only; the original byte-based RSA lab remains available.'],
 ['n=pq; phi=(p−1)(q−1); d=e^−1 mod phi','C=M^e mod n; M=C^d mod n'],
 {prefill:(r,op)=>op==='decrypt'&&r?.summary?{ciphertext:String(r.summary.ciphertext)}:{},copyValue:r=>String(r.summary.ciphertext),
 tip:'p=5, q=11, e=3 gives d=27 and encrypts M=9 to C=14. Also try p=11, q=17, e=7, M=8.'}),
 'ecc-arithmetic':lab('ecc-arithmetic',[n('p','Prime field p',17),n('a','Coefficient a (mod p)',1),n('b','Coefficient b (mod p)',7),n('px','P.x (empty pair means infinity)',2,{optional:true,nullWhenEmpty:true}),n('py','P.y',0,{optional:true,nullWhenEmpty:true}),n('qx','Q.x (empty pair means infinity)',1,{optional:true,nullWhenEmpty:true,show:(v,op)=>op==='add'}),n('qy','Q.y',3,{optional:true,nullWhenEmpty:true,show:(v,op)=>op==='add'}),n('scalar','Nonnegative scalar',2,{show:(v,op)=>op==='multiply'})],
 ['Select points on any bounded nonsingular short-Weierstrass curve over a prime field. Add P and Q, double P, or multiply P by a scalar.','The point at infinity is the group identity. Leave both coordinates of a point empty to select it. The model-paper curve y²=x³+x+7 mod 17 includes P=(2,0) and Q=(1,3).'],
 ['lambda=(y2−y1)/(x2−x1), or (3x1²+a)/(2y1), mod p','x3=lambda²−x1−x2; y3=lambda(x1−x3)−y1 mod p'],
 {tip:'The default P+Q is (6,12). Doubling P=(2,0) gives the point at infinity.'}),
 ecdh:lab('ecdh',[...curve,n('alice_private','Alice private scalar',5),n('bob_private','Bob private scalar',7)],
 ['ECDH publishes multiples of a base point and obtains the same shared point on both sides. The base point must have the supplied prime order, with private scalars from 1 through n−1.','These are small teaching curves, not production keys. Real deployments authenticate the public keys and apply a key derivation function to the agreed secret.'],
 ['A=aG; B=bG','Alice: S=aB; Bob: S=bA; both equal abG']),
 x509:lab('x509',[t('hostname','Certificate DNS name','server.example',{maxLength:253,show:signing}),t('expected_hostname','Expected server DNS name','server.example',{maxLength:253}),n('now','Verification Unix time (UTC)',1735689600,{max:4102444800}),f('expired','Verify 366 days after this time?'),f('trusted','Trust the issuing root?',true),{...f('revoked','Revoke the issued leaf in the signed CRL?',false),show:signing},a('root_pem','Trusted root certificate (PEM)','',{show:verifying,maxLength:8192}),a('intermediate_pem','Intermediate certificate (PEM)','',{show:verifying,maxLength:8192}),a('leaf_pem','Server certificate (PEM)','',{show:verifying,maxLength:8192}),a('crl_pem','Optional signed CRL (PEM)','',{optional:true,show:verifying,maxLength:16384})],
 ['Issue mode creates real RSA-signed root, intermediate and leaf certificates plus a signed local revocation list. Keys are ephemeral and private key material is not returned.','Verification uses the PyCA certificate-path verifier for signatures, issuer links, time, DNS SAN, CA constraints and key usages. A supplied CRL is checked for signature, issuer, freshness and the leaf serial.','No certificate is installed and no OCSP or network retrieval takes place. If no CRL is supplied, revocation is explicitly shown as unchecked. This is local validation, not a browser-trust deployment.'],
 ['Leaf → intermediate CA → configured trust anchor','Accept only a valid path and acceptable local revocation status.'],
 {hint:'Real local X.509 certificates, path verification and signed CRL checks; no system trust store is changed.',
 prefill:(r,op)=>op==='verify'&&r?Object.fromEntries(['root_pem','intermediate_pem','leaf_pem','crl_pem'].map(k=>[k,r[k]])):{},copyValue:r=>r.leaf_pem,
 tip:'Issue a chain, switch to Verify, then change the expected DNS name. Also test expiry, an unrelated trust root, and revocation.'}),
 kdc:lab('kdc',[t('alice','Initiator identity','alice'),t('bob','Recipient identity','bob'),n('employees','Number of employees',100,{min:2}),t('master_alice','Alice/KDC 256-bit master key (hex)','000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f',{maxLength:64}),t('master_bob','Bob/KDC 256-bit master key (hex)','202122232425262728292a2b2c2d2e2f303132333435363738393a3b3c3d3e3f',{maxLength:64}),a('text','Session message','Private employee message',{optional:true,maxLength:8192}),t('request_nonce','Request nonce','example-request-01'),n('issued_at','Issue time',0,{max:4102444800}),n('now','Current simulation time',60,{max:4102444800}),n('lifetime','Ticket lifetime',300,{min:1,max:86400}),f('tamper','Alter the Bob ticket?'),f('replay','Present a replayed request?')],
 ['A KDC reduces the need to provision a different long-term key for every pair of employees. Each employee instead shares a master key with the trusted center.','The center wraps a random session key in separate authenticated envelopes for Alice and Bob using ChaCha20-Poly1305. The lab checks ticket integrity, validity and a modelled replay condition before delivering a protected message.','This is an educational protocol model, not a running KDC or an exact Kerberos/Needham-Schroeder exchange. Master keys, identities and replay state are not persisted.'],
 ['Pairwise long-term keys: N(N−1)/2','KDC master keys: N; issue short-lived session keys per communication']),
 'rsa-signature-numeric':lab('rsa-signature-numeric',[...fieldsRSA,n('n','Public modulus n',55,{show:verifying,max:1000000000000}),n('digest','Supplied numeric digest M',9,{max:1000000000000}),n('signature','Signature s',4,{show:verifying,max:1000000000000})],
 ['Reproduce the exam example by signing a supplied small digest with textbook RSA. Sign mode derives d from p, q and e; Verify mode needs only n, e, the digest and signature.','There is no message encoding, hashing or padding here. This numerical exercise is separate from the real RSA-PSS signature lab.'],
 ['s = M^d mod n','Verify: s^e mod n equals the supplied digest M'],
 {prefill:(r,op)=>op==='verify'&&r?.summary?{signature:String(r.summary.signature),n:String(r.summary.n)}:{},copyValue:r=>String(r.summary.signature),
 tip:'p=5, q=11, e=3, M=9 gives d=27 and signature s=4.'}),
 'ecdsa-numeric':lab('ecdsa-numeric',[...curve,n('private_key','Private scalar d',7,{show:signing}),n('nonce','Signing nonce k',3,{show:signing}),n('digest','Supplied digest representative z',9),n('qx','Public point Q.x',0,{show:verifying}),n('qy','Public point Q.y',6,{show:verifying}),n('r','Signature r',10,{show:verifying}),n('s','Signature s',1,{show:verifying})],
 ['This numerical ECDSA exercise exposes the ephemeral point, modular inverse, r and s, then the public verification scalars and point. Supply the small digest representative z directly.','Small curves and chosen nonces are for arithmetic only. Never reuse a nonce in real ECDSA; use the existing library-backed P-256/P-384 lab for real signature primitives.'],
 ['Q=dG; R=kG; r=R.x mod n; s=k^−1(z+rd) mod n','w=s^−1; u1=zw mod n; u2=rw mod n; verify (u1G+u2Q).x mod n = r'],
 {prefill:(r,op)=>op==='verify'&&r?.summary?{r:String(r.summary.r),s:String(r.summary.s),qx:String(r.summary.public_point[0]),qy:String(r.summary.public_point[1])}:{},
 tip:'With the default curve, d=7, k=3 and z=9 give Q=(0,6) and signature (10,1).'}),
 'sha512-trace':lab('sha512-trace',[a('text','UTF-8 message (at most 4096 bytes)','abc',{optional:true,maxLength:4096}),n('trace_block','Block to trace (zero-based)',0,{max:32})],
 ['This SHA-512 lab computes its own padding, schedule expansion and compression, rather than asking hashlib for hidden intermediate states. Every message block contributes to the digest.','Select one block to inspect its 80 schedule words, 64 expansion calculations, all 80 actual working-register states, and feed-forward chaining. The implementation is checked independently against hashlib and published digests.','Initial values and round constants are derived exactly from the fractional square/cube roots of primes, as specified in FIPS 180-4.'],
 ['W[t] = sigma1(W[t−2]) + W[t−7] + sigma0(W[t−15]) + W[t−16] mod 2^64','T1 = h + Sigma1(e) + Ch(e,f,g) + K[t] + W[t]','T2 = Sigma0(a) + Maj(a,b,c); feed forward after 80 rounds'],
 {hint:'An explicit SHA-512 reference calculation with real selected-block schedule and round states.',tip:'For abc, inspect block 0. A 112-byte input requires two padded blocks; choose block 1 to trace the second.'}),
}

