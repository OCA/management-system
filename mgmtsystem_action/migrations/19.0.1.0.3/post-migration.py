# Copyright 2026 NuoBiT Solutions SL - Deniz Gallo <dgallo@nuobit.com>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import SUPERUSER_ID, api

OLD_EMAIL_FROM = "{{object.create_uid.company_id.email or 'noreply@localhost'}}"
NEW_EMAIL_FROM = "{{object.company_id.email or 'noreply@localhost'}}"


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    for xmlid in [
        "mgmtsystem_action.email_template_new_action_reminder",
        "mgmtsystem_action.action_email_template_reminder_action",
    ]:
        template = env.ref(xmlid, raise_if_not_found=False)
        if template and template.email_from == OLD_EMAIL_FROM:
            template.email_from = NEW_EMAIL_FROM
