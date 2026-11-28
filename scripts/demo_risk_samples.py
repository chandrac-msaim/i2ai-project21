"""
Sample students with risk flags, so the advisor caseload and review pages show highlighted rows (Spring 2027 demo).

    python scripts/demo_risk_samples.py            # build + submit one flagged schedule for 7 of Morgan Lee's students
    python scripts/demo_risk_samples.py --llm      # let the LLM word the flags (slower); default is the template text
    python scripts/demo_risk_samples.py --undo     # remove them again (same as the spring reset of demo_reset.py)

Nothing is faked: every schedule is built by the real pipeline, one trigger course is added through the same edit path
the student screen uses, and submitting runs Agent 4, so the flags come from the rules. Re-running first removes the
earlier samples. Needs APP_TODAY=2026-11-07 (Spring 2027 open) and a database loaded by load_data.py.

    student                    flag it shows
    Grace Sato      S0075      LOW_QPA            (QPA 2.33, below the 3.00 minimum)
    Yara Okoro      S0065      BEHIND_PACE        (one in-progress course is removed from her history: 36 units after 1 term)
    Chen Yamamoto   S0095      UNIT_OVERLOAD      (QPA 3.75, 55-60 units is allowed above 3.50)
    Elena Jung      S0080      UNDERGRAD_CAP      (an undergraduate course: petition, 12-unit cap)
    Quinn Martins   S0060      NEEDS_APPROVAL     (a course type that needs the advisor's special approval)
    Zoe Okoro       S0085      CONDITIONAL_PREREQ (a prerequisite still in progress)
    Ximena Zhang    S0090      LOW_SEATS          (a section with fewer than 3 seats left)
Priya, Daniel and Alex (the demo personas) are not touched; the other students stay without a schedule.
"""
import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import psycopg
import psycopg.rows

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.agents import build_draft  # noqa: E402
from app.config import get_settings  # noqa: E402
from app.db import SessionLocal  # noqa: E402
from app.llm import LLMClient  # noqa: E402
from app.models import Schedule  # noqa: E402
from app.services import schedule_lifecycle as lifecycle  # noqa: E402
from app.services import schedule_views as sv  # noqa: E402
from app.services.schedule_review import ComplianceBlocked, submit_for_review  # noqa: E402
from app.services.terms import plannable_terms  # noqa: E402
from demo_reset import ENROLLMENTS_FILE, reset_risk_samples  # noqa: E402
from load_data import database_url  # noqa: E402


@dataclass
class Who:
    role: str
    student_id: str | None = None
    advisor_id: str | None = None


# student id -> (flag it should raise, what the script looks for)
PLAN = {
    "S0075": "LOW_QPA",
    "S0065": "BEHIND_PACE",
    "S0095": "UNIT_OVERLOAD",
    "S0080": "UNDERGRAD_CAP",
    "S0060": "NEEDS_APPROVAL",
    "S0085": "CONDITIONAL_PREREQ",
    "S0090": "LOW_SEATS",
}


def candidates(db_url: str, flag: str, term: str, student: str) -> list[tuple[str, str | None]]:
    """(course_code, section_id or None) to try, best first, for the flag that needs a trigger course."""
    q = {
        "NEEDS_APPROVAL": """SELECT c.course_code, NULL FROM courses c JOIN course_offerings o USING (course_code)
                             JOIN course_types t ON t.type_code = c.type_code
                             WHERE o.term_code = %(term)s AND o.status = 'offered' AND t.needs_approval
                             ORDER BY c.course_code""",
        "UNDERGRAD_CAP": """SELECT c.course_code, NULL FROM courses c JOIN course_offerings o USING (course_code)
                            JOIN course_types t ON t.type_code = c.type_code
                            WHERE o.term_code = %(term)s AND o.status = 'offered' AND c.course_number < 600
                              AND NOT t.needs_approval AND c.units_default > 0 ORDER BY c.course_code""",
        "CONDITIONAL_PREREQ": """SELECT DISTINCT c.course_code, NULL FROM courses c JOIN course_offerings o USING (course_code)
                                 JOIN course_prerequisites p ON p.course_code = c.course_code
                                 JOIN enrollments e ON e.course_code = p.required_course_code
                                      AND e.student_id = %(student)s AND e.status = 'in_progress'
                                 WHERE o.term_code = %(term)s AND o.status = 'offered' AND c.course_number >= 600
                                   AND c.units_default > 0 ORDER BY c.course_code""",
        "LOW_SEATS": """SELECT course_code, section_id FROM sections
                        WHERE term_code = %(term)s AND status = 'offered' AND seats_left BETWEEN 1 AND 2 ORDER BY section_id""",
        "UNIT_OVERLOAD": """SELECT c.course_code, NULL FROM courses c JOIN course_offerings o USING (course_code)
                            WHERE o.term_code = %(term)s AND o.status = 'offered' AND c.course_number >= 600
                              AND c.units_default = 6 ORDER BY c.course_code""",
    }[flag]
    with psycopg.connect(db_url) as conn:
        conn.execute("SET search_path TO advisor, public")
        return [(r[0], r[1]) for r in conn.execute(q, {"term": term, "student": student})]


def raised(view: sv.ScheduleView, flag: str, course: str) -> bool:
    """Does the live view show the trigger for this flag? (Same facts Agent 4 will read when the student submits.)"""
    item = next((i for i in view.items if i.course_code == course), None)
    if flag == "UNIT_OVERLOAD":
        return float(view.total_units) > view.max_units
    if item is None:
        return False
    rule = {"NEEDS_APPROVAL": "APPROVAL", "UNDERGRAD_CAP": "LEVEL", "CONDITIONAL_PREREQ": "PREREQ"}.get(flag)
    if rule:
        return any(x.startswith(rule) for x in item.issues)
    return item.seats_left is not None and item.seats_left < 3  # LOW_SEATS


