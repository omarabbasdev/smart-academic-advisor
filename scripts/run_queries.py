"""Runs HermiT, copies the inferred class memberships into an RDF graph, then runs queries/queries.sparql with rdflib.
Usage: python scripts/run_queries.py"""
import os, re, sys
from owlready2 import *
import rdflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_reasoner import reason, ROOT

path = os.path.join(ROOT, "ontology", "smart_academic_advisor.owl")
world, onto, ok = reason(path)
assert ok, "ontology is inconsistent"
g = rdflib.Graph(); g.parse(path, format="xml")
for ind in onto.individuals():
    for c in ind.is_a:                      # after reasoning, is_a contains the inferred types
        if hasattr(c, "iri"):
            g.add((rdflib.URIRef(ind.iri), rdflib.RDF.type, rdflib.URIRef(c.iri)))
    for c in ind.INDIRECT_is_a:
        if hasattr(c, "iri") and c.iri.startswith(onto.base_iri):
            g.add((rdflib.URIRef(ind.iri), rdflib.RDF.type, rdflib.URIRef(c.iri)))
text = open(os.path.join(ROOT, "queries", "queries.sparql")).read()
prefix = "\n".join(l for l in text.splitlines() if l.startswith("PREFIX"))
for m in re.finditer(r"#QUERY (\w+)\n(SELECT.*?)(?=\n#|\Z)", text, re.S):
    print("==", m.group(1))
    for row in g.query(prefix + "\n" + m.group(2)):
        print("  ", " | ".join(str(x).split("#")[-1] for x in row))
