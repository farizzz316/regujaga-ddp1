"""Gangguan acara, stabilitas data simulasi dan persetujuan recovery."""
import re
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

import _setup
from regujaga.engine import validate
from regujaga.operations import (close_incident, incident_state, mark_attendance, record_recovery, recovery, simulate)
from regujaga.web.store import create_event, empty_state, get_event


def event():
    s = empty_state("Uji recovery")
    for vid in ("A", "B", "C"):
        s["volunteers"][vid] = dict(id=vid, name=f"Relawan {vid}", division="Media",
            skills={"Foto": 2}, preferences=[], availability=[[480, 960]], max_tasks=3,
            max_minutes=360, rest=0, status="active", reserve=(vid == "C"), notes="")
    for pid, start in (("P1", 480), ("P2", 540)):
        s["positions"][pid] = dict(id=pid, name="Dokumentasi", division="Media",
            location="Aula", start=start, end=start+60, skills={"Foto": 2},
            priority="Critical", notes="")
    s["assignments"] = {"P1": "A", "P2": "B"}
    s["locks"] = {"P1": "A", "P2": "B"}
    return s


class OperationsTest(unittest.TestCase):
    def test_cancel_locked_keeps_other_lock_and_recommends_by_constraints(self):
        src = event()
        before = deepcopy(src)
        data = {"type": "cancel", "vid": "A"}
        altered, report = recovery(src, data)
        self.assertEqual(src, before)
        self.assertEqual(report["affected"], ["P1"])
        self.assertEqual(report["released"], {"P1": "A"})
        self.assertEqual(altered["locks"], {"P2": "B"})
        for plan in report["plans"].values():
            self.assertEqual(validate(altered, plan["assignment"]), [])
            self.assertEqual(plan["covered"], 2)
        candidates = {r["vid"]: r for r in report["recommendations"]["P1"]}
        self.assertTrue(candidates["A"]["blockers"])
        self.assertFalse(candidates["C"]["blockers"])
        applied = record_recovery(src, data, report["plans"]["minimal"]["assignment"], "minimal", 7)
        self.assertEqual(applied["volunteers"]["A"]["status"], "cancelled")
        self.assertEqual(applied["incidents"][0]["source_revision"], 7)
        self.assertEqual(applied["incidents"][0]["recovered"], ["P1"])
        self.assertEqual(applied["attendance"][0]["status"], "cancelled")
        self.assertEqual(src, before)

    def test_new_vacancy_created_by_replacement_keeps_incident_open(self):
        src = event()
        src["locks"] = {}
        # B menggantikan A pada P1; P2 yang ditinggalkan turut memerlukan tindak lanjut.
        state = record_recovery(src, {"type":"cancel","vid":"A"}, {"P1":"B"}, "global", 1)
        rec = state["incidents"][0]
        self.assertEqual(rec["remaining"], ["P2"])
        self.assertEqual(rec["affected"], ["P1","P2"])
        self.assertEqual(rec["status"], "open")

    def test_closing_open_incident_requires_coverage(self):
        src = event()
        src["incidents"].append(dict(id="I0",status="open",affected=["P1","P2"],remaining=["P1"]))
        src["assignments"].pop("P1")
        with self.assertRaisesRegex(ValueError,"P1"):
            close_incident(src, "I0")
        src["assignments"]["P1"] = "A"
        close_incident(src, "I0")
        self.assertEqual(src["incidents"][0]["status"], "resolved")
        self.assertEqual(src["incidents"][0]["remaining"], [])

    def test_eligibility_after_incident_changes(self):
        src = event()
        for kind, fields, affected in (
            ("late", {"arrival": "08:30", "vid":"A"}, ["P1"]),
            ("availability", {"start":"08:30", "end":"10:00", "vid":"A"}, ["P1"]),
            ("reschedule", {"start":"06:00", "end":"07:00", "pid":"P1"}, ["P1"]),
            ("demand", {"count":2, "pid":"P1"}, ["X003","X004"]),
            ("new", {"start":"08:00", "end":"09:00", "skill":"Audio", "name":"Panel",
                     "division":"Media", "location":"X", "priority":"Critical"}, ["X003"]),
        ):
            with self.subTest(kind=kind):
                s, impacts, _, _ = incident_state(src, dict(type=kind, **fields))
                self.assertEqual(impacts, affected)
                self.assertEqual(src["volunteers"]["A"]["availability"], [[480,960]])
                self.assertGreaterEqual(len(s["positions"]), 2)

    def test_all_scenarios_are_repeatable_and_read_only(self):
        src = event()
        before = deepcopy(src)
        for typ in ("random","selected","division","critical","delay","capacity","reserve","surge"):
            params = dict(scenario=typ, percent=30, repeat=4, amount=1, division="Media", vid="C", seed=9)
            with self.subTest(scenario=typ):
                results = simulate(src, params, ["A"])
                self.assertEqual(results, simulate(src, params, ["A"]))
                self.assertEqual(len(results["records"]), 4)
                self.assertLessEqual(results["mean"], 100)
                self.assertEqual(src, before)

    def test_invalid_parameters_and_shift_outside_hours(self):
        src = event()
        src["opens"] = 480
        with self.assertRaisesRegex(ValueError,"jam operasional"):
            incident_state(src, {"type":"reschedule","pid":"P1","start":"07:59","end":"09:00"})
        with self.assertRaises(ValueError):
            simulate(src, {"scenario":"random","repeat":999})
        with self.assertRaises(ValueError):
            record_recovery(src, {"type":"absent","vid":"A"}, {"P1":"A"}, "global", 1)

    def test_attendance_transitions_and_checkout_after_reassignment(self):
        src = event()
        with self.assertRaises(ValueError):
            mark_attendance(src,"P1","A","out")
        mark_attendance(src,"P1","A","late","2026-12-01T08:09:00+07:00")
        with self.assertRaises(ValueError):
            mark_attendance(src,"P1","A","present")
        src["assignments"].pop("P1")
        mark_attendance(src,"P1","A","out","2026-12-01T08:52:00+07:00")
        self.assertEqual(src["attendance"][0]["minutes"], 43)


