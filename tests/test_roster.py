"""Alur CRUD, isolasi, konversi legacy dan dataset ReguJaga 2."""
from io import BytesIO
from pathlib import Path
import re
import tempfile
import unittest
import _setup

from regujaga.datasets import SCENARIOS, demo_state
from regujaga.web import create_app
from regujaga.web.store import empty_state, get_event, validate_state
from regujaga.web.roster import availability


def sample_files():
    return {"volunteers": (BytesIO(b"id,name,roles,available_slots,max_tasks\nV1,Ayu,R,S2;S10,2\n"), "people.csv"),
            "positions": (BytesIO(b"id,slot,role,location\nP1,S2,R,Aula\nP2,S10,R,Aula\n"), "seats.csv")}


class RosterTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = create_app(dict(TESTING=True, DATABASE=str(Path(directory.name) / "app.sqlite")))
        self.client = self.app.test_client()
        self.client.get("/events")
        with self.client.session_transaction() as session:
            self.csrf = session["csrf_token"]
        r = self.post("/events", dict(action="create",name="Seminar"))
        self.assertEqual(r.status_code,302)
        self.eid = int(r.location.split("/")[2])
        self.base = f"/e/{self.eid}"

    def post(self, path, data):
        return self.client.post(path, data={"csrf_token": self.csrf, **data})

    def current(self):
        with self.app.app_context():
            return get_event(self.eid)

    def submit(self, route, data):
        return self.post(self.base + route, {"rev":self.current()[1], **data})

    def test_legacy_preview_is_signed_scoped_and_atomic(self):
        before = self.current()
        preview = self.submit("/import", {"action":"preview", **sample_files()})
        self.assertEqual(preview.status_code,200)
        token = re.search(r'name="token" value="([^"]+)"', preview.get_data(as_text=True))[1]
        self.assertEqual(self.current(),before)
        other = self.post("/events", dict(name="B", action="create")).location.rstrip("/")
        data = dict(action="apply", token=token)
        self.assertEqual(self.post(other + "/import",dict(data, rev=before[1])).status_code,409)
        self.assertEqual(self.submit("/import",dict(data, token="bad")).status_code,400)
        self.assertEqual(self.submit("/import",data).status_code,302)
        s, rev = self.current()
        self.assertEqual([s["positions"][p]["start"] for p in ("P1","P2")], [0,60])
        self.assertEqual(self.submit("/import", {"action":"preview", **sample_files()}).status_code,400)
        self.assertEqual(self.current()[1],rev)

    def test_create_edit_bulk_delete_volunteer(self):
        fields = dict(action="add",id="V1",name="Ayu",skills="R:2",availability="08:00-10:00;10:00-11:00",
                      preferences="R", division="Divisi R", max_tasks=2,max_minutes=200,rest=10,status="active")
        self.assertEqual(self.submit("/volunteers",fields).status_code,302)
        self.assertEqual(self.current()[0]["volunteers"]["V1"]["availability"],[[480,660]])
        self.assertEqual(self.submit("/volunteers",fields).status_code,400)
        self.assertEqual(self.submit("/volunteers",dict(fields,action="edit",name="Ayu B")).status_code,302)
        self.assertEqual(self.submit("/volunteers",dict(action="bulk",selected=["V1","asing"],reserve="yes")).status_code,400)
        self.assertFalse(self.current()[0]["volunteers"]["V1"]["reserve"])
        self.assertEqual(self.submit("/volunteers",dict(action="bulk",selected="V1",reserve="yes")).status_code,302)
        filtered=self.client.get(self.base+"/volunteers?q=Ayu&status=active&when=09:00&skill=R")
        self.assertIn("Ayu B", filtered.get_data(as_text=True))
        self.assertNotIn("Ayu B", self.client.get(self.base+"/volunteers?when=11:00").get_data(as_text=True))
        self.assertEqual(self.client.get(self.base+"/volunteers?profile=V1").status_code,200)
        self.assertEqual(self.submit("/volunteers",dict(action="delete",id="V1")).status_code,400)
        self.assertEqual(self.submit("/volunteers",dict(action="delete",id="V1",confirmed="yes")).status_code,302)

    def test_multiple_positions_collision_and_event_copy(self):
        p=dict(id="P1",action="add",name="Petugas",start="09:00",end="10:00",location="Aula",
               skills="R",priority="Critical",count=3)
        self.assertEqual(self.submit("/positions",p).status_code,302)
        self.assertEqual(len(self.current()[0]["positions"]),3)
        dup = self.submit("/settings",dict(action="duplicate",new_name="Salinan"))
        copy_id = int(dup.location.split("/")[2])
        with self.app.app_context():
            copy,_ = get_event(copy_id)
        self.assertEqual(len(copy["positions"]),3)
        self.assertEqual(copy["volunteers"],{})
        self.assertEqual(self.submit("/positions",dict(p,id="P1-2",count=2)).status_code,400)
        self.assertEqual(self.submit("/positions",dict(p,action="edit",end="08:00")).status_code,400)
        self.assertEqual(self.submit("/positions",dict(action="delete",id="P1",confirmed="yes")).status_code,302)
        self.assertEqual(self.submit("/settings",dict(action="archive",confirmed="yes")).status_code,302)
        self.assertEqual(self.current()[0]["status"],"Archived")

    def test_all_demos_reproducible_and_valid(self):
        for scenario in SCENARIOS:
            with self.subTest(scenario=scenario):
                state = demo_state(scenario)
                validate_state(state)
                self.assertEqual(state,demo_state(scenario))
        self.assertNotEqual(demo_state(seed=10),demo_state(seed=11))
        validate_state(demo_state(size=80))

    def test_form_pages(self):
        for path in ("/settings","/volunteers?new=1","/positions?new=1","/import"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(self.base+path).status_code,200)
