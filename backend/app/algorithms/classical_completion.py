"""Classical cipher variants and bounded educational cryptanalysis."""
from collections import Counter
import string
from app.algorithms.asymmetric_labs import step
from app.algorithms.authentication_labs import result, hex_bytes

def letters(text):
    return "".join(c for c in text.upper() if c in string.ascii_uppercase)

def columnar(v,operation):
    if operation not in ("demo","encrypt","decrypt"): raise ValueError("Use encrypt or decrypt.")
    key=v.keyword.upper()
    if any(c not in string.ascii_uppercase for c in key):
        raise ValueError("Keyword must contain English letters only.")
    text=letters(v.text)
    if not text: raise ValueError("Enter at least one English letter.")
    width=len(key)
    order=sorted(range(width),key=lambda i:(key[i],i))
    height,remainder=divmod(len(text),width)
    if operation=="decrypt":
        columns=[""]*width
        position=0
        for index in order:
            length=height+(index<remainder)
            columns[index]=text[position:position+length]
            position+=length
        output="".join(columns[col][row] for row in range(height+bool(remainder)) for col in range(width) if row<len(columns[col]))
    else:
        output="".join(text[index::width] for index in order)
    rows=[(output if operation=="decrypt" else text)[start:start+width] for start in range(0,len(text),width)]
    return result({"normalized_input":text,"keyword":key,"column_order":[i+1 for i in order],"grid_rows":rows,"output_text":output,"padding":"None; short final row is retained."},
        [step("Normalize letters",text),
         step("Order keyword columns",str([i+1 for i in order]),"Repeated keyword letters are ordered left to right."),
         step("Compute column heights",str([height+(i<remainder) for i in range(width)])),
         step("Read sorted columns" if operation!="decrypt" else "Reconstruct rows",output)])

def permutation(values,size,label):
    if any(type(x) is not int for x in values) or sorted(values)!=list(range(1,size+1)):
        raise ValueError(f"{label} must contain positions 1 through {size} exactly once.")
    return [x-1 for x in values]

def double_transposition(v,operation):
    if operation not in ("demo","encrypt","decrypt"): raise ValueError("Use encrypt or decrypt.")
    rows,cols=v.rows,v.columns
    r_order=permutation(v.row_order,rows,"Row order")
    c_order=permutation(v.column_order,cols,"Column order")
    text=letters(v.text)
    if not text: raise ValueError("Enter at least one English letter.")
    block_size=rows*cols
    if operation=="decrypt" and len(text)%block_size:
        raise ValueError("Ciphertext must fill the configured grids.")
    padding=0 if operation=="decrypt" else (-len(text))%block_size
    prepared=text+"X"*padding
    blocks,steps=[],[]
    for start in range(0,len(prepared),block_size):
        block=prepared[start:start+block_size]
        grid=[list(block[i*cols:(i+1)*cols]) for i in range(rows)]
        if operation=="decrypt":
            output=[[""]*cols for _ in range(rows)]
            for i in range(rows):
                for j in range(cols): output[r_order[i]][c_order[j]]=grid[i][j]
        else:
            output=[[grid[i][j] for j in c_order] for i in r_order]
        transformed="".join("".join(row) for row in output)
        blocks.append(transformed)
        steps.append(step(f"Grid {start//block_size+1}",transformed,str(["".join(row) for row in output])))
    value=result({"output_text":"".join(blocks),"padding_added":padding,"row_order":v.row_order,"column_order":v.column_order,
                  "grid_shape":[rows,cols]},[step("Prepare fixed-size grids",prepared,"Encryption adds X fillers; decryption retains fillers because their origin cannot be inferred."),
                  step("Apply row and column permutations","Each supplied position selects a source row/column."),*steps])
    value["educational_note"]="The syllabus row-and-column double-transposition variant, with row-major output. It differs from applying two keyword-columnar ciphers in succession."
    return value

