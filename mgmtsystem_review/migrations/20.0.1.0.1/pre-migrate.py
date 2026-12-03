from openupgradelib import openupgrade


def migrate(cr, version):
    if not version:
        return

    openupgrade.rename_columns(
        cr,
        {
            "mgmtsystem_review_user_rel": [
                ("user_id", "user_id_tmp"),
                ("mgmtsystem_review_id", "user_id"),
                ("user_id_tmp", "mgmtsystem_review_id"),
            ]
        },
    )
