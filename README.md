# Smart Study Planner Agent

**Course:** BTAM531 - Artificial Intelligence | **Assignment:** CIA-3

A utility-based intelligent agent in Python that decides how much time to give each subject every day and builds a study timetable before exams.

## Agent Design (PEAS)
| Element | Description |
|---|---|
| Performance | Time given to each subject matches its urgency and difficulty |
| Environment | Subjects, exam dates, difficulty ratings, daily free hours |
| Actuators | Prints the daily timetable and exports it to CSV |
| Sensors | User input (subjects, dates, difficulty, hours per day) |

**Agent type:** Utility-based agent. **Cycle:** Perceive -> Decide (utility scoring) -> Act (timetable).

## How the Agent Decides
For each subject, on each day:

```
urgency = 3 / (3 + days_left)      closer exam = higher urgency
difficulty = rating / 5            harder subject = higher value
Utility U = 0.6 * urgency + 0.4 * difficulty
```
Daily study hours are shared between subjects in proportion to their utility. The plan is recalculated every day, so time shifts towards subjects whose exams are getting close. Once an exam is over, that subject is removed and its time goes to the rest.

## Features
- Demo mode with sample subjects, or enter your own
- Priority ranking of subjects
- Day-by-day timetable with exam-day markers
- Export plan to `study_plan.csv`
- Input validation for dates and numbers

## How to Run
Requires Python 3.8+ (no external libraries).

```bash
python study_planner_agent.py
```

## Sample Output
```
Rank  Subject                   Days left  Difficulty  Score
1     Data Structures           9          5/5        0.55
2     Artificial Intelligence   5          4/5        0.55
3     Mathematics               12         3/5        0.36
4     Physics                   16         2/5        0.25

Sun, 13 Dec 2026
   Artificial Intelligence   2 h
   Data Structures           2 h
   Mathematics               1.25 h
   Physics                   0.75 h
```

## Project Structure
```
|-- study_planner_agent.py
|-- README.md
```