FREQUENCIES=(8.167,1.492,2.782,4.253,12.702,2.228,2.015,6.094,6.966,0.153,0.772,4.025,2.406,6.749,7.507,1.929,0.095,5.987,6.327,9.056,2.758,0.978,2.360,0.150,1.974,0.074)

def chi_square(text):
    counts=Counter(text)
    return sum((counts[c]-len(text)*percent/100)**2/(len(text)*percent/100) for c,percent in zip(string.ascii_uppercase,FREQUENCIES))

def caesar_analysis(v,operation):
    if operation not in ("demo","analyze"): raise ValueError("Use analyze.")
    text=letters(v.text)
    if not text: raise ValueError("Enter ciphertext containing English letters.")
    candidates=[]
    for shift in range(26):
        plain="".join(chr((ord(c)-65-shift)%26+65) for c in text)
        candidates.append({"shift":shift,"plaintext":plain,"chi_square":round(chi_square(plain),4)})
    ranked=sorted(candidates,key=lambda row:row["chi_square"])
    return result({"candidate_count":26,"ranked_candidates":ranked,"best_guess":ranked[0]},
        [step("Enumerate all shifts","Try shifts 0 through 25, including the identity shift."),
         *[step(f"Candidate shift {c['shift']}",c["plaintext"],f"English chi-square score: {c['chi_square']}") for c in candidates],
         step("Rank candidate plaintexts",str(ranked[0]),"Lower scores are only a heuristic; short texts and non-English messages can rank incorrectly.")])

def frequency_analysis(v,operation):
    if operation not in ("demo","analyze"): raise ValueError("Use analyze.")
    text=letters(v.text)
    if not text: raise ValueError("Enter text containing English letters.")
    counts=Counter(text)
    histogram=[{"letter":c,"count":counts[c],"observed_percent":round(100*counts[c]/len(text),3),"english_percent":p} for c,p in zip(string.ascii_uppercase,FREQUENCIES)]
    digraphs=Counter(text[i:i+2] for i in range(len(text)-1))
    return result({"letter_count":len(text),"histogram":histogram,"ranked_letters":counts.most_common(),"common_digraphs":digraphs.most_common(10)},
        [step("Count normalized letters",str(len(text))),
         step("Calculate observed frequencies","count(letter) / total letters × 100"),
         step("Compare against an English reference","E, T and A are common candidates, not guaranteed mappings."),
         step("Inspect repeated patterns",str(digraphs.most_common(10)),"This is an analysis aid, not an automatic solution of arbitrary monoalphabetic substitution.")])

