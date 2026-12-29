# Copyright (C) 2025 Gray Matter Logic (<https://www.graymatterlogic.com>).
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from openupgradelib import openupgrade

_model_renames = [
    ("mgmtsystem.hazard.probability", "mgmtsystem.risk.probability"),
    ("mgmtsystem.hazard.severity", "mgmtsystem.risk.severity"),
]

_table_renames = [
    ("mgmtsystem_hazard_probability", "mgmtsystem_risk_probability"),
    ("mgmtsystem_hazard_severity", "mgmtsystem_risk_severity"),
]


@openupgrade.migrate(no_version=True)
def migrate(env, version):
    for model_rename, table_rename in zip(_model_renames, _table_renames, strict=False):
        if openupgrade.table_exists(env.cr, table_rename[0]):
            openupgrade.rename_models(env.cr, [model_rename])
            openupgrade.rename_tables(env.cr, [table_rename])
