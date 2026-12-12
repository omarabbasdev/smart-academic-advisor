"""Builds ontology/smart_academic_advisor.owl (OWL 2 DL). Run: python scripts/build_ontology.py"""
import os, sys
from owlready2 import *

IRI = "http://example.org/smart-academic-advisor#"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# course: (title, credits, kind, [prerequisites])
COURSES = {
    "CS101":   ("Intro to Programming", 3, "Core", []),
    "MATH101": ("Discrete Mathematics", 3, "Core", []),
    "CS201":   ("Data Structures", 3, "Core", ["CS101"]),
    "CS210":   ("Databases", 3, "Elective", ["CS101"]),
    "CS202":   ("Algorithms", 3, "Core", ["CS201", "MATH101"]),
    "CS301":   ("Artificial Intelligence", 3, "Elective", ["CS202"]),
}
# student: (id, gpa, completed, enrolled_credits_this_term)
STUDENTS = {
    "Ali":  ("S1001", 3.2, ["CS101", "MATH101"], 15),
    "Mona": ("S1002", 3.7, ["CS101"], 12),
    "Sara": ("S1003", 3.9, ["CS101", "MATH101", "CS201", "CS202"], 21),
    "Karim": ("S1004", 2.8, [], 0),
}
MAX_CREDITS = 18

def build(students=STUDENTS, path=None, extra=None):
    onto = World().get_ontology(IRI)
    with onto:
        class Course(Thing): pass
        class CoreCourse(Course): pass
        class ElectiveCourse(Course): pass
        class Student(Thing): pass
        AllDisjoint([Course, Student])
        AllDisjoint([CoreCourse, ElectiveCourse])

        class requiresCourse(ObjectProperty, TransitiveProperty):
            domain = [Course]; range = [Course]
        class hasPrerequisite(requiresCourse): pass
        class isPrerequisiteOf(ObjectProperty):
            inverse_property = hasPrerequisite
        class hasCompleted(ObjectProperty):
            domain = [Student]; range = [Course]
        class isEnrolledIn(ObjectProperty):
            domain = [Student]; range = [Course]
        class creditHours(DataProperty, FunctionalProperty):
            domain = [Course]; range = [int]
        class courseTitle(DataProperty, FunctionalProperty):
            domain = [Course]; range = [str]
        class studentID(DataProperty, FunctionalProperty):
            domain = [Student]; range = [str]
        class gpa(DataProperty, FunctionalProperty):
            domain = [Student]; range = [float]
        class enrolledCredits(DataProperty, FunctionalProperty):
            domain = [Student]; range = [int]

        # --- individuals: courses
        C = {}
        for code, (title, cr, kind, pre) in COURSES.items():
            cls = CoreCourse if kind == "Core" else ElectiveCourse
            c = cls(code); c.courseTitle = title; c.creditHours = cr
            C[code] = c
        for code, (_, _, _, pre) in COURSES.items():
            for p in pre: C[code].hasPrerequisite.append(C[p])
            if not pre: C[code].is_a.append(hasPrerequisite.max(0, Course))   # closure: no prerequisites
        # --- individuals: students (closed-world closure on completed courses)
        S = {}
        for name, (sid, g, done, cred) in students.items():
            s = Student(name); s.studentID = sid; s.gpa = g; s.enrolledCredits = cred
            for d in done: s.hasCompleted.append(C[d])
            # closure axiom: the student completed ONLY these courses (needed for 'not completed' inference)
            s.is_a.append(hasCompleted.only(OneOf([C[d] for d in done])) if done else hasCompleted.max(0, Course))
            S[name] = s
        AllDifferent(list(C.values())); AllDifferent(list(S.values()))

        # --- defined classes (equivalent classes = the axioms that drive inference)
        class OverloadedStudent(Student): pass
        OverloadedStudent.equivalent_to = [Student & enrolledCredits.some(ConstrainedDatatype(int, min_exclusive=MAX_CREDITS))]
        class WithinCreditLimit(Student): pass
        WithinCreditLimit.equivalent_to = [Student & enrolledCredits.some(ConstrainedDatatype(int, max_inclusive=MAX_CREDITS))]

        blocked, eligible, ok = {}, {}, {}
        for code in COURSES:
            B = types.new_class("NotCompleted_" + code, (Student,))
            B.equivalent_to = [Student & Not(hasCompleted.value(C[code]))]
            blocked[code] = B
        for code, (_, _, _, pre) in COURSES.items():
            E = types.new_class("EligibleFor_" + code, (Student,))
            conds = [Student, Not(hasCompleted.value(C[code]))] + [hasCompleted.value(C[p]) for p in pre]
            E.equivalent_to = [And(conds)]
            eligible[code] = E
            if not pre: continue
            Bk = types.new_class("BlockedFrom_" + code, (Student,))
            Bk.equivalent_to = [And([Student, Not(hasCompleted.value(C[code])), Or([blocked[p] for p in pre])])]
            ok[code] = Bk
        class CanTakeAI(Student): pass       # shortcut class used in the demo
        CanTakeAI.equivalent_to = [eligible["CS301"]]
        class CourseWithoutPrerequisites(Course): pass
        CourseWithoutPrerequisites.equivalent_to = [Course & Not(hasPrerequisite.some(Course))]
        if extra: extra(onto, S, C)
    path = path or os.path.join(ROOT, "ontology", "smart_academic_advisor.owl")
    onto.save(file=path, format="rdfxml")
    return onto, path

if __name__ == "__main__":
    print(build()[1])
