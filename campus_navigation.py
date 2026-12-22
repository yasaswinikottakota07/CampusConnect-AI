"""Editable DEMO indoor campus graph, not a surveyed campus floor plan."""
from collections import deque
import re

LANGS = ("en-IN", "te-IN", "hi-IN")
NODES = {}
EDGES = {}
DESTINATIONS = {}


def node(key, en, te, hi):
    NODES[key] = (en, te, hi)
    EDGES[key] = []


def connect(a, b):
    EDGES[a].append(b)
    EDGES[b].append(a)


node("gate", "Main Gate", "ప్రధాన గేటు", "मुख्य द्वार")
node("security", "Security Desk", "సెక్యూరిటీ డెస్క్", "सुरक्षा डेस्क")
node("junction", "Central campus junction", "క్యాంపస్ ప్రధాన కూడలి", "कैंपस मुख्य चौराहा")
connect("gate", "security")
connect("security", "junction")

BLOCKS = {
    "admin": ("Admin Block", "పరిపాలనా భవనం", "प्रशासनिक भवन"),
    "academic": ("Academic Block", "అకాడమిక్ బ్లాక్", "शैक्षणिक भवन"),
    "training": ("Training Block", "ట్రైనింగ్ బ్లాక్", "प्रशिक्षण भवन"),
    "service": ("Service Block", "సర్వీస్ బ్లాక్", "सेवा भवन"),
    "cse": ("CSE Block", "సీఎస్ఈ బ్లాక్", "सीएसई भवन"),
}
FLOORS = (
    ("Ground floor", "గ్రౌండ్ ఫ్లోర్", "भूतल"),
    ("First floor", "మొదటి అంతస్తు", "पहली मंजिल"),
    ("Second floor", "రెండవ అంతస్తు", "दूसरी मंजिल"),
)
for block, floors in (("admin", 3), ("academic", 1), ("training", 2),
                      ("service", 1), ("cse", 3)):
    names = BLOCKS[block]
    node(block + "_entry", names[0] + " entrance", names[1] + " ప్రవేశం", names[2] + " प्रवेश")
    connect("junction", block + "_entry")
    for floor in range(floors):
        key = f"{block}_{floor}"
        f = FLOORS[floor]
        node(key, f"{names[0]} – {f[0]} corridor",
             f"{names[1]} – {f[1]} కారిడార్", f"{names[2]} – {f[2]} गलियारा")
        connect(block + "_entry" if floor == 0 else f"{block}_{floor-1}", key)


def room(key, dept, te, hi, block, floor, number):
    DESTINATIONS[key] = {"department": dept, "names": (dept, te, hi),
                         "block": BLOCKS[block], "floor": FLOORS[floor],
                         "room": number, "node": key}
    node(key, f"Room {number} – {dept}", f"గది {number} – {te}", f"कमरा {number} – {hi}")
    connect(f"{block}_{floor}", key)


# Replace these example locations AND graph edges with verified floor-plan data.
room("accounts", "Accounts Department", "అకౌంట్స్ విభాగం", "लेखा विभाग", "admin", 0, "G02")
room("admission", "Admission Office", "అడ్మిషన్ కార్యాలయం", "प्रवेश कार्यालय", "admin", 1, "101")
room("exam", "Examination Cell", "పరీక్షల విభాగం", "परीक्षा विभाग", "academic", 0, "G03")
room("placement", "Placement Cell", "ప్లేస్‌మెంట్ సెల్", "प्लेसमेंट विभाग", "training", 1, "104")
room("principal", "Principal Office", "ప్రిన్సిపాల్ కార్యాలయం", "प्रधानाचार्य कार्यालय", "admin", 2, "201")
room("stores", "Stores Department", "స్టోర్స్ విభాగం", "भंडार विभाग", "service", 0, "G01")
room("cse_hod", "CSE HOD Office", "సీఎస్ఈ హెచ్‌ఓడీ కార్యాలయం", "सीएसई विभागाध्यक्ष कार्यालय", "cse", 2, "205")
room("cse_lab", "CSE Computer Lab", "సీఎస్ఈ కంప్యూటర్ ల్యాబ్", "सीएसई कंप्यूटर लैब", "cse", 2, "206")
DESTINATIONS["reception"] = {
    "department": "Reception Desk", "names": ("Reception Desk", "రిసెప్షన్ డెస్క్", "स्वागत डेस्क"),
    "block": ("Main Entrance", "ప్రధాన ప్రవేశం", "मुख्य प्रवेश"), "floor": FLOORS[0],
    "room": "Reception", "node": "security",
}
CHECKPOINTS = [key for key in NODES if key not in DESTINATIONS]


