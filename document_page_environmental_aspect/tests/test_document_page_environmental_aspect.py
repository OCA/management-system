# Copyright 2026 Red Barn Technology Group, Inc.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import Form, TransactionCase
from odoo.tools.safe_eval import safe_eval


class TestEnvironmentalAspect(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        module = "document_page_environmental_aspect"
        cls.category = cls.env.ref(f"{module}.document_page_group_environmental_aspect")
        cls.action = cls.env.ref(f"{module}.action_environmental_aspects")

    def test_category_is_shared_between_companies(self):
        self.assertEqual(self.category.type, "category")
        self.assertFalse(self.category.company_id)

    def test_new_page_from_action_gets_the_template(self):
        page_model = self.env["document.page"].with_context(
            **safe_eval(self.action.context)
        )
        with Form(page_model, view="document_page.view_wiki_form") as form:
            form.name = "Waste water"
            form.draft_name = "1.0"
            form.draft_summary = "First version"
        page = form.save()
        self.assertEqual(page.parent_id, self.category)
        for title in ("Environmental Impact", "Laws and Regulations", "Programs"):
            self.assertIn(title, page.content)

    def test_action_only_lists_environmental_aspects(self):
        aspect = self.env["document.page"].create(
            {"name": "Noise", "parent_id": self.category.id}
        )
        other = self.env["document.page"].create({"name": "Unrelated page"})
        pages = self.env[self.action.res_model].search(safe_eval(self.action.domain))
        self.assertIn(aspect, pages)
        self.assertNotIn(other, pages)
