from datetime import timedelta
from unittest import mock

from odoo import exceptions, fields
from odoo.tests import common


class TestModelAction(common.TransactionCase):
    """Test class for mgmtsystem_action."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # disable tracking test suite wise
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        cls.record = cls.env["mgmtsystem.action"].create(
            {"name": "SampleAction", "type_action": "immediate"}
        )

    def _assert_date_equal(self, val, expected=None):
        expected = expected or fields.Datetime.now()
        self.assertEqual(tuple(val.timetuple())[:5], tuple(expected.timetuple())[:5])

    def test_create_action(self):
        """Test object creation."""
        stage = self.env.ref("mgmtsystem_action.stage_open")
        self.assertEqual(self.record.name, "SampleAction")
        self.assertNotEqual(self.record.reference, "NEW")
        self.assertEqual(self.record.type_action, "immediate")
        self.assertEqual(self.record.stage_id.name, "Draft")
        self.assertEqual(self.record.stage_id.is_starting, True)
        self.assertFalse(self.record.date_open)
        self.record.stage_id = stage
        self._assert_date_equal(self.record.date_open)
        new_record = self.env["mgmtsystem.action"].create(
            {
                "reference": "SampleReference",
                "name": "SampleAction",
                "type_action": "immediate",
            }
        )
        self.assertEqual(new_record.reference, self.env._("SampleReference"))
        self.assertEqual(self.record.color, 1)

    def test_case_close(self):
        """Test object close state."""
        stage = self.env.ref("mgmtsystem_action.stage_open")
        stage_new = self.env.ref("mgmtsystem_action.stage_draft")
        self.record.stage_id = stage
        stage = self.env.ref("mgmtsystem_action.stage_close")
        self.record.stage_id = stage
        self._assert_date_equal(self.record.date_closed)
        try:
            self.record.write({"stage_id": stage_new.id})
        except exceptions.ValidationError:
            self.assertTrue(True)
        stage = self.env.ref("mgmtsystem_action.stage_close")
        self.record.write({"stage_id": stage.id})
        self.assertTrue(self.record.number_of_days_to_close <= 0)

    def test_get_action_url(self):
        """Test if action url start with http."""
        url = self.record.get_action_url()
        self.assertEqual(url.startswith("http"), True)
        self.assertIn(f"&id={self.record.id}&model={self.record._name}", url)

    def test_process_reminder_queue(self):
        """Check if process_reminder_queue work when days reminder are 10."""
        ten_days_date = fields.Date.today() + timedelta(days=10)
        self.record.write(
            {
                "date_deadline": ten_days_date,  # 10 days from now
                "stage_id": self.env.ref("mgmtsystem_action.stage_open").id,
            }
        )
        tmpl_model = self.env["mail.template"]
        with mock.patch.object(type(tmpl_model), "send_mail") as mocked:
            self.assertTrue(self.env["mgmtsystem.action"].process_reminder_queue())
            mocked.assert_called_once_with(self.record.id)
            mocked.reset_mock()
            self.assertFalse(self.env["mgmtsystem.action"].process_reminder_queue(-100))
            mocked.assert_not_called()

    def test_stage_groups(self):
        """Check if stage_groups return all stages."""
        stage_ids = self.env["mgmtsystem.action.stage"].search([])
        stages_found = self.record._stage_groups(stage_ids)
        state = len(stage_ids) == len(stages_found[0])
        self.assertFalse(state)

    def test_send_mail(self):
        """Check if mail send action work."""
        tmpl_model = self.env["mail.template"]
        with mock.patch.object(type(tmpl_model), "send_mail") as mocked:
            self.record.send_mail_for_action()
            mocked.assert_called_with(self.record.id, force_send=True)

    def test_action_mail_templates_use_explicit_recipients(self):
        for xml_id in (
            "mgmtsystem_action.email_template_new_action_reminder",
            "mgmtsystem_action.action_email_template_reminder_action",
        ):
            self.assertFalse(self.env.ref(xml_id).use_default_to)

    def test_case_open(self):
        """Check if case_open work."""
        stage_open = self.env.ref("mgmtsystem_action.stage_open")
        self.record.case_open()
        self.assertEqual(self.record.active, True)
        self.assertEqual(self.record.stage_id, stage_open)
