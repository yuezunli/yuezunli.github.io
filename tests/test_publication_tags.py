import copy
import unittest
from unittest.mock import patch

import build


class PublicationTagTests(unittest.TestCase):
    def test_numbering_by_base_tag_and_year(self):
        papers = [{"tag": tag} for tag in ("CVPR'25", "TIP'25", "CVPR'26", "CVPR'25")]
        build.assign_display_tags(papers)
        self.assertEqual(
            [p["display_tag"] for p in papers],
            ["CVPR'25A", "TIP'25", "CVPR'26", "CVPR'25B"],
        )
        self.assertEqual(papers[0]["tag"], "CVPR'25")

    def test_suffixes_continue_after_z(self):
        papers = [{"tag": "ArXiv'26"} for _ in range(28)]
        build.assign_display_tags(papers)
        self.assertEqual(
            [p["display_tag"] for p in papers[-3:]],
            ["ArXiv'26Z", "ArXiv'26AA", "ArXiv'26AB"],
        )

    def test_reordering_and_removal_recompute_letters(self):
        papers = [{"title": title, "tag": "CVPR'25"} for title in ("First", "Second")]
        build.assign_display_tags(papers)
        papers.reverse()
        build.assign_display_tags(papers)
        self.assertEqual(papers[0]["title"], "Second")
        self.assertEqual(papers[0]["display_tag"], "CVPR'25A")
        papers.pop()
        build.assign_display_tags(papers)
        self.assertEqual(papers[0]["display_tag"], "CVPR'25")

    def test_selected_and_research_keep_global_numbering(self):
        sections = [{"year": 2025, "papers": [
            {"title": "First", "tag": "CVPR'25", "selected": 0,
             "area": "Visual Analysis", "link": "#"},
            {"title": "Second", "tag": "CVPR'25", "selected": 1,
             "area": "Model Security", "link": "https://example.com/second"},
        ]}]
        with patch.object(build, "load_json", side_effect=lambda _: copy.deepcopy(sections)):
            data = build.load_publication_data("publications.json")
            selected = build.render_publication_sections(data, selected=True)
            all_papers = build.render_publication_sections(data, selected=False)
            template = "\n".join(
                f"<!-- include: research/{area} -->"
                for area in ("Multimedia Forensics", "Model Security", "Visual Analysis")
            )
            research = build.render_research_links(template)
        self.assertNotIn("CVPR&#x27;25A", selected)
        for output in (selected, all_papers, research):
            self.assertIn("CVPR&#x27;25B", output)
            self.assertIn('href="https://example.com/second"', output)
        self.assertIn("CVPR&#x27;25A", research)

    def test_preprints_are_numbered_independently_without_writing_json(self):
        paths = [build.TEMPLATES / "pages" / f for f in ("publications.json", "preprints.json")]
        before = [p.read_bytes() for p in paths]
        first = build.load_publication_data("preprints.json")
        second = build.load_publication_data("preprints.json")
        self.assertEqual(first, second)
        self.assertTrue(any(p["display_tag"] != p["tag"] for p in first))
        self.assertEqual(before, [p.read_bytes() for p in paths])


if __name__ == "__main__":
    unittest.main()
