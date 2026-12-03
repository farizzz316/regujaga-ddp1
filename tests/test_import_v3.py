"""Impor data baru, dukungan v1 lintas unggahan, dan validasi sebelum commit."""
import io
from pathlib import Path
import re
import tempfile
import unittest
from zipfile import ZipFile

from openpyxl import Workbook, load_workbook

import _setup
from regujaga.web import create_app
from regujaga.web.store import create_event, empty_state, get_event, save_event


class ImportV3Test(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.app = create_app(dict(TESTING=True, DATABASE=str(Path(folder.name)/"test.sqlite"),
                                   CSRF_ENABLED=False))
        with self.app.app_context():
            event = empty_state("Seminar")
            event.update(opens=480, closes=1080)
            self.eid = create_event(event)
        self.path = f"/e/{self.eid}/import"
        self.client = self.app.test_client()

    def state(self):
        with self.app.app_context():
            return get_event(self.eid)

    def preview(self, data):
        return self.client.post(self.path, data={"action":"preview", "rev":self.state()[1], **data})

    def apply(self, preview):
        self.assertEqual(preview.status_code,200,preview.get_data(as_text=True))
        token = re.search(r'name="token" value="([^"]+)"', preview.get_data(as_text=True))[1]
        return self.client.post(self.path, data=dict(action="apply", rev=self.state()[1], token=token))

    def legacy(self, label, slots):
        return {"volunteers": (io.BytesIO(f"id,name,roles,available_slots,max_tasks\nV{label},Nara,R,{slots},2\n".encode()), "v.csv"),
                "positions": (io.BytesIO(f"id,slot,role,location\nP{label},{slots.split(';')[-1]},R,Aula\n".encode()), "p.csv")}

    def native(self, vh="id,name,skills,availability,max_tasks", vr="VJ,Jo,R:2,09:00-12:00,2",
               pr="PJ,Aula,R:2,A1,09:00,10:00"):
        return dict(volunteers=(io.BytesIO(f"{vh}\n{vr}\n".encode()),"v.csv"),
                    positions=(io.BytesIO(f"id,name,skills,location,start,end\n{pr}\n".encode()),"p.csv"))

    def test_multiple_legacy_imports_keep_existing_slot_ids(self):
        self.assertEqual(self.apply(self.preview(self.legacy("a", "S1;S2"))).status_code,302)
        self.assertEqual(self.apply(self.preview(self.legacy("b", "S2"))).status_code,302)
        state,_ = self.state()
        self.assertEqual(state["positions"]["Pb"]["start"],540)
        self.assertEqual(state["volunteers"]["Vb"]["availability"], [[540,600]])
        self.assertEqual(self.apply(self.preview(self.legacy("c", "S10"))).status_code,302)
        self.assertEqual(self.state()[0]["legacy_slots"]["S10"],[600,660])
        self.assertEqual(self.preview(dict(self.legacy("d","S2"),slot_times="S2=08:00")).status_code,400)

    def test_explicit_times_on_old_snapshot_and_overlap_detection(self):
        self.apply(self.preview(self.native()))
        before = self.state()
        self.assertEqual(self.preview(self.legacy("a","S2")).status_code,400)
        self.assertEqual(self.state(),before)
        self.assertEqual(self.apply(self.preview(dict(self.legacy("a","S2"),slot_times="S2=09:00"))).status_code,302)
        self.assertEqual(self.preview(self.legacy("b","S3")).status_code,400)
        self.assertEqual(self.preview(dict(self.legacy("b","S3"),slot_times="S3=09:30")).status_code,400)

    def test_native_csv_mapping_preview_and_row_error_are_atomic(self):
        before = self.state()
        invalid = self.preview(self.native(pr="PJ,Aula,R:2,A1,10:30,09:00"))
        self.assertIn("positions baris 2", invalid.get_data(as_text=True))
        self.assertEqual(invalid.status_code,400)
        data=self.native(vh="id,Nama lengkap,skills,availability,max_tasks")
        preview=self.preview(dict(data,volunteers_columns="Nama lengkap=name"))
        self.assertEqual(self.state(),before)
        self.assertEqual(self.apply(preview).status_code,302)
        record=self.state()[0]["volunteers"]["VJ"]
        self.assertEqual((record["name"],record["skills"],record["availability"]),("Jo",{"R":2},[[540,720]]))

    def test_xlsx_template_roundtrip_and_reject_formula(self):
        response = self.client.get(self.path+"/template/xlsx")
        self.assertEqual(response.status_code,200)
        wb = load_workbook(io.BytesIO(response.data))
        wb["volunteers"].append(["VJ", "Jo", "R:1", "09:00-12:00",2])
        wb["positions"].append(["PJ","Jaga","Aula","09:00","10:00","R:1"])
        output=io.BytesIO()
        wb.save(output)
        output.seek(0)
        self.assertEqual(self.apply(self.preview(dict(workbook=(output,"data.xlsx")))).status_code,302)
        before=self.state()
        wb["volunteers"]["C2"]="=SUM(1,2)"
        bad=io.BytesIO()
        wb.save(bad)
        wb.close()
        bad.seek(0)
        res=self.preview(dict(workbook=(bad,"data.xlsx")))
        self.assertEqual(res.status_code,400)
        self.assertIn("rumus",res.get_data(as_text=True))
        self.assertEqual(self.state(),before)

    def test_corrupt_workbook_and_excel_limit(self):
        res=self.preview(dict(workbook=(io.BytesIO(b"bad"),"a.xlsx")))
        self.assertEqual(res.status_code,400)
        output=io.BytesIO()
        with ZipFile(output,mode="w") as archive:
            for i in range(151):
                archive.writestr(str(i),"x")
        output.seek(0)
        self.assertEqual(self.preview(dict(workbook=(output,"b.xlsx"))).status_code,400)

    def test_stale_preview_from_before_event_edit_rejected(self):
        preview=self.preview(self.native())
        state, rev=self.state()
        with self.app.app_context():
            state["description"]="Koreksi"
            save_event(self.eid,state,rev,"Edit")
        self.assertEqual(self.apply(preview).status_code,409)
        self.assertEqual(self.state()[0]["volunteers"],{})
