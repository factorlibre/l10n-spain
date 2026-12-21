# Copyright 2026 FactorLibre
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    if not version:
        return
    env = api.Environment(cr, SUPERUSER_ID, {})
    config_2025 = env.ref(
        "l10n_es_aeat_mod390.aeat_mod390_2025_main_export_config")
    config_2026 = env.ref(
        "l10n_es_aeat_mod390.aeat_mod390_2026_main_export_config")
    reports = env["l10n.es.aeat.mod390.report"].with_context(
        active_test=False).search([
            ("date_start", ">=", "2026-01-01"),
            ("export_config_id", "=", config_2025.id),
        ])
    reports.write({"export_config_id": config_2026.id})