def choose_destination(purpose, selected, detected):
    if selected:
        if selected not in DESTINATIONS:
            raise ValueError("Invalid destination")
        return selected, False
    query = purpose.casefold()
    # Exact room identifier, never guess an unknown room.
    match = re.search(r"(?:\broom\s*(?:no\.?\s*)?|గది\s*|कमरा\s*)([a-z]?\d{1,4})\b", query, re.I)
    if match:
        matches = [key for key, d in DESTINATIONS.items() if d["room"].casefold() == match.group(1).casefold()]
        return (matches[0], False) if len(matches) == 1 else ("reception", True)
    if "hod" in query and ("cse" in query or "computer" in query):
        return "cse_hod", False
    if "cse" in query and "lab" in query:
        return "cse_lab", False
    for key, dest in DESTINATIONS.items():
        if any(name.casefold() in query for name in dest["names"]):
            return key, False
    return next((key for key, d in DESTINATIONS.items() if d["department"] == detected), "reception"), False


def shortest_path(start, end):
    queue = deque([(start,)])
    visited = {start}
    while queue:
        path = queue.popleft()
        if path[-1] == end:
            return path
        for neighbor in EDGES[path[-1]]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(path + (neighbor,))
    raise ValueError("No route available")


def build_route(destination, start="gate", lang="en-IN", unknown=False):
    if destination not in DESTINATIONS or start not in CHECKPOINTS or lang not in LANGS:
        raise ValueError("Invalid destination, checkpoint or language")
    i = LANGS.index(lang)
    d = DESTINATIONS[destination]
    path = shortest_path(start, d["node"])
    warnings = (
        "Demo layout only. Verify the real route with security. Proceed only after approval.",
        "ఇది నమూనా మార్గం మాత్రమే. నిజమైన మార్గం కోసం సెక్యూరిటీని సంప్రదించండి. అనుమతి తర్వాత మాత్రమే వెళ్లండి.",
        "यह केवल नमूना मार्ग है। वास्तविक मार्ग सुरक्षा डेस्क से जांचें। अनुमति के बाद ही आगे बढ़ें।",
    )
    not_found = (
        "Requested room is not in the demo directory. Ask reception.",
        "మీరు అడిగిన గది నమూనా జాబితాలో లేదు. రిసెప్షన్ వద్ద అడగండి.",
        "मांगा गया कमरा नमूना सूची में नहीं है। स्वागत डेस्क पर पूछें।",
    )
    warning = warnings[i] + (" " + not_found[i] if unknown else "")
    go = ("Go to ", "వెళ్లాల్సిన స్థలం: ", "यहां जाएं: ")[i]
    steps = [go + NODES[key][i] for key in path[1:]]
    if not steps:
        steps = [("You are at the destination.", "మీరు గమ్యస్థానానికి చేరుకున్నారు.", "आप गंतव्य पर हैं।")[i]]
    return {
        "destination_id": destination, "checkpoint": start,
        "name": d["names"][i], "block": d["block"][i], "floor": d["floor"][i],
        "room": d["room"], "steps": steps, "warning": warning,
        "voice": warning + " " + ". ".join(steps),
    }
