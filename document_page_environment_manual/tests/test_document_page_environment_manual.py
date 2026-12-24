# Copyright 2026 Red Barn Technology Group, Inc.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import Form, TransactionCase
from odoo.tools.safe_eval import safe_eval


class TestEnvironmentManual(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.category = cls.env.ref(
            "document_page_environment_manual.document_page_environment_manual"
        )

    def test_category_is_shared_between_companies(self):
        self.assertEqual(self.category.type, "category")
        self.assertFalse(self.category.company_id)

    def test_new_manual_gets_the_template_and_is_listed(self):
        with Form(
            self.env["document.page"], view="document_page.view_wiki_form"
        ) as form:
            form.name = "Our environment manual"
            form.draft_name = "1.0"
            form.draft_summary = "First version"
            form.parent_id = self.category
        page = form.save()
        for title in ("Environmental Policy", "Legal and Other Requirements"):
            self.assertIn(title, page.content)
        action = self.env.ref("mgmtsystem_manual.action_manuals")
        pages = self.env[action.res_model].search(safe_eval(action.domain))
        self.assertIn(page, pages)
