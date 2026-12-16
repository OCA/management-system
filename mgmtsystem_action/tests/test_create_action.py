# Copyright 2026 NuoBiT Solutions SL - Deniz Gallo <dgallo@nuobit.com>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import time
from datetime import datetime, timedelta
from unittest import mock

from odoo import Command, exceptions
from odoo.tests import common

from odoo.addons.mail.tests.common import MockEmail


def freeze_time(dt):
    mock_time = mock.Mock()
    mock_time.return_value = time.mktime(dt.timetuple())
    return mock_time


class TestModelAction(common.TransactionCase, MockEmail):
    """Test class for mgmtsystem_action."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # disable tracking test suite wise
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        cls.record = cls.env["mgmtsystem.action"].create(
            {"name": "SampleAction", "type_action": "immediate"}
        )
        cls.company_a = cls.env.ref("base.main_company")
        cls.company_a.email = "company_a@example.com"
        cls.company_b = cls.env["res.company"].create(
            {"name": "Company B", "email": "company_b@example.com"}
        )
        cls.user = common.new_test_user(
            cls.env,
            login="action_user",
            groups="base.group_user,mgmtsystem.group_mgmtsystem_user",
            company_id=cls.company_b.id,
            company_ids=[Command.set([cls.company_a.id, cls.company_b.id])],
        )

    def _assert_date_equal(self, val, expected=None):
        expected = expected or datetime.now()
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
        ten_days_date = datetime.now().date() + timedelta(days=10)
        self.record.write(
            {
                "date_deadline": ten_days_date,  # 10 days from now
                "stage_id": self.env.ref("mgmtsystem_action.stage_open").id,
            }
        )
        with mock.patch("time.time", freeze_time(ten_days_date)):
            tmpl_model = self.env["mail.template"]
            with mock.patch.object(type(tmpl_model), "send_mail") as mocked:
                self.env["mgmtsystem.action"].process_reminder_queue()
                mocked.assert_called_with(self.record.id)
                self.env["mgmtsystem.action"].process_reminder_queue(-100)
                mocked.assert_called_with(self.record.id)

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

    def test_case_open(self):
        """Check if case_open work."""
        stage_open = self.env.ref("mgmtsystem_action.stage_open")
        self.record.case_open()
        self.assertEqual(self.record.active, True)
        self.assertEqual(self.record.stage_id, stage_open)

    def test_create_action_email_from_company(self):
        """Check the mail is sent from the action's company, not the user's."""
        # drop the cache so that the user's record rules apply
        self.env.invalidate_all()
        with self.mock_mail_gateway():
            self.env["mgmtsystem.action"].with_user(self.user).with_context(
                allowed_company_ids=self.company_a.ids
            ).create({"name": "SampleAction", "type_action": "immediate"})
        self.assertEqual(self._new_mails.email_from, "company_a@example.com")

    def test_create_action_email_from_fallback(self):
        """Check the mail of an action without company is sent from noreply."""
        self.env.invalidate_all()
        with self.mock_mail_gateway():
            self.env["mgmtsystem.action"].with_user(self.user).with_context(
                allowed_company_ids=self.company_a.ids
            ).create(
                {
                    "name": "SampleAction",
                    "type_action": "immediate",
                    "company_id": False,
                }
            )
        self.assertEqual(self._new_mails.email_from, "noreply@localhost")
