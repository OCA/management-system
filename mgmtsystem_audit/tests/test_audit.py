# Copyright (C) 2010 Savoir-faire Linux (<http://www.savoirfairelinux.com>).
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import SUPERUSER_ID, Command

from odoo.addons.base.tests.common import BaseCommon


class TestModelAudit(BaseCommon):
    _test_user_groups = (
        "base.group_user",
        "mgmtsystem.group_mgmtsystem_manager",
        "document_page.group_document_manager",
    )

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.page = cls.env["document.page"].create(
            {
                "name": "Test procedure",
                "draft_name": "1.0",
                "draft_summary": "Init",
                "content": "<p>Test procedure content</p>",
            }
        )
        cls.audit = cls.env["mgmtsystem.audit"].create(
            {
                "name": "Test audit",
                "date": "2025-01-01",
                "line_ids": [
                    Command.create({"name": "test", "procedure_id": cls.page.id}),
                    Command.create({"name": "test2"}),
                ],
            }
        )

    def test_get_action_url(self):
        """Test if action url start with http."""
        ret = self.audit.get_action_url()
        self.assertEqual(isinstance(ret, str), True)
        self.assertEqual(ret.startswith("http"), True)

    def test_button_close(self):
        """Test if button close change audit state to close."""
        self.audit.state = "open"
        self.assertEqual(self.audit.state, "open")
        self.audit.button_close()
        self.assertEqual(self.audit.state, "done")

    def test_get_lines_by_procedure(self):
        self.assertTrue(self.audit.get_lines_by_procedure())

    def test_copy_verification_lines(self):
        dest_record = self.env["mgmtsystem.audit"].create(
            {
                "name": "Test audit2",
                "date": "2025-01-01",
            }
        )
        copy_record = self.env["copy.verification.lines"].create(
            {"audit_src": self.audit.id}
        )
        copy_record = copy_record.with_context(
            active_id=dest_record.id, active_model=self.audit._name
        )
        copy_record.copy_verification_lines()
        self.assertEqual(len(dest_record.line_ids), 2)

    def test_modernized_metadata(self):
        """Test the migrated field metadata and wizard requirements."""
        self.assertEqual(
            self.env["mgmtsystem.audit"]._fields["nonconformity_ids"].string,
            "Nonconformities",
        )
        self.assertTrue(
            self.env["copy.verification.lines"]._fields["audit_src"].required
        )

    def test_copy_verification_lines_view_buttons(self):
        """Test the wizard view uses explicit Odoo 20 button shortcuts."""
        view_arch = (
            self.env.ref("mgmtsystem_audit.copy_verification_lines_form_view")
            .with_user(SUPERUSER_ID)
            .arch
        )
        self.assertIn('string="Cancel"', view_arch)
        self.assertIn('string="Copy"', view_arch)
        self.assertIn('data-hotkey="x"', view_arch)
        self.assertIn('data-hotkey="c"', view_arch)
        self.assertNotIn('string="_Cancel"', view_arch)
        self.assertNotIn('string="_Copy"', view_arch)
        self.assertNotIn('name="audit_src" required=', view_arch)

    def test_audit_reports(self):
        res = self.env["ir.actions.report"]._render(
            "mgmtsystem_audit.audit_report_template", self.audit.ids
        )
        self.assertRegex(str(res[0]), "Test audit")
        res = self.env["ir.actions.report"]._render(
            "mgmtsystem_audit.verification_report_template", self.audit.ids
        )
        self.assertRegex(str(res[0]), "Test audit")
