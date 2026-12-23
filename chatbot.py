"""Finds the best answer for a student's question."""
import json
import re
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
DATA_FILE = DATA_DIR / "college_data.json"
ORDINALS = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth"]


def read_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def load_data():
    """Read the main file, then recognise extra files by their contents."""
    try:
        data = read_json(DATA_FILE)
    except (OSError, ValueError) as error:
        raise RuntimeError(f"Cannot read {DATA_FILE.name}: {error}") from error
    extra = {}
    for path in DATA_DIR.glob("*.json"):
        if path == DATA_FILE:
            continue
        try:
            content = read_json(path)
        except (OSError, ValueError):
            print(f"Warning: could not read {path.name}")
            continue
        if not isinstance(content, dict) or "topics" in content:
            continue  # skip backups of the main file
        if "eligibility_by_program" in content:
            extra["admission"] = content
        elif "application_guidance" in content:
            extra["scholarships"] = content
        elif "chatbot_guidance" in content:
            extra["careers"] = content
        elif "credit_hours_note" in content:
            extra["syllabus"] = content
    data["extra"] = extra
    return data


# Read the files once at startup. Restart the app after editing any JSON file.
DATA = load_data()


def clean(text):
    """'What is the FEE?' becomes ' what is the fee ' for whole-word matching."""
    text = text.lower().replace("bscit", "bsccsit")  # common short spelling
    return " " + " ".join(re.findall(r"[a-z0-9]+", text)) + " "


def find_topic(data, question):
    """Return the topic whose keywords match best, or None."""
    by_id = {topic["id"]: topic for topic in data["topics"]}
    # "hostel fee" is about the hostel, not tuition fees
    if any(f" {word} " in question for word in ("hostel", "transport", "transportation", "bus")):
        return by_id["facilities"]
    if " elective " in question or " electives " in question:
        return by_id["syllabus"]

    # "requirement of BSc CSIT" is an admission question
    words = set(question.split())
    if words & {"requirement", "requirements", "requirment", "criteria"}:
        if not words & {"attendance", "scholarship", "scholarships"}:
            return by_id["admission"]

    if words & {"focus", "emerging"}:
        return by_id["career_focus"]

    best_topic, best_score = None, 0
    for topic in data["topics"]:
        score = sum(len(clean(word).split())
                    for word in topic["keywords"] if clean(word) in question)
        if topic["id"] in ("greeting", "greetings"):
            score *= 0.5  # hello/bye only win when nothing else matches
        if score > best_score:
            best_topic, best_score = topic, score
    return best_topic


def find_programs(data, question):
    """Return the programs named in the question."""
    aliases = []

    for program in data["programs"]:
        names = program.get("aliases", [])
        names = names + [program["name"]]

        for alias in names:
            aliases.append((clean(alias), program))

    # Match longer names first (BBA-F before BBA).
    aliases.sort(key=lambda pair: len(pair[0]), reverse=True)

    found = []

    for alias, program in aliases:
        if alias and alias in question:
            question = question.replace(alias, " ")

            if program not in found:
                found.append(program)

    return found


def find_semester(question):
    """'semester 3', '3rd sem' and 'third semester' all give '3'."""
    match = (re.search(r" (?:semester|sem) ([1-8]) ", question)
             or re.search(r" ([1-8])(?:st|nd|rd|th)? (?:semester|sem) ", question))
    if match:
        return match.group(1)
    for number, word in enumerate(ORDINALS, start=1):
        if f" {word} semester " in question or f" {word} sem " in question:
            return str(number)
    return None


def bullets(items):
    return "\n".join(f"- {item}" for item in items)


def fee_answer(data, programs):
    fees = data["fees"]
    if not programs:
        totals = [f"{p['name']}: {fees['programs'][p['id']]['total']:,}"
                  for p in data["programs"]]
        return ("**Total fees (NPR)**\n" + bullets(totals)
                + "\nName a program to see its yearly and semester fees.")
    parts = []
    for program in programs:
        fee = fees["programs"][program["id"]]
        years = [f"Year {n}: {y:,} ({s:,} per semester)"
                 for n, (y, s) in enumerate(zip(fee["yearly"], fee["semester"]), 1)]
        parts.append(f"**{program['name']} fees (NPR)**\n"
                     + bullets(years + [f"Total: {fee['total']:,}"]))
    return "\n\n".join(parts) + "\n\n" + fees["note"]


def timing_answer(data, programs):
    times = [f"{p['name']}: {data['class_timings'].get(p['id'], 'Not added yet')}"
             for p in programs or data["programs"]]
    return "**Class timings**\n" + bullets(times)


def faculty_answer(data):
    heads = [f"{d['name']}: {d['hod']}" for d in data["departments"]]
    return "**Departments and HODs**\n" + bullets(heads)


def admission_answer(data, topic, programs, question):
    admissions = data["admissions"]
    if " document " in question or " documents " in question:
        return "**Required documents**\n" + bullets(admissions["required_documents"])
    if not programs:
        return topic["answer"]
    extra = data["extra"].get("admission", {})
    by_program = extra.get("eligibility_by_program", {})
    parts = []
    for program in programs:
        details = by_program.get(program["name"])
        if details:
            text = ("Academic:\n" + bullets(details["academic_requirement"])
                    + "\n\nEntrance:\n- " + details["entrance_requirement"])
        else:
            text = admissions["program_requirements"][program["id"]].strip()
        parts.append(f"**{program['name']} requirements**\n{text}")
    parts.append("These are reference criteria. Check the official admission notice.")
    return "\n\n".join(parts)


