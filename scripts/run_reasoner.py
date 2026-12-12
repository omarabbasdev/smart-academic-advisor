"""Runs HermiT on the ontology and prints inferred results. Needs: pip install owlready2 rdflib ; Java 8+.
Usage: python scripts/run_reasoner.py [path-to-owl]"""
import os, sys, tempfile
from owlready2 import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def reason(path):
    world = World()
    onto = world.get_ontology("file://" + os.path.abspath(path)).load()
    with onto:
        try:
            sync_reasoner_hermit(world, infer_property_values=True, debug=0)
        except OwlReadyInconsistentOntologyError:
            return world, onto, False
    return world, onto, True

def names(xs): return sorted(x.name for x in xs)

def report(world, onto):
    students = [i for i in onto.Student.instances()]
    out = {}
    for s in sorted(students, key=lambda x: x.name):
        types_ = sorted(c.name for c in s.is_a if hasattr(c, "name") and c.name not in ("Student",))
        out[s.name] = types_
    return out

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "ontology", "smart_academic_advisor.owl")
    world, onto, consistent = reason(path)
    print("CONSISTENT:", consistent)
    if consistent:
        for k, v in report(world, onto).items():
            print(f"{k}: {v}")
        print("Unsatisfiable classes:", list(world.inconsistent_classes()))
        print("CS301 requiresCourse (transitive):", names(set(onto.CS301.requiresCourse) | set(onto.CS301.hasPrerequisite)))
