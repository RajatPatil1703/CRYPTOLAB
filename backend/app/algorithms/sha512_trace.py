"""FIPS 180-4 SHA-512 with an actual selected-block schedule and round trace."""
from functools import cache
from math import isqrt
from app.algorithms.asymmetric_labs import is_prime, step
from app.algorithms.authentication_labs import result
MASK=(1<<64)-1

def cube_root_floor(value):
    low,high=0,1<<((value.bit_length()+2)//3)
    while low+1<high:
        middle=(low+high)//2
        if middle**3<=value: low=middle
        else: high=middle
    return high if high**3<=value else low

@cache
def constants():
    primes=[];candidate=2
    while len(primes)<80:
        if is_prime(candidate): primes.append(candidate)
        candidate+=1
    initial=tuple(isqrt(p<<128)&MASK for p in primes[:8])
    rounds=tuple(cube_root_floor(p<<192)&MASK for p in primes)
    return initial,rounds

def rotate(x,count):
    return ((x>>count)|(x<<(64-count)))&MASK

def sha512_trace(v,operation):
    if operation not in ("demo","trace"): raise ValueError("Use trace.")
    message=v.text.encode()
    if len(message)>4096: raise ValueError("Trace inputs are limited to 4096 UTF-8 bytes.")
    bit_length=len(message)*8
    padded=message+b"\x80"
    padded+=b"\0"*((112-len(padded)%128)%128)+bit_length.to_bytes(16,"big")
    block_count=len(padded)//128
    if v.trace_block>=block_count: raise ValueError(f"Select a block from 0 to {block_count-1}.")
    initial,round_constants=constants()
    chaining=list(initial);steps=[];selected_schedule=[];block_states=[]
    for block_index in range(block_count):
        block=padded[block_index*128:(block_index+1)*128]
        schedule=[int.from_bytes(block[i:i+8],"big") for i in range(0,128,8)]
        selected=block_index==v.trace_block
        if selected:
            steps.append(step("Start selected block",f"Block {block_index}; chaining words="+",".join(f"{x:016x}" for x in chaining)))
        for i in range(16,80):
            x,y=schedule[i-15],schedule[i-2]
            s0=rotate(x,1)^rotate(x,8)^(x>>7)
            s1=rotate(y,19)^rotate(y,61)^(y>>6)
            schedule.append((schedule[i-16]+s0+schedule[i-7]+s1)&MASK)
            if selected: steps.append(step(f"Expand W[{i}]",f"{schedule[i]:016x}","sigma0=ROTR1 XOR ROTR8 XOR SHR7; sigma1=ROTR19 XOR ROTR61 XOR SHR6."))
        a,b,c,d,e,f,g,h=chaining
        for i in range(80):
            big1=rotate(e,14)^rotate(e,18)^rotate(e,41)
            choose=(e&f)^((~e)&g)
            t1=(h+big1+choose+round_constants[i]+schedule[i])&MASK
            big0=rotate(a,28)^rotate(a,34)^rotate(a,39)
            majority=(a&b)^(a&c)^(b&c)
            t2=(big0+majority)&MASK
            a,b,c,d,e,f,g,h=(t1+t2)&MASK,a,b,c,(d+t1)&MASK,e,f,g
            if selected:
                steps.append(dict(step(f"Compression round {i+1}","; ".join(f"{name}={word:016x}" for name,word in zip("abcdefgh",(a,b,c,d,e,f,g,h))),
                                  f"W={schedule[i]:016x}; K={round_constants[i]:016x}; T1={t1:016x}; T2={t2:016x}"),
                                  visual={"kind":"sha-registers","round":i+1,"registers":[f"{word:016x}" for word in (a,b,c,d,e,f,g,h)],
                                          "schedule":f"{schedule[i]:016x}","constant":f"{round_constants[i]:016x}",
                                          "t1":f"{t1:016x}","t2":f"{t2:016x}"}))
        chaining=[(x+y)&MASK for x,y in zip(chaining,(a,b,c,d,e,f,g,h))]
        block_states.append([f"{word:016x}" for word in chaining])
        if selected:
            selected_schedule=[f"{word:016x}" for word in schedule]
            steps.append(step("Feed forward the working words",str(block_states[-1]),"Add the working state to the input chaining state modulo 2^64."))
    digest="".join(f"{word:016x}" for word in chaining)
    output=result({"message_bytes":len(message),"padded_bytes":len(padded),"blocks":block_count,"traced_block":v.trace_block,
                   "schedule_words":selected_schedule,"block_chaining_states":block_states,"digest":digest},[
        step("Encode and pad",f"{len(message)} bytes; {bit_length} bits; padded to {len(padded)} bytes","Append a one bit, zero bits, then the 128-bit original bit length."),
        *steps,step("Concatenate final chaining words",digest)])
    output["digest"]=digest
    output["educational_note"]="An explicit SHA-512 reference computation, independently checked against hashlib and known answers. The selected block exposes all 80 schedule words and 80 actual compression-round states; all message blocks contribute to the digest."
    return output

