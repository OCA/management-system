# Copyright 2026 NuoBiT Solutions SL - Eric Antones <eantones@nuobit.com>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from datetime import date

from freezegun import freeze_time
from lxml import etree

from odoo import fields
from odoo.exceptions import UserError
from odoo.tests import common
from odoo.tools.safe_eval import safe_eval


class TestHazardActivity(common.SavepointCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.planner = common.new_test_user(
            cls.env,
            login="planner_test",
            groups="base.group_user,mgmtsystem.group_mgmtsystem_user",
        )
        cls.assignee = common.new_test_user(
            cls.env,
            login="assignee_test",
            groups="base.group_user,mgmtsystem.group_mgmtsystem_user",
        )
        cls.employee = common.new_test_user(
            cls.env, login="employee_test", groups="base.group_user"
        )
        cls.type_rec = cls.env["mgmtsystem.hazard.type"].create({"name": "Type"})
        cls.hazard_rec = cls.env["mgmtsystem.hazard.hazard"].create({"name": "Hazard"})
        cls.origin_rec = cls.env["mgmtsystem.hazard.origin"].create({"name": "Origin"})
        cls.department_rec = cls.env["hr.department"].create({"name": "Department"})
        cls.hazard_model = cls.env["ir.model"]._get("mgmtsystem.hazard")
        cls.activity_type = cls.env.ref("mail.mail_activity_data_todo")

    def test_form_chatter_activities(self):
        """The hazard form shows its activities in the chatter"""
        arch = etree.fromstring(
            self.env["mgmtsystem.hazard"]
            .with_user(self.planner)
            .fields_view_get(view_type="form")["arch"]
        )
        self.assertEqual(
            len(
                arch.xpath(
                    "//div[@class='oe_chatter']"
                    "/field[@name='activity_ids'][@widget='mail_activity']"
                )
            ),
            1,
        )

    def _create_hazard(self, name):
        return self.env["mgmtsystem.hazard"].create(
            {
                "name": name,
                "type_id": self.type_rec.id,
                "hazard_id": self.hazard_rec.id,
                "origin_id": self.origin_rec.id,
                "department_id": self.department_rec.id,
                "responsible_user_id": self.planner.id,
                "analysis_date": date(2026, 12, 1),
            }
        )

    def _schedule_activity(self, hazard, user, date_deadline):
        return (
            self.env["mail.activity"]
            .with_user(self.planner)
            .create(
                {
                    "res_model_id": self.hazard_model.id,
                    "res_id": hazard.id,
                    "activity_type_id": self.activity_type.id,
                    "user_id": user.id,
                    "date_deadline": date_deadline,
                }
            )
        )

    @freeze_time("2026-12-15 12:00:00")
    def test_activity_overdue(self):
        """An activity scheduled on a hazard is overdue after its deadline"""
        hazard = self._create_hazard("Hazard Test")
        activity = self._schedule_activity(hazard, self.assignee, date(2026, 12, 14))
        self.assertEqual(hazard.activity_ids, activity)
        self.assertEqual(activity.state, "overdue")

    @freeze_time("2026-12-15 12:00:00")
    def test_activity_today(self):
        """An activity scheduled on a hazard is due today on its deadline"""
        hazard = self._create_hazard("Hazard Test")
        activity = self._schedule_activity(hazard, self.assignee, date(2026, 12, 15))
        self.assertEqual(hazard.activity_ids, activity)
        self.assertEqual(activity.state, "today")

    @freeze_time("2026-12-15 12:00:00")
    def test_activity_planned(self):
        """An activity scheduled on a hazard is planned before its deadline"""
        hazard = self._create_hazard("Hazard Test")
        activity = self._schedule_activity(hazard, self.assignee, date(2026, 12, 16))
        self.assertEqual(hazard.activity_ids, activity)
        self.assertEqual(activity.state, "planned")

    def test_activity_user_no_access(self):
        """A user who cannot read hazards cannot be assigned an activity"""
        hazard = self._create_hazard("Hazard Test")
        with self.assertRaises(UserError):
            self._schedule_activity(hazard, self.employee, date(2026, 12, 16))

    def _open_activity_link(self, user, filter_name):
        """Search the hazards a link of the user's activity menu opens"""
        hazards = self.env["mgmtsystem.hazard"].with_user(user)
        arch = etree.fromstring(hazards.fields_view_get(view_type="search")["arch"])
        domain = [("activity_ids.user_id", "=", user.id)]
        for search_filter in arch.xpath("//filter[@name='%s']" % filter_name):
            domain += safe_eval(
                search_filter.get("domain"),
                {"context_today": lambda: fields.Date.context_today(hazards)},
            )
        return hazards.search(domain)

    @freeze_time("2026-12-15 12:00:00")
    def test_activity_menu(self):
        """The activity menu counts the hazards and opens them by deadline"""
        overdue_hazard = self._create_hazard("Overdue Hazard")
        self._schedule_activity(overdue_hazard, self.assignee, date(2026, 12, 14))
        today_hazard = self._create_hazard("Today Hazard")
        self._schedule_activity(today_hazard, self.assignee, date(2026, 12, 15))
        planned_hazard = self._create_hazard("Planned Hazard")
        self._schedule_activity(planned_hazard, self.assignee, date(2026, 12, 16))
        other_hazard = self._create_hazard("Hazard Overdue For Another User")
        self._schedule_activity(other_hazard, self.planner, date(2026, 12, 14))
        self._schedule_activity(other_hazard, self.assignee, date(2026, 12, 16))
        menu = self.env["res.users"].with_user(self.assignee).systray_get_activities()
        hazard_group = next(
            group for group in menu if group["model"] == "mgmtsystem.hazard"
        )
        self.assertEqual(hazard_group["overdue_count"], 1)
        self.assertEqual(hazard_group["today_count"], 1)
        self.assertEqual(hazard_group["planned_count"], 2)
        self.assertEqual(
            self._open_activity_link(self.assignee, "activities_overdue"),
            overdue_hazard,
        )
        self.assertEqual(
            self._open_activity_link(self.assignee, "activities_today"), today_hazard
        )
        self.assertEqual(
            self._open_activity_link(self.assignee, "activities_upcoming_all"),
            planned_hazard + other_hazard,
        )

    def test_activity_done(self):
        """Marking an activity done posts the done message on the hazard"""
        hazard = self._create_hazard("Hazard Test")
        activity = self._schedule_activity(hazard, self.assignee, date(2026, 12, 16))
        activity.with_user(self.assignee).action_feedback(feedback="Checked")
        self.assertIn(self.env.ref("mail.mt_activities"), hazard.message_ids.subtype_id)
        self.assertFalse(activity.exists())