def try_add(db, schedule: Schedule, today, course: str, section_id: str | None, make_room: bool):
    """Add one course the way the student screen does. Returns the new view, or None if the rules refuse it."""
    before = {sv.blocking_key(b) for b in sv.schedule_view(db, schedule, today).blocking}
    try:
        if make_room:  # keep the draft within the standard limit: drop an elective the AI added
            view = sv.schedule_view(db, schedule, today)
            spare = [i for i in view.items if i.item_type == "elective" and not i.is_locked]
            if spare and float(view.total_units) + 12 > view.max_units:
                sv.edit_items(db, schedule, "remove", spare[-1].course_code, None, None)
        sv.edit_items(db, schedule, "add", course, section_id, None)
    except (sv.InvalidEdit, lifecycle.ItemError):
        db.rollback()
        return None
    view = sv.schedule_view(db, schedule, today)
    if [b for b in view.blocking if sv.blocking_key(b) not in before]:
        db.rollback()
        return None
    return view


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--undo", action="store_true", help="remove the sample schedules and flags, restore history")
    ap.add_argument("--llm", action="store_true", help="let the LLM word flags and explanations (slower)")
    args = ap.parse_args()
    url = database_url()

    with psycopg.connect(url) as conn:  # always start clean, so a second run gives the same result
        conn.execute("SET search_path TO advisor, public")
        removed = reset_risk_samples(conn)
        conn.commit()
    if args.undo:
        print("Removed:", ", ".join(f"{k} {v}" for k, v in removed.items()))
        return

    today = get_settings().today()
    llm = LLMClient() if args.llm else LLMClient(provider="template")
    with SessionLocal() as db:
        term = next((t.term_code for t in plannable_terms(db, today)), None)
        if term is None:
            sys.exit(f"No term is open on {today}. Set APP_TODAY=2026-11-07 in .env (Spring 2027).")
        print(f"Today {today}, term {term}, text from {llm.provider}.\n")

        saved_rows = []
        for sid, flag in PLAN.items():
            if flag in ("BEHIND_PACE", "CONDITIONAL_PREREQ"):  # a small, recorded change of history (put back by the reset)
                with psycopg.connect(url) as conn:
                    conn.execute("SET search_path TO advisor, public")
                    conn.row_factory = psycopg.rows.dict_row
                    if flag == "BEHIND_PACE":  # drop one in-progress course: fewer units than the pace needs
                        row = conn.execute("""SELECT * FROM enrollments WHERE student_id = %s AND status = 'in_progress'
                                              AND units >= 12 ORDER BY units DESC, enrollment_id LIMIT 1""", (sid,)).fetchone()
                        if row:
                            conn.execute("DELETE FROM enrollments WHERE enrollment_id = %s", (row["enrollment_id"],))
                    else:  # a finished prerequisite becomes "in progress": courses that need it become conditional
                        row = conn.execute("""SELECT e.* FROM enrollments e WHERE e.student_id = %s AND e.status = 'completed'
                                              AND EXISTS (SELECT 1 FROM course_prerequisites p
                                                          JOIN course_offerings o ON o.course_code = p.course_code
                                                               AND o.term_code = %s AND o.status = 'offered'
                                                          WHERE p.required_course_code = e.course_code)
                                              ORDER BY e.enrollment_id LIMIT 1""", (sid, term)).fetchone()
                        if row:
                            conn.execute("UPDATE enrollments SET status = 'in_progress', grade = NULL WHERE enrollment_id = %s",
                                         (row["enrollment_id"],))
                    conn.commit()
                    if row:
                        saved_rows.append(row)
                        ENROLLMENTS_FILE.write_text(json.dumps(saved_rows, default=str), encoding="utf-8")

            kw = {"llm": llm, "today": today, "commit": True}
            out = build_draft(db, sid, term, replace=True, **kw).schedule.output
            schedule = db.get(Schedule, out.schedule_id)
            note = "no trigger course needed"
            if flag in ("NEEDS_APPROVAL", "UNDERGRAD_CAP", "CONDITIONAL_PREREQ", "LOW_SEATS", "UNIT_OVERLOAD"):
                note = "no trigger course accepted by the rules"
                added = []
                for course, section in candidates(url, flag, term, sid)[:80]:
                    view = try_add(db, schedule, today, course, section, make_room=flag != "UNIT_OVERLOAD")
                    if view is None:
                        continue
                    if flag == "UNIT_OVERLOAD":  # keep adding 6-unit electives until the total is above the standard limit
                        added.append(course)
                        db.commit()
                        if float(view.total_units) > view.max_units:
                            note = f"added {', '.join(added)} ({float(view.total_units):g} units)"
                            break
                        continue
                    if raised(view, flag, course):
                        db.commit()
                        note = f"added {course}"
                        break
                    sv.edit_items(db, schedule, "remove", course, None, None)  # no trigger: take it out again
                    db.commit()
            try:
                res = submit_for_review(db, Who("student", student_id=sid), schedule.schedule_id, **kw)
            except ComplianceBlocked as exc:
                print(f"{sid} {flag:<19} submit blocked: {exc}")
                continue
            codes = sorted({f.flag_code for f in res.risk.flags})
            status = "OK " if flag in codes else "MISSING"
            print(f"{status} {sid} wanted {flag:<19} got {', '.join(codes) or 'none':<40} ({note})")

    print("\nOpen http://localhost:5173/advisor as morgan.lee@demo.graydi.local (password demo1234).")
    print("Remove the samples again with: python scripts\\demo_risk_samples.py --undo   (or demo_reset.py)")


if __name__ == "__main__":
    main()
