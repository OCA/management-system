# Copyright (C) 2010 Savoir-faire Linux (<http://www.savoirfairelinux.com>).
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

{
    "name": "Environment Management System",
    "summary": "Manage your environment management system",
    "version": "20.0.1.0.0",
    "author": "Savoir-faire Linux, Gray Matter Logic, Odoo Community Association (OCA)",
    "website": "https://github.com/OCA/management-system",
    "development_status": "Beta",
    "license": "AGPL-3",
    "category": "Management Systems",
    "depends": [
        "mgmtsystem_manual",
        "mgmtsystem_audit",
        "document_page_environment_manual",
        "document_page_environmental_aspect",
        "mgmtsystem_review",
    ],
    "data": ["data/environment.xml"],
    "installable": True,
    "application": True,
    "maintainers": ["max3903"],
}