def syllabus_answer(data, topic, programs, question):
    syllabus = data["extra"].get("syllabus", {}).get("programs")
    if not syllabus:
        return topic["answer"]
    if not programs:
        return "Which program? For example: **BSc CSIT semester 1 subjects**."
    semester = find_semester(question)
    wants_electives = " elective " in question or " electives " in question
    parts = []
    for program in programs:
        name = program["name"]
        info = syllabus.get(name, {})
        semesters = (info.get("semesters")
                     or info.get("previously_collected_semester_subject_names", {}))
        areas = info.get("known_subject_areas") or info.get("focus_areas")

        if wants_electives and info.get("electives"):
            groups = [f"**{key.replace('_', ' ').title()}:** {', '.join(value)}"
                      for key, value in info["electives"].items()]
            parts.append(f"**{name} electives**\n" + "\n".join(groups))
        elif semester in semesters:
            subjects = [s if isinstance(s, str)
                        else f"{s['subject_name']} ({s['credit_hours']} cr)"
                        for s in semesters[semester]]
            parts.append(f"**{name}, semester {semester}**\n" + bullets(subjects))
        elif semester:
            parts.append(f"Semester {semester} subjects for {name} are not available yet.")
        elif semesters:
            parts.append(f"{name}: subjects are available for semester "
                         f"{', '.join(semesters)}. Which semester?")
        elif areas:
            parts.append(f"**{name} subject areas**\n" + bullets(areas))
        else:
            parts.append(topic["answer"])
    return "\n\n".join(parts)


def career_answer(data, topic, programs, question):
    """Show only the part that was asked for."""
    careers = data["extra"].get("careers", {})
    words = set(question.replace(" career focus ", " focus ").split())
    sections = []
    if words & {"career", "careers"}:
        sections.append(("career_pathways", "Career paths"))
    if "emerging" in words:
        sections.append(("emerging_fields", "Emerging fields"))
    if words & {"focus", "specialization"} or not sections:
        sections.insert(0, ("academic_focus_areas", "Focus areas"))

    parts = []
    for program in programs:
        info = careers.get("programs", {}).get(program["name"])
        if info:
            for key, title in sections:
                parts.append(f"**{program['name']} {title.lower()}**\n" + bullets(info[key]))
    return "\n\n".join(parts) or topic["answer"]


def scholarship_answer(data, topic):
    info = data["extra"].get("scholarships")
    if not info:
        return topic["answer"]
    items = [f"**{s['name']}:** {s['benefit']} {s['eligibility']}"
             for s in info["scholarships"]]
    return ("**Scholarships**\n" + bullets(items) + "\n\n"
            + " ".join(info["application_guidance"]))


def program_answer(data, programs):
    parts = []
    for program in programs:
        total = data["fees"]["programs"][program["id"]]["total"]
        parts.append(f"**{program['name']}**\n" + bullets([
            f"Duration: {program['duration']} ({program['semesters']} semesters)",
            f"Class time: {data['class_timings'][program['id']]}",
            f"Total fee: NPR {total:,}"]))
    return "\n\n".join(parts)


def principal_answer(data):
    info = data.get("principal", {})
    if not info.get("name"):
        return "Principal details have not been added yet."
    lines = [f"{key.title()}: {value}" for key, value in info.items() if value]
    return "**Principal**\n" + bullets(lines)


def get_answer(question, earlier_questions=()):
    """The one function that app.py calls."""
    data = DATA

    # "BCA fees and BBA eligibility" is two questions, so answer each one
    pieces = re.split(r"\band\b", question, flags=re.IGNORECASE)
    if len(pieces) == 2 and all(
            find_topic(data, clean(p)) and find_programs(data, clean(p)) for p in pieces):
        return "\n\n".join(get_answer(p) for p in pieces)

    cleaned = clean(question)
    topic = find_topic(data, cleaned)
    programs = find_programs(data, cleaned)

    # Remember the latest topic and program from earlier questions
    last_topic, last_programs = None, []
    for earlier in earlier_questions:
        text = clean(earlier)
        last_topic = find_topic(data, text) or last_topic
        last_programs = find_programs(data, text) or last_programs

    # Follow-ups such as "BCA" or "semester 2" reuse the earlier topic
    if topic is None and last_topic:
        if programs and last_topic["id"] in (
                "fees", "timings", "admission", "syllabus", "career_focus"):
            topic = last_topic
        elif find_semester(cleaned):
            topic = last_topic

    if topic is None:
        return program_answer(data, programs) if programs else data["fallback"]

    # "semester 2" keeps the program from earlier
    if topic["id"] == "syllabus" and not programs:
        programs = last_programs

    kind = topic["id"]
    if kind == "fees":
        return fee_answer(data, programs)
    if kind == "timings":
        return timing_answer(data, programs)
    if kind == "principal":
        return principal_answer(data)
    if kind == "faculty":
        return faculty_answer(data)
    if kind == "admission":
        return admission_answer(data, topic, programs, cleaned)
    if kind == "syllabus":
        return syllabus_answer(data, topic, programs, cleaned)
    if kind == "career_focus":
        return career_answer(data, topic, programs, cleaned)
    if kind == "scholarships":
        return scholarship_answer(data, topic)
    return topic["answer"]


if __name__ == "__main__":
    print("Extra files loaded:", ", ".join(DATA["extra"]) or "none")
    history = []
    print("Ask a question, or type quit.")
    while True:
        question = input("You: ")
        if question.lower() == "quit":
            break
        print("Bot:", get_answer(question, history))
        history.append(question)