# Copyright 2026 Red Barn Technology Group, Inc.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import TransactionCase, new_test_user


class TestMgmtsystemEnvironment(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.system = cls.env.ref("mgmtsystem_environment.system_environment")

    def test_system_is_linked_to_the_environment_manual(self):
        module = "document_page_environment_manual"
        self.assertEqual(
            self.system.manual_id,
            self.env.ref(f"{module}.document_page_environment_manual"),
        )

    def test_system_is_shared_between_companies(self):
        company = self.env["res.company"].create({"name": "Other company"})
        user = new_test_user(
            self.env,
            login="environment_viewer",
            groups="document_knowledge.group_document_user,"
            "mgmtsystem.group_mgmtsystem_viewer",
            company_id=company.id,
            company_ids=[(6, 0, company.ids)],
        )
        systems = self.env["mgmtsystem.system"].with_user(user).search([])
        self.assertIn(self.system, systems)
        self.assertEqual(
            self.system.with_user(user).manual_id.name, "Environment Manual"
        )
