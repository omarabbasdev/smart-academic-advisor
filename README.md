# Smart Academic Advisor (OWL ontology)

Fundamentals of AI, Project 2. A small OWL 2 DL ontology of a fictional course catalog. A reasoner infers which courses a student can take next term, which prerequisite blocks them, and who is over the credit limit.

## 1. Problem definition
- **Intended user:** an academic advisor (or a student) at a fictional university.
- **Knowledge modelled:** courses (core / elective), credit hours, prerequisites (direct and transitive), students, their GPA, completed courses, and credits enrolled this term (limit 18).
- **Questions the system answers:**
  1. Which students are eligible for course X next term?
  2. Which students are blocked from X, and which missing prerequisite blocks them?
  3. Which students exceed the 18-credit limit?
  4. Which courses does X need, directly or indirectly?
  5. Is the data consistent (e.g. nobody is both a Student and a Course)?

## 2. Files
| Path | What |
|---|---|
| `ontology/smart_academic_advisor.owl` | The ontology (RDF/XML), including the sample individuals |
| `data/courses.csv`, `data/students.csv` | Human-readable copy of the sample individuals |
| `queries/dl_queries.txt` | DL queries for Protégé |
| `queries/queries.sparql` | SPARQL versions (run on inferred data by `scripts/run_queries.py`) |
| `scripts/build_ontology.py` | Regenerates the .owl (single source of the model) |
| `scripts/run_reasoner.py` | Runs HermiT, prints consistency and inferences |
| `scripts/run_queries.py` | Runs the SPARQL queries after reasoning |
| `tests/run_tests.py` | Runs all test cases, writes `tests/TEST_RESULTS.md` |
| `tests/TEST_RESULTS.md` | Testing table: input / expected / actual |
| `docs/STUDY_SHEET_AR.md` | Study sheet for the live discussion (Egyptian Arabic) |

No SWRL rules are used, so there are no rule files. Everything is plain OWL 2 DL and works with the HermiT reasoner bundled in Protégé.

## 3. Model summary
- **Classes:** `Course` (`CoreCourse`, `ElectiveCourse`), `Student`. `Course` and `Student` are disjoint; `CoreCourse` and `ElectiveCourse` are disjoint.
- **Object properties:** `hasPrerequisite` (sub-property of the transitive `requiresCourse`), `isPrerequisiteOf` (inverse), `hasCompleted`, `isEnrolledIn`.
- **Data properties (functional):** `creditHours`, `courseTitle`, `studentID`, `gpa`, `enrolledCredits`.
- **Defined (inferred) classes:**
  - `EligibleFor_<course>` = Student and not completed the course and completed every prerequisite.
  - `NotCompleted_<course>` = Student and not (hasCompleted value course).
  - `BlockedFrom_<course>` = Student and not completed the course and (NotCompleted_p1 or NotCompleted_p2 ...).
  - `CanTakeAI` = `EligibleFor_CS301`.
  - `OverloadedStudent` = Student and enrolledCredits some int[> 18]; `WithinCreditLimit` is the complement side (<= 18).
  - `CourseWithoutPrerequisites` = Course and not (hasPrerequisite some Course).
- **Closed-world closure axioms:** OWL is open-world, so "has not completed X" cannot be inferred from missing facts. Each student therefore carries `hasCompleted only {the courses listed}` and every course without prerequisites carries `hasPrerequisite max 0`. When you change a student's completed courses, update this closure too (see step 5 of the demo).

## 4. How to open it
1. Install Protégé 5.6.x (https://protege.stanford.edu).
2. File > Open > `ontology/smart_academic_advisor.owl`.
3. Reasoner menu > choose **HermiT** > **Start reasoner**. The status bar should show no inconsistency.

## 5. Reproduce each result in Protégé
| Result | Where |
|---|---|
| Consistency | Start HermiT; no red "inconsistent" message. Reasoner > Explain... if one ever appears |
| Eligibility / blocked | DL Query tab, run lines Q1 to Q8 of `queries/dl_queries.txt`, tick "Instances" |
| Which prerequisite blocks | Q5 and Q6 (Ali is blocked from CS202 only because of CS201) |
| Transitive prerequisites | Q9, or Individuals > CS301 > inferred property assertions (yellow) |
| Fact change | Individuals > Ali: add `hasCompleted CS201`, and edit his Types entry `hasCompleted only {CS101, MATH101}` to `hasCompleted only {CS101, MATH101, CS201}`. Then Reasoner > Synchronize reasoner. Ali moves from `BlockedFrom_CS202` to `EligibleFor_CS202` |

## 6. Reproduce from the command line
```bash
pip install owlready2 rdflib      # Java 8+ required (HermiT is bundled with owlready2)
python scripts/build_ontology.py  # optional: regenerate the .owl
python scripts/run_reasoner.py    # consistency + inferred classes per student
python scripts/run_queries.py     # SPARQL results on inferred data
python tests/run_tests.py         # 13 test cases -> tests/TEST_RESULTS.md (exit code 0 if all pass)
```

## 7. Sample inferences (baseline data)
- Eligible for CS201: Ali, Mona. Blocked from CS202: Ali, Karim, Mona.
- Ali is blocked from CS202 only by CS201 (he already has MATH101).
- Sara can take CS301 (AI) and is over the 18-credit limit (21).
- CS301 requires CS101, CS201, CS202, MATH101 (transitive).
- Change fact: Ali completes CS201, so he becomes eligible for CS202.

