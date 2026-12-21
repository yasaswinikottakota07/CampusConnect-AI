STUDENTS = {
    "ST001": "Demo Student",
    "ST002": "Student Two",
    "ST003": "Student Three"
}

FACULTY = {
    "FAC001": {
        "name": "Demo Faculty",
        "department": "CSE"
    },
    "FAC002": {
        "name": "Faculty Two",
        "department": "ECE"
    }
}


def verify_student(student_id, name):
    student_id = student_id.strip().upper()
    registered_name = STUDENTS.get(student_id)

    return (
        registered_name is not None
        and registered_name.casefold()
        == name.strip().casefold()
    )


def verify_faculty(faculty_id, name, department):
    faculty_id = faculty_id.strip().upper()
    faculty = FACULTY.get(faculty_id)

    if not faculty:
        return False

    return (
        faculty["name"].casefold() == name.strip().casefold()
        and faculty["department"].casefold()
        == department.strip().casefold()
    )
