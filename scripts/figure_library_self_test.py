"""Meaningful retrieval/provenance checks; fixture files are retained."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import figure_library as lib

RUN = Path(tempfile.mkdtemp(prefix="figure-library-selftest-"))
def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False) if not isinstance(value,str) else value,encoding="utf-8")
    return path

class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.root=Path(tempfile.mkdtemp(prefix="case-",dir=RUN))
        image=write(self.root/"figures/fixture.txt","Synthetic bytes; not an image and not scientific evidence")
        self.row={"id":"F01","library_path":"figures/fixture.txt","sha256":lib.sha(image),"title":"岩芯深度曲线", "category_code":"06", "tier":"重点参考", "source":"geo", "aliases":[{"id":"old-F1"}],"metadata":{"doi":"unverified fixture"}}
        self.index=self.root/"00_导航与说明/素材索引.json"
        write(self.index,[self.row])

    def test_chinese_filter_excludes_archive(self):
        archive={**self.row,"id":"F02","tier":"备查原图","category_code":"90"}
        selected,total=lib.search([archive,self.row],query="岩芯",category="6")
        self.assertEqual([d["id"] for d in selected],["F01"])
        self.assertEqual(total,1)
        self.assertEqual(len(lib.search([archive,self.row],tier="all")[0]),2)

    def test_archive_category_loads_and_requires_explicit_selection(self):
        archive={**self.row,"id":"F02","tier":"备查原图","category_code":"90"}
        write(self.index,[self.row,archive])
        _,_,data=lib.load(self.root)
        self.assertEqual(len(data),2)
        self.assertEqual(lib.search(data,category="90")[0],[])
        self.assertEqual(lib.search(data,category="90",tier="archive")[0],[archive])
        write(self.index,[{**archive,"tier":"重点参考"}])
        with self.assertRaises(ValueError):lib.load(self.root)
        write(self.index,[{**self.row,"category_code":"11"}])
        with self.assertRaises(ValueError):lib.load(self.root)

    def test_no_match_and_invalid_limit_do_not_invent_result(self):
        self.assertEqual(lib.search([self.row],query="不存在的独有词")[0],[])
        with self.assertRaises(ValueError): lib.search([self.row],limit=0)
        with self.assertRaises(ValueError): lib.search([self.row],category="11")

    def test_hash_and_missing_source_rejected(self):
        checked=lib.inspect_row(self.root,self.row,verify=True)
        self.assertTrue(checked["bytes_verified"])
        self.assertEqual(checked["current_task_visual_inspection"],"not_performed_by_this_script")
        write(self.root/self.row["library_path"],"Changed bytes")
        with self.assertRaises(ValueError): lib.inspect_row(self.root,self.row,verify=True)
        missing={**self.row,"library_path":"figures/missing.png"}
        with self.assertRaises(ValueError): lib.inspect_row(self.root,missing,verify=True)

    def test_root_escape_and_absolute_paths_rejected(self):
        for p in ("../outside.png",str(self.index.resolve())):
            with self.assertRaises(ValueError): lib.inside(self.root,p)

    def test_root_precedence_and_missing_library(self):
        with patch.dict("os.environ",{"MANUSCRIPT_FIGURE_LIBRARY":str(self.root)}):
            self.assertEqual(lib.load()[0],self.root)
            with self.assertRaises(ValueError): lib.load(self.root/"different")

    def test_duplicate_ids_and_bad_index_fail(self):
        write(self.index,[self.row,{**self.row,"id":"f01"}])
        with self.assertRaises(ValueError):lib.load(self.root)
        write(self.index,{"not":"an index list"})
        with self.assertRaises(ValueError):lib.load(self.root)

    def test_stale_observation_is_not_reused(self):
        card={"id":"F01","sha256":"0"*64,"observed":"Unrelated changed figure","tags":["uncertainty"]}
        with patch.object(lib,"cards",return_value={"F01":card}):
            self.assertEqual(lib.search([self.row],query="uncertainty")[0],[])
            output=lib.inspect_row(self.root,self.row)
            self.assertIsNone(output["visual_observation"])
            self.assertTrue(output["observation_stale"])

    def test_reference_metadata_not_upgraded_to_scientific_approval(self):
        output=lib.inspect_row(self.root,self.row)
        self.assertEqual(output["source_status"],"unknown")
        self.assertFalse(output["editable_template"])
        self.assertFalse(output["bytes_verified"])
        self.assertEqual(output["metadata"]["doi"],"unverified fixture")

    def human(self, **changes):
        row={**copy.deepcopy(self.row),"source":"nature","id":"N01", "human_curation":{"authority":"user_manual_review","status":"selected","selected_file_count":1}}
        row.update(changes)
        return row

    def test_manual_selection_precedes_old_machine_focus(self):
        chosen=self.human(tier="拓展参考")
        old=self.human(id="N02",priority="先看40",human_curation={"status":"rejected"})
        selected,total=lib.search([self.row,old,chosen])
        self.assertEqual([r['id'] for r in selected],["N01","F01"])
        self.assertEqual(total,2)
        self.assertEqual(lib.search([chosen,old],tier="history")[0],[old])
        self.assertEqual(len(lib.search([chosen,old],tier="all")[0]),2)

    def test_selected_archive_is_searchable_without_changing_legacy_category(self):
        chosen=self.human(tier="备查原图",category_code="90")
        write(self.index,[chosen])
        _,_,data=lib.load(self.root)
        self.assertEqual(lib.search(data,category="90")[0],[chosen])
        self.assertEqual(lib.search(data,tier="curated")[0],[chosen])

    def test_unreviewed_and_maybe_nature_cannot_bypass_manual_default(self):
        chosen=self.human()
        maybe=self.human(id="N02",human_curation={"status":"maybe"})
        untouched={**self.row,"id":"N03","source":"nature"}
        for tier in ["selected","focus","extension"]:
            rows,_=lib.search([chosen,maybe,untouched],tier=tier)
            self.assertNotIn("N02",[r['id'] for r in rows])
            self.assertNotIn("N03",[r['id'] for r in rows])
        self.assertEqual(lib.search([self.row],tier="curated")[0],[])

    def test_selected_alias_wins_and_keeps_opposing_file_decisions(self):
        chosen=self.human(human_curation={"authority":"user_manual_review","status":"selected","selected_file_count":2,"file_reviews":[{"decision":"rejected","source_path":"a.png"},{"decision":"selected","source_path":"b.png"},{"decision":"selected","source_path":"c.png"}]})
        result,total=lib.search([chosen],tier="curated")
        self.assertEqual(total,1)
        self.assertEqual(len(result),1)
        self.assertEqual(lib.inspect_row(self.root,chosen)['human_curation']['file_reviews'][0]['decision'],'rejected')

    def test_decode_warning_is_preserved_and_never_becomes_scientific_approval(self):
        chosen=self.human(preview_path="previews/recovered.jpg",preview_note="Derived tolerant-decoding preview")
        chosen['human_curation']['decode_warning']=True
        output=lib.inspect_row(self.root,chosen,verify=True)
        self.assertTrue(output['human_curation']['decode_warning'])
        self.assertTrue(output['human_selected'])
        self.assertIsNone(output['visual_observation'])
        self.assertFalse(output['editable_template'])
        self.assertIn('Derived',output['preview_note'])

    def test_invalid_manual_authority_and_preview_escape_fail(self):
        chosen=self.human()
        for mutation in [{"status":"approved"},{"status":"selected","authority":"machine"}]:
            chosen['human_curation']=mutation;write(self.index,[chosen])
            with self.assertRaises(ValueError):lib.load(self.root)
        chosen=self.human(preview_path="../outside.jpg");write(self.index,[chosen])
        with self.assertRaises(ValueError):lib.load(self.root)

    def test_data_intent_finds_other_domain_without_topic_keyword(self):
        bio=self.human(title="Gene expression atlas",category_code="90",tier="备查原图")
        card={"id":bio['id'],"sha256":bio['sha256'],"observed":"A sample by feature matrix with dot area and value colors"}
        with patch.object(lib,'cards',return_value={bio['id']:card}):
            self.assertEqual(lib.search([bio],query="岩芯")[0],[])
            self.assertEqual(lib.search([bio],tier="curated",intent="matrix")[0],[bio])

    def test_intent_fallback_does_not_become_visual_validation(self):
        row=self.human(title="Unclassified source",category_code="08")
        with patch.object(lib,'cards',return_value={}):
            self.assertEqual(lib.search([row],intent="matrix")[0],[row])
            result=lib.inspect_row(self.root,row)
            self.assertIsNone(result['visual_observation'])
            self.assertEqual(result['current_task_visual_inspection'],'not_performed_by_this_script')

    def test_intent_cannot_reintroduce_rejected_or_stale_card(self):
        chosen=self.human(title="Unrelated",category_code="01")
        rejected=self.human(id="N02",category_code="08",human_curation={"status":"rejected"})
        stale={"id":chosen['id'],"sha256":"0"*64,"observed":"matrix heatmap"}
        with patch.object(lib,'cards',return_value={chosen['id']:stale}):
            self.assertEqual(lib.search([chosen,rejected],intent="matrix")[0],[])

    def test_pagination_reaches_all_candidates_without_repeat(self):
        rows=[self.human(id=f'N{i:04d}') for i in range(143)]
        pages=[lib.search(rows,tier='curated',limit=50,offset=n) for n in [0,50,100,150]]
        self.assertTrue(all(total==143 for _,total in pages))
        ids=[r['id'] for page,_ in pages for r in page]
        self.assertEqual(len(ids),143)
        self.assertEqual(len(set(ids)),143)
        with self.assertRaises(ValueError):lib.search(rows,offset=-1)
        with self.assertRaises(ValueError):lib.search(rows,intent='not-an-intent')

    def board_fixture(self):
        from PIL import Image
        path=self.root/'figures/fixture.png'
        Image.new('RGB',(90,70),'#8c1d16').save(path)
        return self.human(library_path='figures/fixture.png',sha256=lib.sha(path))

    def test_browse_spread_binds_images_and_preserves_input(self):
        row=self.board_fixture();rows=[{**row,'id':f'N{i:03d}'} for i in range(61)]
        output=RUN/(self.root.name+'-spread')
        before=lib.sha(self.root/row['library_path'])
        result=lib.browse(self.root,rows,output,limit=4)
        self.assertEqual([x['candidate_position'] for x in result['items']],[0,20,40,60])
        self.assertEqual(result['displayed'],4)
        self.assertFalse(result['visual_inspection_performed'])
        self.assertTrue(all(Path(p).is_file() for p in result['sheets']))
        self.assertEqual(lib.sha(self.root/row['library_path']),before)
        self.assertTrue(all(x['sha256']==before for x in result['items']))
        with self.assertRaises(FileExistsError):lib.browse(self.root,rows,output)

    def test_browse_paging_and_read_only_folders(self):
        row=self.board_fixture();rows=[{**row,'id':f'N{i:03d}'} for i in range(61)]
        result=lib.browse(self.root,rows,RUN/(self.root.name+'-page'),limit=10,offset=55,sampling='page')
        self.assertEqual([x['candidate_position'] for x in result['items']],list(range(55,61)))
        with self.assertRaises(ValueError):lib.browse(self.root,rows,self.root/'forbidden')
        source=RUN/(self.root.name+'-originals')
        r={**row,'path':str(source/'group/raw.png'),'relative':'group/raw.png'}
        with self.assertRaises(ValueError):lib.browse(self.root,[r],source/'another-group/sheets')
        with self.assertRaises(ValueError):lib.browse(self.root,rows,RUN/'unused',offset=1)
        with self.assertRaises(ValueError):lib.browse(self.root,rows,RUN/'unused',offset=70,sampling='page')

    def test_browse_preserves_warning_and_reports_missing_preview(self):
        row=self.board_fixture();row['human_curation']['decode_warning']=True
        row['thumbnail']='missing-preview.jpg'
        result=lib.browse(self.root,[row],RUN/(self.root.name+'-warning'))
        self.assertTrue(result['items'][0]['decode_warning'])
        self.assertIsNotNone(result['items'][0]['preview_error'])
        self.assertFalse(result['visual_inspection_performed'])

    def test_browse_hash_drift_fails_before_writing(self):
        row=self.board_fixture();row['sha256']='0'*64
        output=RUN/(self.root.name+'-bad-digest')
        with self.assertRaises(ValueError):lib.browse(self.root,[row],output)
        self.assertFalse(output.exists())

if __name__=="__main__":
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(LibraryTests))
    print(f"Fixture files intentionally retained: {RUN}")
    raise SystemExit(0 if result.wasSuccessful() else 1)
