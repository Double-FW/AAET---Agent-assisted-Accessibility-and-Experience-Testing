"""End-to-end metadata-only review calls against the actual locked Git corpus."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from aaet_integration import ReviewSession, error
from aaet_readiness import validate
from aaet_repository import CURRENT, HISTORICAL


def call(session, name, args):
    raw = json.dumps({"contract_version":"1.0.0","operation":name,"arguments":args}).encode()
    response = session.invoke(raw)
    validate("integration-response",response)
    return response


def result(session, name, args):
    response = call(session,name,args)
    if response["status"] != "ok":
        raise ValueError("Integration operation rejected: " + name + " / " + response["code"])
    return response["result"]


def check(root):
    aaet = HISTORICAL
    chatbots = "Double-FW/Accessible-Chatbots"
    session = ReviewSession(audience="authorised_reviewer",capabilities=["federated_review"],
                            allowed_repositories=[CURRENT,chatbots],federated_root=root)
    ambiguous = result(session,"lookup_record",{"kind":"record_id","identifier":"M01"})
    if not (ambiguous["lookup_status"] == "scope_required" and not ambiguous["hits"]):
        raise ValueError("Pinned integration acceptance check failed")
    if not (set(ambiguous["candidate_repositories"]) == {aaet,chatbots}):
        raise ValueError("Pinned integration acceptance check failed")
    hit = result(session,"lookup_record",{"kind":"record_id","identifier":"M01","repository":aaet})["hits"][0]
    renamed = result(session,"lookup_record",{"kind":"record_id","identifier":"M01","repository":CURRENT})["hits"][0]
    if renamed != hit or not hit["permalink"].startswith("https://github.com/" + CURRENT + "/blob/"):
        raise ValueError("Renamed domain must preserve the frozen locator and use the canonical URL")
    if call(session,"search_guidance",{"query":"test", "repositories":[CURRENT,aaet]}) != error("invalid_request"):
        raise ValueError("Duplicate rename aliases incorrectly accepted")
    keys = ("chunk_id","repository","source_revision","source_blob","line_start","line_end","source_id")
    locator = {k:hit[k] for k in keys}
    checked = result(session,"check_citations",{"citations":[locator]})
    if not (checked["verified_locator_count"] == 1 and checked["evidence_sufficiency"] == "not_assessed"):
        raise ValueError("Pinned integration acceptance check failed")
    if not (checked["answer_decision"] is None):
        raise ValueError("Pinned integration acceptance check failed")
    if call(session,"check_citations",{"citations":[dict(locator,repository=CURRENT)]}) != error("invalid_record"):
        raise ValueError("Rename must not rewrite frozen citation identity")
    for key, value in (("source_blob","0"*40),("source_revision","0"*40),("line_start",hit["line_start"]+1)):
        if not (call(session,"check_citations",{"citations":[dict(locator,**{key:value})]}) == error("invalid_record")):
            raise ValueError("Pinned integration acceptance check failed")
    if not (call(session,"check_citations",{"citations":[locator,dict(locator,line_end=locator["line_end"]+1)]}) == error("invalid_request")):
        raise ValueError("Pinned integration acceptance check failed")
    if not (call(session,"check_citations",{"citations":[dict(locator,repository="Double-FW/Cosmos-UX-Design")]}) == error("not_authorised")):
        raise ValueError("Pinned integration acceptance check failed")
    for method in ("fielded_lexical","complementary_lexical","conservative_clause"):
        hits = result(session,"search_guidance",{"query":"agent handoff review","method":method,
                                                 "repositories":[chatbots],"limit":5})
        if not (hits["hits"] and set(r["repository"] for r in hits["hits"]) == {chatbots}):
            raise ValueError("Pinned integration acceptance check failed")
        if not (hits["answer_decision"] is None):
            raise ValueError("Pinned integration acceptance check failed")
    narrowed = ReviewSession(audience="authorised_reviewer",capabilities=["federated_review"],
                             allowed_repositories=[aaet],federated_root=root)
    scoped = result(narrowed,"lookup_record",{"kind":"record_id","identifier":"M01"})
    if not (scoped["candidate_repositories"] == [aaet] and not scoped["hits"]):
        raise ValueError("Pinned integration acceptance check failed")
    if not (call(narrowed,"lookup_record",{"kind":"record_id","identifier":"M01","repository":chatbots}) == error("not_authorised")):
        raise ValueError("Pinned integration acceptance check failed")
    if not (call(narrowed,"check_citations",{"citations":[dict(locator,repository=chatbots)]}) == error("not_authorised")):
        raise ValueError("Pinned integration acceptance check failed")
    print("Verified pinned review operations, scoped collision handling, citation tampering and restricted retrieval; no answer decision.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repos",required=True,type=Path)
    check(parser.parse_args().repos)
