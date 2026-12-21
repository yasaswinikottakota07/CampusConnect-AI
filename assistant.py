
def detect_department(purpose):
    purpose = purpose.lower().strip()

    departments = {
        "Accounts Department": ["fee", "payment", "ఫీజు", "फीस"],
        "Admission Office": ["admission", "join", "ప్రవేశం", "दाखिला"],
        "Examination Cell": ["exam", "certificate", "పరీక్ష", "సర్టిఫికెట్", "परीक्षा"],
        "Placement Cell": ["placement", "recruitment", "interview"],
        "Principal Office": ["principal", "ప్రిన్సిపాల్", "प्रधानाचार्य"],
        "Stores Department": ["delivery", "vendor", "supplies"]
    }

    for department, keywords in departments.items():
        for keyword in keywords:
            if keyword in purpose:
                return department

    return "Reception Desk"


messages = {
    "en": {
        "name": "What is your name? ",
        "purpose": "What is your purpose of visit? ",
        "welcome": "Welcome",
        "result": "Please visit"
    },
    "te": {
        "name": "మీ పేరు ఏమిటి? ",
        "purpose": "మీరు కళాశాలకు ఎందుకు వచ్చారు? ",
        "welcome": "స్వాగతం",
        "result": "దయచేసి ఈ విభాగానికి వెళ్లండి"
    },
    "hi": {
        "name": "आपका नाम क्या है? ",
        "purpose": "आप कॉलेज क्यों आए हैं? ",
        "welcome": "स्वागत है",
        "result": "कृपया इस विभाग में जाएं"
    }
}


if __name__ == "__main__":
    print("Welcome to CampusConnect AI")
    print("1. English")
    print("2. Telugu")
    print("3. Hindi")

    choice = input("Select language: ")
    language = {"1": "en", "2": "te", "3": "hi"}.get(choice, "en")

    msg = messages[language]

    name = input(msg["name"])
    purpose = input(msg["purpose"])

    department = detect_department(purpose)

    print(msg["welcome"], name)
    print(msg["result"], department)
