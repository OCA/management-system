# Copyright (C) 2010 Savoir-faire Linux (<http://www.savoirfairelinux.com>).
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class CopyVerificationLines(models.TransientModel):
    """Copy Verification Lines."""

    _name = "copy.verification.lines"
    _description = "Copy Verification Lines"

    audit_src = fields.Many2one("mgmtsystem.audit", "Choose audit", required=True)

    def copy_verification_lines(self):
        self.ensure_one()
        # Copy verification lines from the chosen audit to the current one
        audit = self.env[self.env.context["active_model"]].browse(
            self.env.context["active_id"]
        )
        for line in self.audit_src.line_ids:
            self.env["mgmtsystem.verification.line"].create(
                {
                    "seq": line.seq,
                    "name": line.name,
                    "audit_id": audit.id,
                    "procedure_id": line.procedure_id.id,
                    "is_conformed": False,
                }
            )
        return {"type": "ir.actions.act_window_close"}
