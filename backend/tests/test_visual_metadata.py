"""Structured animation metadata must agree with the actual algorithm states."""
import hashlib
from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)

def run(slug,inputs=None,operation="demo"):
    response=client.post("/api/v1/algorithms/"+slug+"/execute",json={"inputs":inputs or {},"operation":operation})
    assert response.status_code==200,response.text
    return response.json()["data"]

def test_a51_visual_clocking_and_output_are_actual_states():
    data=run("a51")
    states=[step["visual"] for step in data["steps"] if step.get("visual",{}).get("kind")=="lfsr"]
    assert len(states)==228
    for frame in states:
        previous,current=frame["previous"],frame["registers"]
        taps=[(previous[0]>>8)&1,(previous[1]>>10)&1,(previous[2]>>10)&1]
        majority=int(sum(taps)>=2)
        assert frame["majority"]==majority
        assert frame["clocked"]==[i for i,bit in enumerate(taps) if bit==majority]
        for index in range(3):
            assert 0<=current[index]<(1<<frame["widths"][index])
            if index not in frame["clocked"]:
                assert current[index]==previous[index]
        assert frame["output_bit"]==((current[0]>>18)^(current[1]>>21)^(current[2]>>22))&1

def test_rc4_visual_swaps_match_returned_state_and_symbol():
    data=run("rc4-ksa")
    for step in data["steps"]:
        visual=step["visual"]
        expected=visual["before"][:]
        i,j=visual["i"],visual["j"]
        expected[i],expected[j]=expected[j],expected[i]
        assert expected==visual["state"]
        if visual["phase"]=="PRGA":
            assert visual["output"]==visual["state"][visual["output_index"]]

def test_curve_visual_operands_and_results_stay_on_the_curve():
    data=run("ecc")
    count=0
    for step in data["steps"]:
        if step.get("visual",{}).get("kind")!="ec-point":
            continue
        count+=1
        for name in ("left","right","result"):
            point=step["visual"][name]
            if point is not None:
                x,y=point
                assert (y*y-x*x*x-2*x-2)%17==0
    assert count>0

def test_present_visual_stages_match_the_computation():
    data=run("present",operation="encrypt")
    frames=[step["visual"] for step in data["steps"] if step.get("visual",{}).get("kind")=="present"]
    assert len(frames)==31
    for visual in frames:
        assert int(visual["input"],16)^int(visual["round_key"],16)==int(visual["after_key"],16)
        assert all(len(visual[name])==16 for name in ("input","round_key","after_key","after_sbox","after_permutation"))

def test_sha512_visual_round_words_and_digest():
    data=run("sha512-trace",{"text":"abc"})
    frames=[step["visual"] for step in data["steps"] if step.get("visual",{}).get("kind")=="sha-registers"]
    assert len(frames)==80
    for visual in frames:
        assert len(visual["registers"])==8
        assert all(len(word)==16 for word in visual["registers"])
        assert (int(visual["t1"],16)+int(visual["t2"],16))%2**64==int(visual["registers"][0],16)
    assert data["digest"]==hashlib.sha512(b"abc").hexdigest()

