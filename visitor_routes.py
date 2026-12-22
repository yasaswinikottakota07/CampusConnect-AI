
from flask import Flask, Blueprint, request, jsonify, render_template_string
from assistant import detect_department
from campus_navigation import (DESTINATIONS, CHECKPOINTS, NODES,
                               build_route, choose_destination)

visitor_bp = Blueprint("visitor", __name__)

@visitor_bp.route("/visitor")
@visitor_bp.route("/kiosk")
def visitor_page():
    return render_template_string("""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CampusConnect AI</title>

<style>
* { box-sizing: border-box; }

body {
    font-family: Arial, sans-serif;
    background: #eef2f7;
    margin: 0;
    padding: 30px 15px;
}

.card {
    max-width: 500px;
    margin: auto;
    background: white;
    padding: 30px;
    border-radius: 18px;
    box-shadow: 0 8px 30px #00000010;
}

h1 { color: #17457c; text-align: center; }

p { color: #526175; }

label {
    display: block;
    margin-top: 18px;
    font-weight: bold;
}

input, select {
    width: 100%;
    padding: 12px;
    margin-top: 8px;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    font-size: 16px;
}

button {
    padding: 12px;
    background: #17457c;
    color: white;
    border: none;
    border-radius: 8px;
    cursor: pointer;
    margin-top: 10px;
}

.submit {
    width: 100%;
    margin-top: 20px;
    font-size: 16px;
}

#result {
    margin-top: 20px;
    color: #166534;
    font-weight: bold;
}
#routePanel { background:#edf5ff; padding:16px; border-radius:12px; margin-top:16px; color:#17457c; }
#routePanel li { padding:8px 0; border-bottom:1px solid #dbe5f1; }
#routePanel h2 { font-size:20px; margin-top:0; }
#routePanel p { white-space:pre-line; }
a { color:#17457c; }
</style>
</head>

<body>

<div class="card">
    <a href="/">← Home</a>
    <h1>CampusConnect AI</h1>
    <p id="intro">Welcome to your digital campus receptionist</p>

    <label>Select Language</label>
    <select id="language" onchange="changeLanguage()">
        <option value="en-IN">English</option>
        <option value="te-IN">తెలుగు</option>
        <option value="hi-IN">हिन्दी</option>
    </select>

    <form id="visitorForm"
          action="{{ url_for('visitor.assistant_result') }}">

        <label id="nameLabel">Your Name</label>
        <input id="name" name="name"
               maxlength="100" required>
        <button type="button" onclick="listen('name')">
            🎤 Speak Name
        </button>

        <label id="purposeLabel">Purpose of Visit</label>
        <input id="purpose" name="purpose"
               maxlength="300" required>
        <button type="button" onclick="listen('purpose')">
            🎤 Speak Purpose
        </button>

        <label for="destination" id="destinationLabel">Destination (optional)</label>
        <select id="destination" name="destination">
            <option value="" data-te="స్వయంచాలక ఎంపిక" data-hi="स्वचालित चयन">Auto-detect from purpose</option>
            {% for key, d in destinations.items() %}
            <option value="{{ key }}" data-te="{{ d.names[1] }} – {{ d.room }}" data-hi="{{ d.names[2] }} – {{ d.room }}">{{ d.names[0] }} – {{ d.block[0] }}, {{ d.floor[0] }}, {{ d.room }}</option>
            {% endfor %}
        </select>
        <label for="checkpoint" id="checkpointLabel">Current location (confirm manually)</label>
        <select id="checkpoint" name="checkpoint">
            {% for key in checkpoints %}
            <option value="{{ key }}" data-te="{{ nodes[key][1] }}" data-hi="{{ nodes[key][2] }}">{{ nodes[key][0] }}</option>
            {% endfor %}
        </select>
        <p id="demoNote">Demo room directory only. Actual campus locations must be verified with security.</p>
        <button type="submit" class="submit" id="submitButton">
            Get Guidance
        </button>
    </form>

    <p id="result" aria-live="polite"></p>
    <section id="routePanel" hidden aria-live="polite">
        <h2 id="routeTitle">Indoor navigation</h2>
        <p id="routeDestination"></p>
        <ol id="routeSteps"></ol>
        <p id="routeWarning"></p>
        <button type="button" id="updateRoute">Update from current location</button>
        <button type="button" id="repeatRoute">🔊 Repeat directions</button>
    </section>
    <p id="status" aria-live="polite"></p>
</div>

<script>
const translations = {
    "en-IN": [
        "Welcome to your digital campus receptionist",
        "Your Name",
        "Purpose of Visit",
        "Get Guidance",
        "Please visit"
    ],
    "te-IN": [
        "క్యాంపస్ డిజిటల్ రిసెప్షన్‌కు స్వాగతం",
        "మీ పేరు",
        "మీరు వచ్చిన కారణం",
        "మార్గదర్శనం పొందండి",
        "దయచేసి ఈ విభాగానికి వెళ్లండి"
    ],
    "hi-IN": [
        "डिजिटल कैंपस रिसेप्शन में आपका स्वागत है",
        "आपका नाम",
        "आने का उद्देश्य",
        "मार्गदर्शन प्राप्त करें",
        "कृपया इस विभाग में जाएं"
    ]
};

function changeLanguage() {
    const lang = document.getElementById("language").value;
    const t = translations[lang];

    document.documentElement.lang = lang;
    document.getElementById("intro").textContent = t[0];
    document.getElementById("nameLabel").textContent = t[1];
    document.getElementById("purposeLabel").textContent = t[2];
    document.getElementById("submitButton").textContent = t[3];
    const i = ["en-IN", "te-IN", "hi-IN"].indexOf(lang);
    const labels = [
        ["Destination (optional)", "Current location (confirm manually)", "Indoor navigation", "Update from current location", "Repeat directions", "Demo room directory only. Verify real locations with security."],
        ["గమ్యం (ఐచ్ఛికం)", "ప్రస్తుత స్థానం (మీరే ఎంచుకోండి)", "భవనం లోపల మార్గదర్శనం", "ప్రస్తుత స్థానం నుండి మార్గం", "మార్గదర్శనం మళ్లీ వినండి", "నమూనా గదుల జాబితా మాత్రమే. సెక్యూరిటీని సంప్రదించండి."],
        ["गंतव्य (वैकल्पिक)", "वर्तमान स्थान (स्वयं चुनें)", "भवन के अंदर मार्गदर्शन", "वर्तमान स्थान से मार्ग", "दिशाएं फिर सुनें", "केवल नमूना कक्ष सूची। वास्तविक स्थान सुरक्षा से जांचें।"]
    ][i];
    ["destinationLabel","checkpointLabel","routeTitle","updateRoute","repeatRoute","demoNote"].forEach((id,n) => document.getElementById(id).textContent = labels[n]);
    document.querySelectorAll("#destination option, #checkpoint option").forEach(option => {
        if (!option.dataset.en) option.dataset.en = option.textContent;
        option.textContent = option.dataset[["en","te","hi"][i]];
    });
    if (activeDestination) refreshRoute(false);
}

function listen(field) {
    const Recognition = window.SpeechRecognition ||
                        window.webkitSpeechRecognition;

    const status = document.getElementById("status");

    if (!Recognition) {
        status.textContent = "Voice unavailable. Please type.";
        return;
    }

    const recognition = new Recognition();

    recognition.lang =
        document.getElementById("language").value;

    recognition.onstart = function() {
        status.textContent = "Listening...";
    };

    recognition.onresult = function(event) {
        document.getElementById(field).value =
            event.results[0][0].transcript;
        status.textContent = "";
    };

    recognition.onerror = function() {
        status.textContent = "Could not hear you. Try typing.";
    };

    recognition.start();
}
    
   async function speak(message, onDone) {
    const lang = document.getElementById("language").value;

    try {
        if (lang === "en-IN" && window.speechSynthesis) {
            await new Promise((resolve, reject) => {
                const speech = new SpeechSynthesisUtterance(message);
                speech.lang = lang;
                speech.onend = resolve;
                speech.onerror = reject;
                window.speechSynthesis.speak(speech);
            });
        } else {
            const response = await fetch("/assistant-voice", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    text: message,
                    lang: lang
                })
            });

            if (!response.ok) {
                throw new Error("Voice generation failed");
            }

            const blob = await response.blob();
            const audioURL = URL.createObjectURL(blob);
            const audio = new Audio(audioURL);

            try {
                await new Promise((resolve, reject) => {
                    audio.onended = resolve;
                    audio.onerror = reject;
                    audio.play().catch(reject);
                });
            } finally {
                URL.revokeObjectURL(audioURL);
            }
        }
    } catch (error) {
        console.error(error);
        document.getElementById("status").textContent =
            "Audio unavailable. Please read the displayed guidance.";
    } finally {
        if (typeof onDone === "function") {
            onDone();
        }
    }
}
let activeDestination = null;
let currentVoice = "";
function showRoute(plan) {
    activeDestination = plan.destination_id;
    currentVoice = plan.voice;
    document.getElementById("routePanel").hidden = false;
    document.getElementById("routeDestination").textContent =
        [plan.name, plan.block, plan.floor, "Room / గది / कमरा: " + plan.room].join(" · ");
    const steps = document.getElementById("routeSteps");
    steps.replaceChildren();
    plan.steps.forEach(step => {
        const item = document.createElement("li");
        item.textContent = step;
        steps.appendChild(item);
    });
    document.getElementById("routeWarning").textContent = plan.warning;
}
let routeRequest = 0;
async function refreshRoute(readAloud) {
    if (!activeDestination) return;
    const requestId = ++routeRequest;
    try {
        const response = await fetch("{{ url_for('visitor.indoor_route') }}", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                destination: activeDestination,
                checkpoint: document.getElementById("checkpoint").value,
                lang: document.getElementById("language").value
            })
        });
        if (!response.ok) throw new Error();
        const plan = await response.json();
        if (requestId !== routeRequest) return;
        showRoute(plan);
        if (readAloud) speak(plan.voice);
    } catch (error) {
        document.getElementById("status").textContent = "Could not update route. Please try again.";
    }
}
document.getElementById("updateRoute").onclick = () => refreshRoute(true);
document.getElementById("repeatRoute").onclick = () => speak(currentVoice);
document.getElementById("visitorForm")
.addEventListener("submit", async function(event) {

    event.preventDefault();

    const result = document.getElementById("result");
    const lang = document.getElementById("language").value;

    const submit = document.getElementById("submitButton");
    if (submit.disabled) return;
    submit.disabled = true;
    const form = new FormData(this);
    form.set("lang", lang);
    ++routeRequest;
    try {
        const response = await fetch(this.action, {
            method: "POST",
            body: form
        });

        if (!response.ok) throw new Error();

        const data = await response.json();

        const message =
            translations[lang][4] + ": " + data.department;

        result.textContent = message;
        showRoute(data.navigation);


const oldSlip = document.getElementById("visitorSlip");

if (oldSlip) oldSlip.remove();

const colors = {
    "Accounts Department": "#2563eb",
    "Admission Office": "#16a34a",
    "Examination Cell": "#9333ea",
    "Placement Cell": "#ea580c",
    "Principal Office": "#dc2626",
    "Stores Department": "#0891b2"
};

const symbols = {
    "Accounts Department": "💳",
    "Admission Office": "🎓",
    "Examination Cell": "📄",
    "Placement Cell": "💼",
    "Principal Office": "🏛️",
    "Stores Department": "📦"
};

const slip = document.createElement("div");
slip.id = "visitorSlip";

slip.style.cssText =
    "padding:20px;margin-top:20px;border-radius:12px;" +
    "border:3px solid " +
    (colors[data.department] || "#64748b");

const details = [
    "CampusConnect Visitor Slip",
    "Visitor ID: VIS-" + String(data.visitor_id).padStart(4, "0"),
    "Name: " + data.name,
    "Purpose: " + data.purpose,
    (symbols[data.department] || "ℹ️") + " " + data.department,
    "Demo destination: " + data.navigation.block + ", " + data.navigation.floor + ", " + data.navigation.room,
    "Status: Pending Security Approval",
    "Security Desk → Approval → Destination",
    "Not valid for entry until approved."
];

details.forEach(function(detail) {
    const p = document.createElement("p");
    p.textContent = detail;
    slip.appendChild(p);
});

const printButton = document.createElement("button");
printButton.textContent = "Print Visitor Slip";
printButton.onclick = function() {
    window.print();
};

slip.appendChild(printButton);
result.after(slip);

if (!document.getElementById("printStyle")) {
    const style = document.createElement("style");
    style.id = "printStyle";
    style.textContent = `
        @media print {
            body * { visibility: hidden; }
            #visitorSlip, #visitorSlip * {
                visibility: visible;
            }
            #visitorSlip {
                position: absolute;
                left: 0;
                top: 0;
                width: 100%;
            }
            #visitorSlip button {
                display: none;
            }
        }
    `;
    document.head.appendChild(style);
}

        speak(data.navigation.voice);

    } catch (error) {
        result.textContent = "Please try again.";
    } finally {
        submit.disabled = false;
    }
});

const questions = {
    "en-IN": [
        "Welcome. Please tell me your name.",
        "What is your purpose of visiting the campus?",
        "Please confirm your details and click Get Guidance.",
        "Start Voice Conversation"
    ],
    "te-IN": [
        "స్వాగతం. మీ పేరు చెప్పండి.",
        "మీరు కళాశాలకు ఎందుకు వచ్చారు?",
        "మీ వివరాలను చూసి నిర్ధారించండి.",
        "వాయిస్ సంభాషణ ప్రారంభించండి"
    ],
    "hi-IN": [
        "स्वागत है। कृपया अपना नाम बताएं।",
        "आप कॉलेज क्यों आए हैं?",
        "कृपया अपनी जानकारी जांचें।",
        "बातचीत शुरू करें"
    ]
};

function startConversation() {
    const lang = document.getElementById("language").value;
    const q = questions[lang];
    const Recognition = window.SpeechRecognition ||
                        window.webkitSpeechRecognition;
    const status = document.getElementById("status");

    if (!Recognition || !window.speechSynthesis) {
        status.textContent = "Please use text input.";
        return;
    }

    function ask(question, field, next) {
        status.textContent = question;

        const voice = new SpeechSynthesisUtterance(question);
        voice.lang = lang;

        voice.onend = function() {
            const recognition = new Recognition();
            recognition.lang = lang;

            recognition.onresult = function(event) {
                document.getElementById(field).value =
                    event.results[0][0].transcript;

                next();
            };

            recognition.onerror = function() {
                status.textContent =
                    "Please try again or type your answer.";
            };

            try {
                recognition.start();
            } catch (error) {
                status.textContent = "Please use manual input.";
            }
        };

speak(question, voice.onend);
    }

    window.speechSynthesis.cancel();

    ask(q[0], "name", function() {
        ask(q[1], "purpose", function() {
            status.textContent = q[2];
            speak(q[2]);
        });
    });
}

const voiceButton = document.createElement("button");

voiceButton.type = "button";
voiceButton.textContent = "🎤 Start Voice Conversation";
voiceButton.style.width = "100%";
voiceButton.onclick = startConversation;

document.getElementById("visitorForm").before(voiceButton);

document.getElementById("language")
.addEventListener("change", function() {
    voiceButton.textContent = "🎤 " + questions[this.value][3];
});
</script>

</body>
</html>
""", destinations=DESTINATIONS, checkpoints=CHECKPOINTS, nodes=NODES)


