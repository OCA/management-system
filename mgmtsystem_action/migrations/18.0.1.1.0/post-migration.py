# Copyright 2026 NuoBiT Solutions SL - Deniz Gallo <dgallo@nuobit.com>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import SUPERUSER_ID, api

OLD_COMPANY = "object.create_uid.company_id"
NEW_COMPANY = "object.company_id"


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    for xmlid in [
        "mgmtsystem_action.email_template_new_action_reminder",
        "mgmtsystem_action.action_email_template_reminder_action",
    ]:
        template = env.ref(xmlid, raise_if_not_found=False)
        if template and template.email_from and OLD_COMPANY in template.email_from:
            template.email_from = template.email_from.replace(OLD_COMPANY, NEW_COMPANY)
