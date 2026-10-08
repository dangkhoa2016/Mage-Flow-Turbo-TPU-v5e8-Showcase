import hashlib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = Path(os.environ.get("SHOWCASE_PUBLIC_ROOT", ROOT / "showcase-public")).resolve()
LANGS = ("en", "vi", "zh", "ja", "ko", "de", "th")


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path: Path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


class PublicationContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load(PUBLIC / "data/showcase.json")
        cls.sets = cls.catalog["sets"]
        cls.index = load(PUBLIC / "evidence/index.json")
        cls.descriptors = [
            load(PUBLIC / f"evidence/normalized/sets/{i:02d}.json")
            for i in range(1, 52)
        ]

    def test_catalog_counts_and_identity(self):
        self.assertEqual(len(self.sets), 51)
        images = [image for item in self.sets for image in item["images"]]
        self.assertEqual(len(images), 204)
        self.assertEqual(len({image["sha256"] for image in images}), 204)

    def test_all_catalog_thumbnails_exist(self):
        images = [image for item in self.sets for image in item["images"]]
        for image in images:
            path = PUBLIC / image["thumbnail_src"]
            self.assertTrue(path.is_file(), image["thumbnail_src"])
        self.assertEqual(len(list((PUBLIC / "thumbnails").glob("*.webp"))), 204)

    def test_locales_share_one_top_level_keyset(self):
        payloads = [load(PUBLIC / f"i18n/{lang}.json") for lang in LANGS]
        self.assertEqual(len(payloads), 7)
        expected = set(payloads[0])
        self.assertTrue(expected)
        for payload in payloads[1:]:
            self.assertEqual(set(payload), expected)

    def test_public_metadata_omits_internal_machine_and_run_paths(self):
        import re
        catalog = load(PUBLIC / "data/showcase.json")
        for set_record in catalog["sets"]:
            self.assertEqual(set_record["batch"],
                             f"set-{set_record['selection_index']:02d}")
            for ref in set_record["generation"].get("timing_sources", []):
                self.assertNotIn("device", ref)
                self.assertNotIn("source", ref)
        for descriptor in self.descriptors:
            for ref in descriptor.get("timing_evidence", {}).get("sources", []):
                self.assertNotIn("device", ref)
                self.assertNotIn("source", ref)
        prompt_record = load(PUBLIC / "evidence/timing/record-055.json")
        self.assertNotIn("runs", prompt_record)
        selected_record = load(PUBLIC / "evidence/timing/record-057.json")
        self.assertEqual(selected_record["run"], "selected-output-batch")
        leak_pattern = re.compile(
            r"(?i)(?:/kaggle/working/|/workspaces/|/home/ubuntu/|"
            r"human-showcase/jobs/|visual-remediation/jobs/|"
            r"showcase-[a-z0-9-]+/(?:jobs|qa-regens|generation_summary)|"
            r"\brun_0[123]\b)"
        )
        for file in [PUBLIC / "data/showcase.json",
                     *(PUBLIC / "evidence").rglob("*.json")]:
            self.assertIsNone(leak_pattern.search(file.read_text()),
                              str(file.relative_to(PUBLIC)))

    def test_editorial_language_matches_verified_image_mappings(self):
        root = Path(__file__).resolve().parents[1]
        for name in ("README.md", "README.vi.md"):
            content = (root / name).read_text(encoding="utf-8")
            self.assertNotIn("RUN_03", content)
            self.assertNotIn("|| true", content)
        for lang in LANGS:
            phrases = load(PUBLIC / f"i18n/{lang}.json")
            mapping = phrases["evidence.mapping"]
            self.assertTrue(mapping.strip())
            self.assertNotIn("run_03", mapping.lower())
        self.assertNotIn("not established",
                         load(PUBLIC / "i18n/en.json")["evidence.mapping"].lower())

    def test_evidence_dialog_uses_single_computed_coverage_metric(self):
        app = (PUBLIC / "app.js").read_text(encoding="utf-8")
        html = (PUBLIC / "index.html").read_text(encoding="utf-8")
        self.assertIn("function evidenceCoverage(index)", app)
        self.assertIn("image.sha256===output.sha256", app)
        self.assertIn("image.seeds?.[0]===output.seed", app)
        self.assertIn("linked.size===total?100:Math.floor", app)
        self.assertIn('id="evidence-coverage"', html)
        self.assertNotIn("evidence-stats", html)
        for lang in LANGS:
            strings = load(PUBLIC / f"i18n/{lang}.json")
            for old_key in ("evidence.stats_verified", "evidence.stats_exact_runs",
                            "evidence.stats_outputs", "evidence.stats_unmapped"):
                self.assertNotIn(old_key, strings)
            for key in ("evidence.coverage_title", "evidence.coverage_subtitle",
                        "evidence.coverage_complete", "evidence.coverage_partial",
                        "evidence.coverage_unavailable", "evidence.coverage_loading"):
                self.assertTrue(strings[key].strip())

    def test_prompt_provenance_has_explicit_publication_scope(self):
        statuses = {"published-execution-record": 0,
                    "redacted-source-summary-published": 0,
                    "catalog-prompt-only": 0}
        for descriptor in self.descriptors:
            evidence = descriptor["raw_evidence"]
            self.assertFalse(any(v.get("preservation_status") == "not-preserved"
                                 for v in evidence))
            for record in evidence:
                self.assertTrue(record["public_path"])
                self.assertTrue(record.get("public_sha256"))
                self.assertEqual(sha256(PUBLIC / record["public_path"]),
                                 record["public_sha256"])
            source = descriptor["prompt_provenance"]["public_source"]
            statuses[source["status"]] += 1
            self.assertTrue((PUBLIC / source["public_path"]).is_file())
            if source["status"] != "catalog-prompt-only":
                self.assertEqual(sha256(PUBLIC / source["public_path"]),
                                 source["public_sha256"])
            else:
                self.assertIn("not included", source["scope"])
                self.assertEqual(descriptor["prompt_provenance"]["status"], "catalog-recorded")
                self.assertEqual(descriptor["prompt_provenance"]["confidence"],
                                 "original-source-not-publicly-verifiable")
                catalog_prompt = self.sets[descriptor["selection_index"] - 1]["prompt"]
                self.assertEqual(catalog_prompt["status"], "catalog-recorded")
                self.assertNotIn("source", catalog_prompt)
        self.assertEqual(statuses, {
            "published-execution-record": 31,
            "redacted-source-summary-published": 1,
            "catalog-prompt-only": 19,
        })

    def test_normalized_descriptors_are_complete_and_uniform(self):
        self.assertEqual(len(self.descriptors), 51)
        expected = set(self.descriptors[0])
        self.assertEqual(
            [d["selection_index"] for d in self.descriptors],
            list(range(1, 52)),
        )
        for descriptor in self.descriptors:
            self.assertEqual(set(descriptor), expected)
            self.assertEqual(descriptor["evidence_interface"], "mage-flow-showcase-set-evidence")

    def test_preserved_raw_evidence_exists_and_matches_sha256(self):
        checked = 0
        for descriptor in self.descriptors:
            for raw in descriptor["raw_evidence"]:
                public_path = raw.get("public_path")
                expected_sha = raw.get("public_sha256")
                if raw.get("preservation_status") != "published-redacted":
                    continue
                self.assertTrue(public_path)
                self.assertTrue(expected_sha)
                path = PUBLIC / public_path
                self.assertTrue(path.is_file(), public_path)
                self.assertEqual(sha256(path), expected_sha, public_path)
                checked += 1
        self.assertGreater(checked, 0)

    def test_execution_index_contract(self):
        self.assertEqual(self.index["verified_tpu_runs"], 51)
        self.assertEqual(len(self.index["runs"]), 51)
        exact_runs = 0
        exact_outputs = 0
        for run in self.index["runs"]:
            self.assertEqual(run["backend"], "tpu")
            self.assertEqual(run["device_count"], 8)
            self.assertEqual(run["topology"], "4x2")
            self.assertEqual(run["mesh_shape"], [4, 2])
            path = PUBLIC / run["evidence_path"]
            self.assertTrue(path.is_file(), run["evidence_path"])
            self.assertEqual(sha256(path), run["public_sha256"])
            mapping = run["selected_output_mapping"]
            if mapping["status"] == "exact-sha256-match":
                exact_runs += 1
                exact_outputs += len(mapping["outputs"])
        self.assertEqual(exact_runs, 51)
        self.assertEqual(exact_outputs, 204)

    def test_execution_records_are_checksum_bound(self):
        self.assertEqual(self.index["verified_tpu_runs"], 51)
        for record in self.index["runs"]:
            file = PUBLIC / record["evidence_path"]
            self.assertTrue(file.is_file())
            self.assertEqual(sha256(file), record["public_sha256"])
            selected = self.sets[record["selection_index"] - 1]
            self.assertEqual(
                [(x["seed"], x["sha256"]) for x in record["selected_output_mapping"]["outputs"]],
                [(x["seeds"][0], x["sha256"]) for x in selected["images"]],
            )

    def test_shiba_sets_have_anime_2d_tags_without_category_migration(self):
        expected = {16, 17, 44, 45}
        matches = {item["selection_index"] for item in self.sets
                   if "shiba" in item["prompt"]["original"].lower()}
        self.assertEqual(matches, expected)
        for item in self.sets:
            if item["selection_index"] not in expected:
                continue
            self.assertEqual(item["category"], "environments")
            self.assertIn("anime", item["tags"])
            self.assertIn("stylized-2d-anime", item["tags"])
        from_all_sets = {item["selection_index"] for item in self.sets
                         if "anime" in item["tags"]
                         and "shiba" in item["prompt"]["original"].lower()}
        self.assertEqual(from_all_sets, expected)
        in_alternate = {item["selection_index"] for item in self.sets
                        if "shiba" in item["prompt"]["original"].lower()
                        and ("alternate-selection" in item["tags"])
                        and "stylized-2d-anime" in item["tags"]}
        self.assertEqual(in_alternate, {44, 45})

    def test_card_spec_rows_only_show_seeds_not_repeated_tpu_or_resolution(self):
        app = (PUBLIC / "app.js").read_text(encoding="utf-8")
        import re
        specs = re.findall(r'<div class="spec-row">.*?</div>', app)
        self.assertEqual(len(specs), 1)
        self.assertEqual(specs[0].count("<span>"), 1)
        self.assertIn("Seeds ", specs[0])
        self.assertNotIn("s.generation.accelerator", specs[0])
        self.assertNotIn("formatResolution(s.generation.resolution)", specs[0])
        self.assertNotIn("s.generation.accelerator", app)
        self.assertNotIn("formatResolution(s.generation.resolution)", app)

    def test_technical_details_modal_omits_redundant_environment_fields(self):
        import re

        app = (PUBLIC / "app.js").read_text(encoding="utf-8")
        match = re.search(
            r"function openDetails\(s\)\{(.*?)\nfunction openLightboxSet",
            app, re.S
        )
        self.assertIsNotNone(match)
        modal = match.group(1)
        retained = (
            "prompt", "seeds", "generation_time", "normalized_evidence",
            "evidence_policy", "hashes", "public_hashes", "visual_review"
        )
        removed = (
            "model", "runtime", "accelerator", "topology",
            "resolution", "wave", "batch", "recovery_basis"
        )
        for key in retained:
            self.assertIn(f"field.{key}", modal)
        for key in removed:
            self.assertNotIn(f"field.{key}", modal)
        self.assertNotIn("recoveryLabel(", app)
        self.assertNotIn("formatResolution(", app)
        # Simplified UI must not delete execution or provenance data.
        for item in self.sets:
            self.assertIn("model", item["generation"])
            self.assertIn("runtime", item["generation"])
            self.assertIn("accelerator", item["generation"])
            self.assertIn("resolution", item["generation"])
            self.assertNotIn("recovery_basis", item)

    def test_details_image_filenames_map_to_the_correct_sha256(self):
        import subprocess

        app = (PUBLIC / "app.js").read_text(encoding="utf-8")
        self.assertIn("renderImageHashEntries(s,'sha256')", app)
        self.assertIn("renderImageHashEntries(s,'public_sha256')", app)
        self.assertIn("im.image_src.split('/').pop()", app)
        self.assertIn("escapeHtml(im[hashField])", app)
        script = r"""
const fs = require('fs');
const vm = require('vm');
const assert = require('assert');
const src = fs.readFileSync(process.argv[1], 'utf8');
const catalog = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const line = src.match(/^function renderImageHashEntries\(s,hashField\).*$/m);
assert(line, 'Missing hash-entry render helper');
const html = s => String(s).replace(/[&<>"']/g, c => ({
  '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'
})[c]);
const render = vm.runInNewContext(line[0] + ';renderImageHashEntries', {escapeHtml:html});
let checked = 0;
for (const set of catalog.sets) {
  assert.equal(set.images.length, 4);
  for (const field of ['sha256', 'public_sha256']) {
    const actual = render(set, field);
    assert.equal((actual.match(/class="hash-entry"/g) || []).length, 4);
    for (let i = 0; i < set.images.length; i++) {
      const im = set.images[i];
      const filename = im.image_src.split('/').pop();
      assert(filename.endsWith('.png'));
      assert(actual.includes('<code class="hash-filename">' + filename + '</code>'));
      assert(actual.includes('<code class="hash-digest">' + im[field] + '</code>'));
      const block = actual.split('<div class="hash-entry">')[i+1];
      assert(block.includes(filename));
      assert(block.includes(im[field]));
      checked++;
    }
  }
}
assert.equal(checked, 408);
"""
        result = subprocess.run(
            ["node", "-e", script, str(PUBLIC / "app.js"),
             str(PUBLIC / "data/showcase.json")],
            capture_output=True, text=True, check=False
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_verified_tpu_mesh_stat_is_precise_and_localized(self):
        html = (PUBLIC / "index.html").read_text(encoding="utf-8")
        app = (PUBLIC / "app.js").read_text(encoding="utf-8")
        css = (PUBLIC / "style.css").read_text(encoding="utf-8")
        self.assertIn('class="stat-mesh"', html)
        self.assertIn('<strong>4 × 2</strong>', html)
        self.assertIn('id="stat-mesh-label"', html)
        self.assertIn("t('stats.verified_mesh')", app)
        self.assertIn(".hero .stats{grid-template-columns:repeat(4,minmax(0,1fr)) minmax(260px,1.5fr)}", css)
        self.assertIn(".hero .stats .stat-mesh span{white-space:nowrap}", css)
        self.assertIn(".hero .stats .stat-mesh{grid-column:span 2}", css)
        self.assertIn(".hero .stats .stat-mesh{grid-column:1/-1}", css)
        self.assertEqual(len(self.index["runs"]), 51)
        self.assertTrue(all(run["device_count"] == 8 and run["topology"] == "4x2"
                            for run in self.index["runs"]))
        for lang in LANGS:
            label = load(PUBLIC / f"i18n/{lang}.json")["stats.verified_mesh"]
            self.assertIn("8", label)
            self.assertTrue(label.strip())

    def test_footer_evidence_note_is_localized(self):
        markup = (PUBLIC / "index.html").read_text(encoding="utf-8")
        app = (PUBLIC / "app.js").read_text(encoding="utf-8")
        self.assertIn('id="footer-evidence-note"', markup)
        self.assertIn("$('footer-evidence-note').textContent=t('footer.evidence_note')", app)
        localized = {
            lang: load(PUBLIC / f"i18n/{lang}.json")["footer.evidence_note"]
            for lang in LANGS
        }
        self.assertEqual(len(localized), 7)
        self.assertEqual(len(set(localized.values())), 7)
        self.assertTrue(all(value.strip() for value in localized.values()))
        self.assertTrue(localized["en"].startswith("Images are linked"))

    def test_footer_credits_mit_license_owner_and_email(self):
        markup = (PUBLIC / "index.html").read_text(encoding="utf-8")
        css = (PUBLIC / "style.css").read_text(encoding="utf-8")
        app = (PUBLIC / "app.js").read_text(encoding="utf-8")
        self.assertIn('id="footer-license"', markup)
        self.assertIn('© 2026 Đăng Khoa &lt;', markup)
        self.assertIn('href="mailto:i.am@dangkhoa.dev"', markup)
        self.assertIn('href="LICENSE.txt" target="_blank" rel="noopener noreferrer"', markup)
        self.assertIn('id="footer-license-label"', markup)
        self.assertIn(".site-license a:focus-visible", css)
        self.assertIn("t('footer.source_license')", app)
        self.assertEqual((PUBLIC / "LICENSE.txt").read_bytes(),
                         (ROOT / "LICENSE").read_bytes())
        for lang in LANGS:
            locale = load(PUBLIC / f"i18n/{lang}.json")
            self.assertTrue(locale["footer.source_license"].strip())

    def test_full_image_opens_correct_png_in_new_tab(self):
        markup = (PUBLIC / "index.html").read_text(encoding="utf-8")
        app = (PUBLIC / "app.js").read_text(encoding="utf-8")
        css = (PUBLIC / "style.css").read_text(encoding="utf-8")
        self.assertIn('id="lightbox-open-full"', markup)
        self.assertIn('target="_blank"', markup)
        self.assertIn('rel="noopener noreferrer"', markup)
        self.assertIn("full.href=im.image_src", app)
        self.assertIn("full.removeAttribute('href')", app)
        self.assertIn("'lightbox.open_full'", app)
        self.assertIn(".lightbox-open-full:focus-visible", css)
        self.assertIn(".lightbox-open-full[hidden]", css)
        for lang in LANGS:
            locale = load(PUBLIC / f"i18n/{lang}.json")
            self.assertTrue(locale["lightbox.open_full"].strip())
        for item in self.sets:
            for image in item["images"]:
                self.assertTrue(image["image_src"].startswith("assets/images/sets/"))
                self.assertTrue(image["image_src"].endswith(".png"))

    def test_category_self_tags_are_not_redundant_chips(self):
        app = (PUBLIC / "app.js").read_text(encoding="utf-8")
        self.assertIn(
            "if(rows.length>0&&counts.get(state.category)===rows.length)"
            "counts.delete(state.category)",
            app,
        )
        expected = {
            "environments": 11,
            "human-animal": 6,
            "stylized-2d-anime": 19,
            "portraits-human-stories": 7,
            "stylized-3d": 5,
            "wildlife": 7,
        }
        for category, expected_count in expected.items():
            rows = [item for item in self.sets
                    if item["category"] == category
                    or (category == "stylized-2d-anime"
                        and "stylized-2d-anime" in item["tags"])]
            self.assertEqual(len(rows), expected_count)
            self.assertTrue(all(category in item["tags"] for item in rows))
        # Preserve original taxonomy for cross-category filtering (All Sets).
        self.assertTrue(any("environments" in x["tags"] for x in self.sets))
        self.assertEqual(len(self.sets), 51)

    def test_stylized_anime_group_cross_lists_four_shiba_sets(self):
        app = (PUBLIC / "app.js").read_text(encoding="utf-8")
        self.assertIn(
            "if(c==='stylized-2d-anime')return "
            "s.category===c||s.tags.includes('stylized-2d-anime')",
            app,
        )
        anime = [item for item in self.sets
                 if item["category"] == "stylized-2d-anime"
                 or "stylized-2d-anime" in item["tags"]]
        self.assertEqual(len(anime), 19)
        self.assertEqual(len({item["selection_index"] for item in anime}), 19)
        self.assertEqual(
            {item["selection_index"] for item in anime
             if "shiba" in item["prompt"]["original"].lower()},
            {16, 17, 44, 45}
        )
        self.assertEqual(
            len([item for item in self.sets if item["category"] == "environments"]),
            11
        )
        self.assertEqual(len(self.sets), 51)

    def test_mobile_lightbox_captions_wrap_without_truncation(self):
        css = (PUBLIC / "style.css").read_text(encoding="utf-8")
        app = (PUBLIC / "app.js").read_text(encoding="utf-8")
        markup = (PUBLIC / "index.html").read_text(encoding="utf-8")
        self.assertIn("#lightbox-caption{", css)
        self.assertIn("white-space:normal", css)
        self.assertIn("text-overflow:clip", css)
        self.assertIn("overflow-wrap:anywhere", css)
        self.assertIn("@media(max-width:640px){\n  .lightbox-stage{", css)
        self.assertIn("flex-direction:column", css)
        self.assertIn("max-height:calc(100dvh - 90px)", css)
        self.assertIn("overflow-y:auto", css)
        self.assertIn("position:static", css)
        self.assertIn("grid-template-columns:minmax(0,1fr) auto", css)
        self.assertIn('id="lightbox-caption"', markup)
        self.assertIn('id="lightbox-position"', markup)
        self.assertIn("$('lightbox-caption').textContent=", app)
        self.assertIn("$('lightbox-position').textContent=", app)
        self.assertIn('id="lightbox-prev"', markup)
        self.assertIn('id="lightbox-next"', markup)
        self.assertIn('id="lightbox-open-full"', markup)

    def test_lightbox_close_button_is_visible_over_any_image(self):
        markup = (PUBLIC / "index.html").read_text(encoding="utf-8")
        css = (PUBLIC / "style.css").read_text(encoding="utf-8")
        self.assertIn('id="lightbox-close" class="lightbox-close" aria-label="Close"', markup)
        self.assertIn('id="lightbox-open-full"', markup)
        self.assertIn("#lightbox-close{", css)
        self.assertIn("width:48px", css)
        self.assertIn("height:48px", css)
        self.assertIn("background:#1b2a3a", css)
        self.assertIn("color:#ffffff", css)
        self.assertIn("border:2px solid #d4eaff", css)
        self.assertIn("#lightbox-close:hover{", css)
        self.assertIn("#lightbox-close:focus-visible{", css)
        self.assertIn("#lightbox-close:active{", css)
        self.assertIn("#lightbox-close{top:12px;right:12px}", css)

    def test_details_close_button_has_high_visibility_focus_and_hover(self):
        markup = (PUBLIC / "index.html").read_text(encoding="utf-8")
        css = (PUBLIC / "style.css").read_text(encoding="utf-8")
        self.assertIn('id="details-close" aria-label="Close"', markup)
        for expected in ("#details-close{", "min-width:44px",
                         "min-height:44px", "border:2px solid var(--category-accent)",
                         "#details-close:hover{", "#details-close:focus-visible{"):
            self.assertIn(expected, css)

    def test_multiple_tag_selection_uses_or_semantics(self):
        app = (PUBLIC / "app.js").read_text(encoding="utf-8")
        self.assertIn(
            "state.tags.size===0||[...state.tags].some(tag=>s.tags.includes(tag))",
            app,
        )
        self.assertNotIn("[...state.tags].every(tag=>s.tags.includes(tag))", app)
        matching = [
            item for item in self.sets
            if ("alternate-selection" in item["tags"])
            and ("environments" in item["tags"] or "village" in item["tags"])
        ]
        self.assertEqual(
            {item["selection_index"] for item in matching},
            {32, 41, 44, 45},
        )
        for lang in LANGS:
            locale = load(PUBLIC / f"i18n/{lang}.json")
            self.assertTrue(locale["filter.match_any"].strip())

    def test_set45_run03_exact_identity_and_review_limit(self):
        target = self.sets[44]
        descriptor = self.descriptors[44]
        self.assertEqual(target["seeds"], [80521, 80522, 80523, 80524])
        self.assertEqual(len(target["images"]), 4)
        self.assertEqual(set(target["quality_notes"]), set(LANGS))
        self.assertIn("two dogs", target["quality_notes"]["en"])
        prompt_sha = hashlib.sha256(target["prompt"]["original"].encode()).hexdigest()
        self.assertEqual(prompt_sha, "2595456d8f11a7945a0740e50a0063b0a171165886745cbe015f8cdefdcd5dda")
        mapping = descriptor["selected_output_mapping"]
        self.assertEqual(mapping["status"], "exact-sha256-match")
        self.assertEqual(descriptor["set_id"], target["set_id"])
        self.assertEqual([x["seed"] for x in mapping["outputs"]], target["seeds"])
        self.assertEqual([x["sha256"] for x in mapping["outputs"]],
                         [x["sha256"] for x in target["images"]])
        run = next(x for x in self.index["runs"] if x["selection_index"] == 45)
        self.assertEqual(run["selected_output_mapping"], mapping)
        self.assertEqual(run["public_sha256"], sha256(PUBLIC / run["evidence_path"]))
        self.assertEqual(run["device_count"], 8)
        self.assertEqual(run["topology"], "4x2")
        if "source" in target["prompt"]:
            self.assertFalse(target["prompt"]["source"].startswith("/"))
            self.assertTrue((PUBLIC / target["prompt"]["source"]).is_file())
        else:
            self.assertEqual(target["prompt"]["public_source_status"], "catalog-prompt-only")
            self.assertEqual(descriptor["prompt_provenance"]["public_source"]["status"],
                             "catalog-prompt-only")
        for item in target["provenance"]:
            self.assertEqual(set(item), {"seed"})
        for raw in descriptor["raw_evidence"]:
            if raw.get("preservation_status") == "published-redacted":
                self.assertEqual(sha256(PUBLIC / raw["public_path"]), raw["public_sha256"])

    def test_full_resolution_deployment_copies_are_not_tracked_here(self):
        self.assertFalse((ROOT / "showcase-public/assets/images").exists())

    def test_public_kaggle_link_points_to_acceptance_notebook(self):
        html = (PUBLIC / "index.html").read_text(encoding="utf-8")
        old = "https://www.kaggle.com/code/dangkhoa2016/mage-flow-turbo-jax-tpu-v5e8-demo"
        expected = "https://www.kaggle.com/code/dangkhoa2016/mage-flow-turbo-tpu-v5e8-public-acceptance"
        self.assertNotIn(old, html)
        self.assertIn(expected, html)

    def test_release_archive_tooling_uses_named_root(self):
        import subprocess
        import tarfile
        import tempfile

        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            package = td / "package"
            image = package / "assets/images/sets/01/sample.png"
            image.parent.mkdir(parents=True)
            image.write_bytes(b"\x89PNG\r\n\x1a\nfixture")
            digest = sha256(image)
            manifest = {
                "schema_version": 2,
                "release": "test",
                "artifact_role": "public-watermarked-derivatives",
                "layout_root": "assets/images/sets",
                "image_positions": 1,
                "unique_original_sha256": 1,
                "unique_public_sha256": 1,
                "entries": [{
                    "selection_index": 1,
                    "path": "assets/images/sets/01/sample.png",
                    "original_bytes": 123,
                    "original_sha256": "0" * 64,
                    "public_bytes": image.stat().st_size,
                    "public_sha256": digest,
                }],
            }
            (package / "MANIFEST.json").write_text(json.dumps(manifest), encoding="utf-8")
            archive = td / "fixture.tar.gz"
            subprocess.run([
                "python3", str(ROOT / "tools/build_release_archive.py"),
                "--source", str(package), "--output", str(archive),
                "--root", "fixture-root", "--epoch", "0",
            ], check=True)
            with tarfile.open(archive, "r:gz") as tf:
                names = tf.getnames()
            self.assertTrue(names)
            self.assertTrue(all(not n.startswith("./") for n in names))
            self.assertTrue(all(n == "fixture-root" or n.startswith("fixture-root/") for n in names))
            subprocess.run([
                "python3", str(ROOT / "tools/validate_release_archive.py"),
                "--archive", str(archive), "--manifest", str(package / "MANIFEST.json"),
                "--root", "fixture-root",
            ], check=True)

    def test_watermark_tooling_contract(self):
        import importlib.util

        tool = ROOT / "tools/build_watermarked_assets.py"
        self.assertTrue(tool.is_file(), "missing production watermark builder")
        spec = importlib.util.spec_from_file_location("build_watermarked_assets", tool)
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
        self.assertEqual(module.CORNER_TEXT, "© Đăng Khoa · dangkhoa.dev")
        self.assertEqual(module.CORNER_FONT_SIZE, 13)
        self.assertEqual(module.CORNER_FONT_WEIGHT, "regular")
        self.assertFalse(module.CORNER_ICON)
        self.assertEqual(module.DIAGONAL_TEXT, "MAGE-FLOW TURBO · TPU v5e-8 SHOWCASE")

    def test_catalog_separates_original_and_public_sha256(self):
        images = [image for item in self.catalog["sets"] for image in item["images"]]
        self.assertEqual(len(images), 204)
        for image in images:
            self.assertRegex(image["sha256"], r"^[0-9a-f]{64}$")
            self.assertRegex(image["public_sha256"], r"^[0-9a-f]{64}$")
            self.assertNotEqual(image["sha256"], image["public_sha256"])

    def test_ui_distinguishes_original_and_public_image_hashes(self):
        app = (PUBLIC / "app.js").read_text(encoding="utf-8")
        self.assertIn("public_sha256", app)
        for lang in LANGS:
            payload = load(PUBLIC / f"i18n/{lang}.json")
            self.assertIn("field.public_hashes", payload)
            self.assertTrue(payload["field.public_hashes"].strip())
            self.assertTrue(payload["field.hashes"].strip())

    def test_release_notes_exist_and_are_language_separated(self):
        en_path = ROOT / "RELEASE-NOTES.md"
        vi_path = ROOT / "RELEASE-NOTES.vi.md"
        self.assertTrue(en_path.is_file())
        self.assertTrue(vi_path.is_file())
        en = en_path.read_text(encoding="utf-8")
        vi = vi_path.read_text(encoding="utf-8")
        self.assertIn("[Tiếng Việt](RELEASE-NOTES.vi.md)", en)
        self.assertIn("[English](RELEASE-NOTES.md)", vi)
        self.assertIn("## Evidence and limitations", en)
        self.assertIn("## Bằng chứng và giới hạn", vi)
        self.assertNotIn("## Bằng chứng và giới hạn", en)
        self.assertNotIn("## Evidence and limitations", vi)
        for text in (en, vi):
            self.assertNotIn("Approved watermark:", text)
            self.assertNotIn("13 px", text)
            self.assertNotIn("regular weight", text)

    def test_showcase_repository_resource_is_distinct_and_localized(self):
        from html.parser import HTMLParser

        class ResourceLinkParser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.links = []

            def handle_starttag(self, tag, attrs):
                if tag == "a":
                    self.links.append(dict(attrs))

        markup = (PUBLIC / "index.html").read_text(encoding="utf-8")
        app = (PUBLIC / "app.js").read_text(encoding="utf-8")
        parser = ResourceLinkParser()
        parser.feed(markup)
        links = {attrs.get("id"): attrs for attrs in parser.links if attrs.get("id")}
        showcase = links["resource-showcase-repo"]
        model_repo = links["resource-github-repo"]
        self.assertEqual(
            showcase["href"],
            "https://github.com/dangkhoa2016/Mage-Flow-Turbo-TPU-v5e8-Showcase"
        )
        self.assertEqual(showcase["target"], "_blank")
        self.assertEqual(showcase["rel"], "noopener noreferrer")
        self.assertEqual(showcase["class"], "resource-link")
        self.assertEqual(
            model_repo["href"],
            "https://github.com/dangkhoa2016/Mage-Flow-Turbo-On-TPU-v5e8"
        )
        self.assertNotEqual(showcase["href"], model_repo["href"])
        self.assertEqual(markup.count('id="resource-showcase-repo"'), 1)
        self.assertIn(
            "$('resource-showcase-repo').textContent=t('resources.showcase_repo')",
            app
        )
        for lang in LANGS:
            translated = load(PUBLIC / f"i18n/{lang}.json")["resources.showcase_repo"]
            self.assertTrue(translated.strip())
            self.assertNotEqual(translated, "resources.showcase_repo")

    def test_ui_entrypoints_exist(self):
        for name in ("index.html", "style.css", "app.js"):
            self.assertTrue((PUBLIC / name).is_file(), name)


if __name__ == "__main__":
    unittest.main()