@visitor_bp.route("/indoor-route", methods=["POST"])
def indoor_route():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or any(not isinstance(data.get(k), str) for k in ("destination", "checkpoint", "lang")):
        return jsonify({"error": "Invalid route request"}), 400
    try:
        return jsonify(build_route(data["destination"], data["checkpoint"], data["lang"]))
    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@visitor_bp.route("/assistant-result", methods=["POST"])

def assistant_result():
    from visitor_db import register_visitor

    name = request.form.get("name", "").strip()
    purpose = request.form.get("purpose", "").strip()

    if not name or not purpose:
        return jsonify({"error": "Missing details"}), 400

    if len(name) > 100 or len(purpose) > 300:
        return jsonify({"error": "Details too long"}), 400

    try:
        destination, unknown = choose_destination(
            purpose, request.form.get("destination", ""), detect_department(purpose))
        navigation = build_route(destination, request.form.get("checkpoint", "gate"),
                                 request.form.get("lang", "en-IN"), unknown)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    department = DESTINATIONS[destination]["department"]

    visitor_id = register_visitor(
        name, purpose, department
    )

    return jsonify({
        "visitor_id": visitor_id,
        "name": name,
        "purpose": purpose,
        "department": department,
        "status": "PENDING",
        "navigation": navigation
    })


@visitor_bp.route("/assistant-voice", methods=["POST"])
def assistant_voice():
    from gtts import gTTS
    from io import BytesIO
    from flask import send_file

    data = request.get_json(silent=True) or {}

    text = data.get("text", "")
    lang = data.get("lang", "en-IN")

    languages = {
        "en-IN": "en",
        "te-IN": "te",
        "hi-IN": "hi"
    }

    if lang not in languages:
        return jsonify({"error": "Unsupported language"}), 400

    if not isinstance(text, str) or not text.strip() or len(text) > 1500:
        return jsonify({"error": "Invalid text"}), 400

    try:
        audio = BytesIO()

        gTTS(
            text=text,
            lang=languages[lang],
            timeout=10
        ).write_to_fp(audio)

        audio.seek(0)

        return send_file(audio, mimetype="audio/mpeg")

    except Exception:
        return jsonify({"error": "Voice generation failed"}), 502
if __name__ == "__main__":
    app = Flask(__name__)
    app.register_blueprint(visitor_bp)
    app.run(port=5001, debug=True)