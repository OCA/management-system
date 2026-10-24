from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    if not version:
        return

    env = api.Environment(cr, SUPERUSER_ID, {})
    xml_ids = (
        "mgmtsystem_action.email_template_new_action_reminder",
        "mgmtsystem_action.action_email_template_reminder_action",
    )
    for xml_id in xml_ids:
        template = env.ref(xml_id, raise_if_not_found=False)
        if template:
            template.write({"use_default_to": False})