def a51(v,operation):
    if operation not in ("demo","encrypt","decrypt","generate"): raise ValueError("Use generate, encrypt or decrypt.")
    key=hex_bytes(v.key,8,"A5/1 key")
    sizes=(19,22,23)
    taps=((13,16,17,18),(20,21),(7,20,21,22))
    clocks=(8,10,10)
    state=[0,0,0]
    def clock(i):
        feedback=0
        for tap in taps[i]: feedback^=(state[i]>>tap)&1
        state[i]=((state[i]<<1)&((1<<sizes[i])-1))|feedback
    for index in range(64):
        bit=(key[index//8]>>(index%8))&1
        for register in range(3):
            clock(register); state[register]^=bit
    for index in range(22):
        bit=(v.frame>>index)&1
        for register in range(3):
            clock(register); state[register]^=bit
    loaded=state[:]
    def majority_clock():
        bits=[(state[i]>>clocks[i])&1 for i in range(3)]
        majority=int(sum(bits)>=2)
        selected=[i for i in range(3) if bits[i]==majority]
        for i in selected: clock(i)
        return majority,selected
    for _ in range(100): majority_clock()
    warmed=state[:]
    stream,trace=[],[]
    for index in range(228):
        previous=state[:]
        majority,selected=majority_clock()
        bit=((state[0]>>18)^(state[1]>>21)^(state[2]>>22))&1
        stream.append(bit)
        trace.append(dict(step(f"Keystream bit {index+1}",str(bit),f"majority={majority}; clocked registers={[i+1 for i in selected]}; states={state[:]}"),
                          visual={"kind":"lfsr","registers":state[:],"previous":previous,"widths":[19,22,23],
                                  "clock_positions":[8,10,10],"clocked":selected,"majority":majority,"output_bit":bit,"bit_index":index}))
    def packed(bits):
        padded=bits+[0]*((-len(bits))%8)
        return bytes(sum(padded[start+j]<<(7-j) for j in range(8)) for start in range(0,len(padded),8))
    down,up=packed(stream[:114]),packed(stream[114:])
    if operation=="decrypt":
        message=hex_bytes(v.ciphertext,label="Ciphertext")
    else: message=v.text.encode()
    if len(message)>14:
        raise ValueError("This single-frame lab accepts at most 14 UTF-8 bytes (112 of 114 downlink bits).")
    output=bytes(value^down[index] for index,value in enumerate(message))
    summary={"frame_count":v.frame,"loaded_registers":loaded,"warmed_registers":warmed,"downlink_bits":114,"uplink_bits":114,
             "downlink_hex":down.hex(),"uplink_hex":up.hex(),"output_hex":output.hex()}
    if operation=="decrypt":
        try: summary["recovered_text"]=output.decode()
        except UnicodeError as error: raise ValueError("Decryption did not produce valid UTF-8; check ciphertext, key and frame.") from error
    else:
        summary["recovered_text"]=bytes(value^down[index] for index,value in enumerate(output)).decode()
    value=result(summary,[step("Mix key and frame",f"64 key bits, 22 COUNT bits ({v.frame})","Key bytes are loaded least-significant-bit first; frame is the 22-bit COUNT, not an absolute GSM frame number."),
                          step("Warm up the registers","100 majority-clocked cycles discarded."),*trace,
                          step("XOR the message",output.hex())])
    value["educational_note"]="Obsolete GSM A5/1 for educational arithmetic only. Each burst has 114 valid bits; the final hex byte has six zero packing bits. Never use this cipher or reuse key/COUNT for real data."
    return value

def rc4_ksa(v,operation):
    if operation not in ("demo","trace"): raise ValueError("Use trace.")
    size=v.size
    if any(type(x) is not int or not 0<=x<size for x in v.key):
        raise ValueError("Each key value must be an integer in [0, size-1].")
    state=list(range(size)) if v.initial_state is None else v.initial_state[:]
    if any(type(x) is not int for x in state) or sorted(state)!=list(range(size)):
        raise ValueError("Initial state must be a permutation of 0 through size-1.")
    j=0;steps=[]
    for i in range(size):
        previous=state[:]
        old=j
        j=(j+state[i]+v.key[i%len(v.key)])%size
        state[i],state[j]=state[j],state[i]
        steps.append(dict(step(f"KSA iteration {i+1}",str(state),f"j = ({old} + S[i] + K[i mod key length]) mod {size} = {j}; swap S[{i}], S[{j}]"),
                          visual={"kind":"permutation","phase":"KSA","before":previous,"state":state[:],"i":i,"j":j,"key_value":v.key[i%len(v.key)]}))
    scheduled=state[:]
    i=j=0
    stream=[]
    for count in range(v.output_count):
        previous=state[:]
        i=(i+1)%size;j=(j+state[i])%size
        state[i],state[j]=state[j],state[i]
        index=(state[i]+state[j])%size
        stream.append(state[index])
        steps.append(dict(step(f"PRGA output {count+1}",str(stream[-1]),f"i={i}; j={j}; S={state[:]}"),
                          visual={"kind":"permutation","phase":"PRGA","before":previous,"state":state[:],"i":i,"j":j,"output_index":index,"output":stream[-1]}))
    value=result({"state_size":size,"ksa_state":scheduled,"keystream_values":stream},steps)
    value["educational_note"]="A parameterized RC4 teaching model. Small-state outputs are symbols modulo N, not standard RC4 bytes. RC4 is obsolete."
    return value

