"""
Smart Study Planner Agent - a utility-based intelligent agent (BTAM531 CIA-3)

Agent cycle:  PERCEIVE (subjects, exam dates, difficulty, free hours)
              -> DECIDE (utility score for each subject, every day)
              -> ACT (create a day-by-day study timetable)

Utility score  U = 0.6 * urgency + 0.4 * difficulty
   urgency    = 3 / (3 + days_left)   -> closer exam = higher urgency (0 to 1)
   difficulty = rating / 5            -> harder subject = higher value (0 to 1)
Daily hours are shared between subjects in proportion to their utility.
The plan is recalculated for every day, so it adapts as exams get closer.
"""
import csv
from dataclasses import dataclass
from datetime import date, datetime, timedelta

W_URGENCY, W_DIFFICULTY = 0.6, 0.4


@dataclass
class Subject:
    name: str
    exam_date: date
    difficulty: int  # 1 (easy) to 5 (very hard)


class StudyPlannerAgent:
    """Utility-based agent: perceive -> decide -> act."""

    def __init__(self, slot_hours=0.25):
        self.slot = slot_hours
        self.subjects, self.today, self.hours_per_day = [], date.today(), 6
        self.plan = {}

    # ---- PERCEIVE ----
    def perceive(self, subjects, hours_per_day, today=None):
        self.subjects = subjects
        self.hours_per_day = hours_per_day
        self.today = today or date.today()

    # ---- DECIDE ----
    def utility(self, subject, on_day):
        days_left = (subject.exam_date - on_day).days
        if days_left <= 0:
            return None  # exam already over or happening today
        urgency = 3 / (3 + days_left)
        difficulty = subject.difficulty / 5
        return W_URGENCY * urgency + W_DIFFICULTY * difficulty

    def ranking(self, on_day=None):
        """Subjects sorted from highest to lowest priority."""
        on_day = on_day or self.today
        rows = []
        for s in self.subjects:
            u = self.utility(s, on_day)
            if u is not None:
                rows.append((s, (s.exam_date - on_day).days, u))
        return sorted(rows, key=lambda r: r[2], reverse=True)

    def _allocate(self, utilities, total_slots):
        """Split time slots in proportion to utility (largest-remainder method)."""
        total = sum(utilities.values())
        raw = {k: v / total * total_slots for k, v in utilities.items()}
        base = {k: int(v) for k, v in raw.items()}
        leftover = total_slots - sum(base.values())
        for k in sorted(raw, key=lambda k: raw[k] - base[k], reverse=True)[:leftover]:
            base[k] += 1
        return {k: v * self.slot for k, v in base.items() if v > 0}

    def decide(self, days=7):
        self.plan = {}
        total_slots = int(self.hours_per_day / self.slot)
        for i in range(days):
            day = self.today + timedelta(days=i)
            utilities = {}
            for s in self.subjects:
                u = self.utility(s, day)
                if u is not None:
                    utilities[s.name] = u
            exams = [s.name for s in self.subjects if s.exam_date == day]
            if not utilities and not exams:
                break
            alloc = self._allocate(utilities, total_slots) if utilities else {}
            self.plan[day] = {"alloc": alloc, "exams": exams}
        return self.plan

    # ---- ACT ----
    def act(self):
        print(f"\nPriority ranking for today ({self.today}):")
        print(f"{'Rank':<6}{'Subject':<26}{'Days left':<11}{'Difficulty':<12}{'Score'}")
        print("-" * 62)
        for rank, (s, left, u) in enumerate(self.ranking(), 1):
            print(f"{rank:<6}{s.name:<26}{left:<11}{s.difficulty}/5{'':<8}{u:.2f}")

        print(f"\nStudy plan ({self.hours_per_day} hours/day):")
        for day, info in self.plan.items():
            print(f"\n{day.strftime('%a, %d %b %Y')}")
            for name, hrs in sorted(info["alloc"].items(), key=lambda x: -x[1]):
                print(f"   {name:<26}{hrs:g} h")
            for name in info["exams"]:
                print(f"   >> EXAM TODAY: {name}")

    def export_csv(self, path="study_plan.csv"):
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Date", "Subject", "Hours"])
            for day, info in self.plan.items():
                for name, hrs in info["alloc"].items():
                    w.writerow([day.isoformat(), name, hrs])
        print(f"Saved to {path}")


# ---- Sample data and command-line interface ----
def sample_subjects():
    t = date.today()
    return [
        Subject("Artificial Intelligence", t + timedelta(days=5), 4),
        Subject("Data Structures", t + timedelta(days=9), 5),
        Subject("Mathematics", t + timedelta(days=12), 3),
        Subject("Physics", t + timedelta(days=16), 2),
    ]


def ask_number(prompt, low, high, default=None):
    while True:
        raw = input(prompt).strip()
        if not raw and default is not None:
            return default
        try:
            v = float(raw)
            if low <= v <= high:
                return v
        except ValueError:
            pass
        print(f"  Enter a number between {low} and {high}.")


def ask_subjects():
    subjects = []
    while True:
        name = input("\nSubject name (press Enter to finish): ").strip()
        if not name:
            if subjects:
                return subjects
            print("  Add at least one subject.")
            continue
        while True:
            raw = input("  Exam date (YYYY-MM-DD): ").strip()
            try:
                exam = datetime.strptime(raw, "%Y-%m-%d").date()
                if exam <= date.today():
                    print("  Date must be in the future.")
                    continue
                break
            except ValueError:
                print("  Use the format YYYY-MM-DD, e.g. 2026-12-28")
        diff = int(ask_number("  Difficulty (1-5): ", 1, 5))
        subjects.append(Subject(name, exam, diff))


def run(subjects):
    hours = ask_number("Study hours per day [6]: ", 1, 16, default=6)
    days = int(ask_number("Days to plan [7]: ", 1, 30, default=7))
    agent = StudyPlannerAgent()
    agent.perceive(subjects, hours)
    agent.decide(days)
    agent.act()
    if input("\nSave plan to study_plan.csv? (y/n): ").strip().lower() == "y":
        agent.export_csv()


def main():
    print("=== Smart Study Planner Agent ===")
    while True:
        c = input("\n1) Demo with sample subjects  2) Enter my own subjects  3) Exit: ").strip()
        if c == "1":
            run(sample_subjects())
        elif c == "2":
            run(ask_subjects())
        elif c == "3":
            print("Good luck with your exams!")
            break
        else:
            print("Enter 1, 2 or 3.")


if __name__ == "__main__":
    main()