class ApprovalTest(unittest.TestCase):
    def setUp(self):
        from regujaga.web import create_app
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.app = create_app({"DATABASE":str(Path(self.temp.name)/"s.db"),"TESTING":True})
        self.client = self.app.test_client()
        with self.app.app_context():
            self.eid = create_event(event())
        self.url = f"/e/{self.eid}/incidents"

    def test_preview_apply_replay_and_readonly_simulation(self):
        page = self.client.get(self.url)
        self.assertEqual(page.status_code, 200)
        token = re.search(rb'name="csrf_token" value="([^"]+)"', page.data).group(1).decode()
        data = {"rev":1,"type":"cancel","vid":"A","csrf_token":token}
        preview = self.client.post(self.url, data=data)
        self.assertEqual(preview.status_code, 200, preview.data[:300])
        proof = re.search(rb'name="proof" value="([^"]+)"', preview.data).group(1).decode()
        sim = self.client.post(f"/e/{self.eid}/simulate", data=dict(scenario="random", **data))
        self.assertEqual(sim.status_code, 200)
        with self.app.app_context():
            self.assertEqual(get_event(self.eid)[1],1)
        self.assertEqual(self.client.post(self.url,data=dict(action="apply",mode="global",proof="zz",**data)).status_code,400)
        apply = dict(action="apply", mode="minimal", proof=proof, **data)
        self.assertEqual(self.client.post(self.url, data=apply).status_code,302)
        self.assertEqual(self.client.post(self.url, data=apply).status_code,409)
        with self.app.app_context():
            s, rev = get_event(self.eid)
            self.assertEqual(rev,2)
            self.assertEqual(len(s["incidents"]),1)
            self.assertEqual(validate(s,s["assignments"]),[])
