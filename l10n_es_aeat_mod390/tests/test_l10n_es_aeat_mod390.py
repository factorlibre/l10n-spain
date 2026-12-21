# Copyright 2018 Tecnativa - Pedro M. Baeza
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl

import importlib.util
import os
from collections import OrderedDict

from odoo.exceptions import ValidationError
from odoo.modules.module import get_module_path, \
    load_information_from_description_file
from odoo.tools.parse_version import parse_version
from odoo.addons.l10n_es_aeat.tests.test_l10n_es_aeat_mod_base import \
    TestL10nEsAeatModBase


class TestL10nEsAeatMod390Base(TestL10nEsAeatModBase):
    taxes_sale = {
        # tax code: (base, tax_amount)
        'S_IVA4B': (1000, 40),
        'S_IVA4B//neg': (-100, -4),
        'S_IVA4S': (1100, 44),
        'S_IVA10B': (1200, 120),
        'S_IVA10B//neg': (-120, -12),
        'S_IVA10S': (1300, 130),
        'S_IVA21B': (1400, 294),
        'S_IVA21B//neg': (-140, -29.4),
        'S_IVA21S': (1500, 315),
        'S_IVA21ISP': (1600, 336),
        'S_REQ05': (1700, 8.5),
        'S_REQ014': (1800, 25.2),
        'S_REQ52': (1900, 98.8),
        'S_IVA0_E': (2000, 0),
        'S_IVA_SP_E': (2100, 0),
        'S_IVA_NS': (2200, 0),
        'S_IVA0_ISP': (2300, 0),
        'S_IVA0_IC': (2400, 0),
        'S_IVA0_SP_I': (2500, 0),
        'S_IVA0': (2600, 0),
    }
    taxes_purchase = {
        # tax code: (base, tax_amount)
        'P_IVA4_IC_BC': (100, 0),
        'P_IVA10_IC_BC': (200, 0),
        'P_IVA21_IC_BC': (300, 0),
        'P_IVA4_SP_IN': (400, 0),
        'P_IVA10_SP_IN': (500, 0),
        'P_IVA21_SP_IN': (600, 0),
        'P_IVA4_IC_BI': (700, 0),
        'P_IVA10_IC_BI': (800, 0),
        'P_IVA21_IC_BI': (900, 0),
        'P_IVA4_SP_EX': (110, 0),
        'P_IVA10_SP_EX': (120, 0),
        'P_IVA21_SP_EX': (130, 0),
        'P_IVA4_ISP': (140, 0),
        'P_IVA10_ISP': (150, 0),
        'P_IVA21_ISP': (160, 0),
        'P_IVA4_SC': (210, 8.4),
        'P_IVA10_SC': (220, 22),
        'P_IVA21_SC': (230, 48.3),
        'P_IVA4_BC': (240, 9.6),
        'P_IVA10_BC': (250, 25),
        'P_IVA21_BC': (260, 54.6),
        'P_REQ05': (270, 1.35),
        'P_REQ014': (280, 3.92),
        'P_REQ5.2': (290, 15.08),
        'P_IVA4_BI': (310, 12.4),
        'P_IVA10_BI': (320, 32),
        'P_IVA21_BI': (330, 69.3),
        'P_IVA4_IBC': (340, 13.6),
        'P_IVA10_IBC': (350, 35),
        'P_IVA21_IBC': (360, 75.6),
        'P_IVA4_IBI': (370, 14.8),
        'P_IVA10_IBI': (380, 38),
        'P_IVA21_IBI': (390, 81.9),
        'P_IVA0_BC': (400, 0),
        # 'P_IVA12_AGR': (410, 49.2),
        'P_IVA0_ND': (420, 0),
    }
    taxes_result = OrderedDict([
        # Régimen ordinario - Base imponible 4%
        ('1', 6000.0),
        # Régimen ordinario - Cuota 4%
        ('2', 240.0),
        # Régimen ordinario - Base imponible 10%
        ('3', 7140.0),
        # Régimen ordinario - Cuota 10%
        ('4', 714.0),
        # Régimen ordinario - Base imponible 21%
        ('5', 8280.0),
        # Régimen ordinario - Cuota 21%
        ('6', 1738.8),
        # Adquisiciones intracomunitarias de bienes - Base 4%
        ('21', 300.0),
        # Adquisiciones intracomunitarias de bienes - Cuota 4%
        ('22', 12.0),
        # Adquisiciones intracomunitarias de bienes - Base 10%
        ('23', 600.0),
        # Adquisiciones intracomunitarias de bienes - Cuota 10%
        ('24', 60.0),
        # Adquisiciones intracomunitarias de bienes - Base 21%
        ('25', 900.0),
        # Adquisiciones intracomunitarias de bienes - Cuota 21%
        ('26', 189.0),
        # IVA devengado otros supuestos de inversión del sujeto pasivo - Base
        ('27', 2430.0),  # (110 + 120 + 130 + 140 + 150 + 160) * 3
        # IVA devengado otros supuestos de inversión del sujeto pasivo - Cuota
        ('28', 293.7),  # (4.4 + 12 + 27,3 + 5.6 + 15 + 33.6) * 3
        # Modificación de bases
        ('29', -12450),  # -7140.0 - 4860.0 - 450.0
        # Modificación de cuotas
        ('30', -897.6 - 673.9),
        # Recargo de equivalencia - Base 0,5%
        ('35', 5100.0),
        # Recargo de equivalencia - Cuota 0,5%
        ('36', 25.5),
        # Modificación recargo equivalencia - Base
        ('43', -5400.0),
        # Modificación recargo equivalencia - Cuota
        ('44', -132.5),
        # Rectificación de deducciones - Cuota
        ('62', -1234.75),
        # Volumen de operaciones
        ('99', 14280.0),
        # Operaciones realizadas por sujetos pasivos acogidos al régimen
        # especial del recargo de equivalencia
        ('102', -10800.0),
        # Entregas intracomunitarias exentas
        ('103', 9800.0),
        # Exportaciones y otras operaciones exentas con derecho a deducción
        ('104', 4000.0),
        # Operaciones exentas sin derecho a deducción
        ('105', 5200),
        # Adquisiciones intracomunitarias exentas
        ('109', 0.0),
        # Exportaciones y otras operaciones exentas con derecho a deducción
        ('110', 4200.0),
        # IVA deducible en oper. corrientes de bienes y servicios - Base 4%
        ('190', 2100.0),
        # IVA deducible en oper. corrientes de bienes y servicios - Cuota 4%
        ('191', 84),
        # IVA deducible en oper. interiores de bienes de inversión - Base 4%
        ('196', 930),
        # IVA deducible en importaciones de bienes corrientes - Base 4%
        ('202', 1020.0),
        # IVA deducible en importaciones de bienes corrientes - Cuota 4%
        ('203', 40.8),
        # IVA deducible en adquisiciones intracom. bienes corrientes - Base 4%
        ('214', 300.0),
        # IVA deducible en adquisiciones intracomu. bienes corrientes -Cuota 4%
        ('215', 12.0),
        # Adquisiciones interiores exentas
        ('230', 800),
        # Importaciones exentas
        ('231', 0.0),
        # Bases imponibles del IVA soportado no deducible
        ('232', 840),
        # Adquisiciones intracomunitarias de servicios - Base 4%
        ('545', 1200.0),
        # Adquisiciones intracomunitarias de servicios - Cuota 4%
        ('546', 48.0),
        # Adquisiciones intracomunitarias de servicios - Base 10%
        ('547', 1500.0),
        # Adquisiciones intracomunitarias de servicios - Cuota 10%
        ('548', 150.0),
        # Adquisiciones intracomunitarias de servicios - Base 21%
        ('551', 1800.0),
        # Adquisiciones intracomunitarias de servicios - Cuota 21%
        ('552', 378.0),
        # IVA deducible en adquisiciones intracom. de servicios - Base 4%
        ('587', 1200.0),
        # IVA deducible en adquisiciones intracomu. de servicios - Cuota 4%
        ('588', 48.0),
        # Recargo de equivalencia - Base 1,4%
        ('599', 5400.0),
        # Recargo de equivalencia - Cuota 1,4%
        ('600', 75.6),
        # Recargo de equivalencia - Base 5,2%
        ('601', 5700.0),
        # Recargo de equivalencia - Cuota 5,2%
        ('602', 296.4),
        # IVA deducible operaciones corrientes bienes y servicios - Base 10%
        ('603', 2220),
        # IVA deducible operaciones corrientes bienes y servicios - Cuota 10%
        ('604', 222.0),
        # IVA deducible operaciones corrientes bienes y servicios - Base 21%
        ('605', 2340.0),  # (230 + 130 + 160 + 260) * 3
        # IVA deducible operaciones corrientes bienes y servicios - Cuota 21%
        ('606', 491.4),  # 2340 * 0.21
        # IVA deducible en importaciones de bienes corrientes - Base 10%
        ('619', 1050.0),
        # IVA deducible en importaciones de bienes corrientes - Cuota 10%
        ('620', 105.0),
        # IVA deducible en importaciones de bienes corrientes - Base 21%
        ('621', 1080.0),
        # IVA deducible en importaciones de bienes corrientes - Cuota 21%
        ('622', 226.8),
        # IVA deducible adquisiciones intracom. bienes corrientes - Base 10%
        ('627', 600.0),
        # IVA deducible adquisiciones intracom. bienes corrientes - Cuota 10%
        ('628', 60.0),
        # IVA deducible adquisiciones intracom. bienes corrientes - Base 21%
        ('629', 900.0),
        # IVA deducible adquisiciones intracom. bienes corrientes - Cuota 21%
        ('630', 189.0),
        # IVA deducible adquisiciones intracomunitarias servicios - Base 10%
        ('635', 1500.0),
        # IVA deducible adquisiciones intracomunitarias servicios - Cuota 10%
        ('636', 150.0),
        # IVA deducible adquisiciones intracomunitarias servicios - Base 21%
        ('637', 1800.0),
        # IVA deducible adquisiciones intracomunitarias servicios - Cuota 21%
        ('638', 378.0),
        # Rectificación de deducciones - Base
        ('639', -10710.0),
    ])

    def setUp(self):
        super(TestL10nEsAeatMod390Base, self).setUp()
        # Create model
        self.model390 = self.env['l10n.es.aeat.mod390.report'].create({
            'name': '9990000000390',
            'company_id': self.company.id,
            'company_vat': '1234567890',
            'contact_name': 'Test owner',
            'type': 'N',
            'support_type': 'T',
            'contact_phone': '911234455',
            'year': 2017,
            'period_type': '0A',
            'date_start': '2017-01-01',
            'date_end': '2017-12-31',
            'journal_id': self.journal_misc.id,
        })


class TestL10nEsAeatMod390(TestL10nEsAeatMod390Base):
    def setUp(self):
        super(TestL10nEsAeatMod390, self).setUp()
        # Purchase invoices
        self._invoice_purchase_create('2017-01-01')
        self._invoice_purchase_create('2017-10-01')
        purchase = self._invoice_purchase_create('2017-03-03')
        self._invoice_refund(purchase, '2017-07-18')
        # Sale invoices
        self._invoice_sale_create('2017-02-11')
        self._invoice_sale_create('2017-06-12')
        sale = self._invoice_sale_create('2017-11-13')
        self._invoice_refund(sale, '2017-12-14')

    def test_model_390(self):
        # Test constraints
        with self.assertRaises(Exception):
            self.model390.type = 'C'
        self.model390.button_calculate()
        # Check tax lines
        for field, result in self.taxes_result.items():
            lines = self.model390.tax_line_ids.filtered(
                lambda x: x.field_number == int(field)
            )
            self.assertAlmostEqual(
                sum(lines.mapped('amount')), result, 2,
                "Incorrect result in field %s" % field
            )
        # Check computed fields
        self.assertAlmostEqual(self.model390.casilla_33, 17700.0, 2)
        self.assertAlmostEqual(self.model390.casilla_34, 2252.0, 2)
        self.assertAlmostEqual(self.model390.casilla_47, 2517.0, 2)
        self.assertAlmostEqual(self.model390.casilla_48, 6660.0, 2)
        self.assertAlmostEqual(self.model390.casilla_49, 797.4, 2)
        self.assertAlmostEqual(self.model390.casilla_50, 2880.0, 2)
        self.assertAlmostEqual(self.model390.casilla_51, 341.1, 2)
        self.assertAlmostEqual(self.model390.casilla_52, 3150.0, 2)
        self.assertAlmostEqual(self.model390.casilla_53, 372.6, 2)
        self.assertAlmostEqual(self.model390.casilla_54, 3420.0, 2)
        self.assertAlmostEqual(self.model390.casilla_55, 404.1, 2)
        self.assertAlmostEqual(self.model390.casilla_56, 1800.0, 2)
        self.assertAlmostEqual(self.model390.casilla_57, 261.0, 2)
        self.assertAlmostEqual(self.model390.casilla_58, 7200.0, 2)
        self.assertAlmostEqual(self.model390.casilla_59, 891.0, 2)
        self.assertAlmostEqual(self.model390.casilla_597, 4500.0, 2)
        self.assertAlmostEqual(self.model390.casilla_598, 576.0, 2)
        self.assertAlmostEqual(self.model390.casilla_64, 2408.45, 2)
        self.assertAlmostEqual(self.model390.casilla_65, 108.55, 2)
        self.assertAlmostEqual(self.model390.casilla_86, 108.55, 2)
        self.assertAlmostEqual(self.model390.casilla_108, 26680.0, 2)
        # Export to BOE
        export_to_boe = self.env['l10n.es.aeat.report.export_to_boe'].create({
            'name': 'test_export_to_boe.txt',
        })
        export_config_xml_ids = [
            "l10n_es_aeat_mod390.aeat_mod390_2019_main_export_config",
            "l10n_es_aeat_mod390.aeat_mod390_2021_main_export_config",
            "l10n_es_aeat_mod390.aeat_mod390_2022_main_export_config",
            "l10n_es_aeat_mod390.aeat_mod390_2024_main_export_config",
            "l10n_es_aeat_mod390.aeat_mod390_2025_main_export_config",
            "l10n_es_aeat_mod390.aeat_mod390_2026_main_export_config",
        ]
        for xml_id in export_config_xml_ids:
            export_config = self.env.ref(xml_id)
            self.assertTrue(
                export_to_boe._export_config(self.model390, export_config)
            )

    def test_02_export_config_by_period(self):
        expected = {
            "2023-06-30": "aeat_mod390_2023_main_export_config",
            "2024-06-30": "aeat_mod390_2024_main_export_config",
            "2025-06-30": "aeat_mod390_2025_main_export_config",
            "2026-06-30": "aeat_mod390_2026_main_export_config",
        }
        for date, xml_id in expected.items():
            self.assertEqual(
                self.model390._get_export_config(date),
                self.env.ref("l10n_es_aeat_mod390.%s" % xml_id),
                "Wrong export config for %s" % date,
            )

    def test_05_export_2025_layout(self):
        self.model390.write({
            "year": 2025,
            "date_start": "2025-01-01",
            "date_end": "2025-12-31",
        })
        self._invoice_sale_create("2025-03-10")
        self.model390.button_calculate()
        config = self.env.ref(
            "l10n_es_aeat_mod390.aeat_mod390_2025_main_export_config")
        export_to_boe = self.env["l10n.es.aeat.report.export_to_boe"].create({
            "name": "test_export_to_boe.txt",
        })
        content = export_to_boe._export_config(self.model390, config)
        # AEAT record design dr390e2025: header (328) + pages 1 (1187),
        # 2 (1806), 2 bis (531), 3 (1840), 4 (854), 6 (828), 7 (776) +
        # trailer (18); pages 5 and 8 are not exported
        self.assertEqual(len(content), 8168)
        # [01] Base imponible 4%: page 2, position 81, length 17
        base_4 = sum(self.model390.tax_line_ids.filtered(
            lambda x: x.field_number == 1).mapped("amount"))
        self.assertTrue(base_4)
        self.assertEqual(content[1515:1526], b"<T39002000>")
        self.assertEqual(int(content[1595:1612]), round(base_4 * 100))

    def _export_2026(self):
        config = self.env.ref(
            "l10n_es_aeat_mod390.aeat_mod390_2026_main_export_config")
        export_to_boe = self.env["l10n.es.aeat.report.export_to_boe"].create({
            "name": "test_export_to_boe.txt",
        })
        return export_to_boe._export_config(self.model390, config)

    def test06_export_config_2026_by_period(self):
        self.assertEqual(
            self.model390._get_export_config("2025-06-30"),
            self.env.ref(
                "l10n_es_aeat_mod390.aeat_mod390_2025_main_export_config"),
        )
        self.assertEqual(
            self.model390._get_export_config("2025-12-31"),
            self.env.ref(
                "l10n_es_aeat_mod390.aeat_mod390_2025_main_export_config"),
        )
        self.assertEqual(
            self.model390._get_export_config("2026-01-01"),
            self.env.ref(
                "l10n_es_aeat_mod390.aeat_mod390_2026_main_export_config"),
        )
        self.assertEqual(
            self.model390._get_export_config("2026-06-30"),
            self.env.ref(
                "l10n_es_aeat_mod390.aeat_mod390_2026_main_export_config"),
        )

    def test07_export_2026_layout(self):
        self._calculate_year(2026)
        self.model390.casilla_95 = 123.45
        content = self._export_2026()
        # AEAT record design dr390e2026: header (328) + pages 1 (1188),
        # 2 (1806), 2 bis (531), 3 (1840), 4 (854), 6 (862), 7 (781) +
        # trailer (18); pages 5 and 8 are not exported
        self.assertEqual(len(content), 8208)
        # Page 1 starts at 328; fuel prepayment flag at position 133
        self.assertEqual(content[328:339], b"<T39001000>")
        self.assertEqual(content[460:461], b"2")
        self.assertEqual(content[1504:1516], b"</T39001000>")
        # Page 6 starts at 6547: [112] at 81 and 225, [86] at 98
        self.assertEqual(content[6547:6558], b"<T39006000>")
        self.assertEqual(int(content[6627:6644]), 0)
        self.assertEqual(
            int(content[6644:6661]),
            round(self.model390.casilla_86 * 100),
        )
        self.assertEqual(int(content[6771:6788]), 0)
        # [95] at 259, right after the section 8 [112] and [94]
        self.assertEqual(int(content[6805:6822]), 12345)
        self.assertEqual(content[7397:7409], b"</T39006000>")
        # Page 7 starts at 7409 and ends at position 770 + 12
        self.assertEqual(content[7409:7420], b"<T39007000>")
        self.assertEqual(content[8178:8190], b"</T39007000>")
        # Five prorate blocks: activity (40) at 200 + 84 * n followed by
        # the 4-char CNAE [114] at 240, 324, 408, 492 and 576
        page_7 = 7409 - 1
        for block in range(5):
            activity = 200 + 84 * block
            self.assertTrue(
                content[page_7 + activity - 1:page_7 + activity].isdigit())
            self.assertEqual(
                content[page_7 + activity:page_7 + activity + 44],
                b" " * 44,
            )
            self.assertTrue(
                content[page_7 + activity + 44:
                        page_7 + activity + 45].isdigit())

    def test10_migration_reassigns_2026_config(self):
        config_2025 = self.env.ref(
            "l10n_es_aeat_mod390.aeat_mod390_2025_main_export_config")
        config_2026 = self.env.ref(
            "l10n_es_aeat_mod390.aeat_mod390_2026_main_export_config")
        report_2026 = self.model390.copy({
            "name": "9990000002026",
            "year": 2026,
            "date_start": "2026-01-01",
            "date_end": "2026-12-31",
            "export_config_id": config_2025.id,
        })
        report_2025 = self.model390.copy({
            "name": "9990000002025",
            "year": 2025,
            "date_start": "2025-01-01",
            "date_end": "2025-12-31",
            "export_config_id": config_2025.id,
        })
        module_path = get_module_path("l10n_es_aeat_mod390")
        version = load_information_from_description_file(
            "l10n_es_aeat_mod390")["version"]
        path = os.path.join(
            module_path, "migrations", "11.0.6.2.0", "post-migration.py")
        self.assertGreaterEqual(
            parse_version(version), parse_version("11.0.6.2.0"))
        spec = importlib.util.spec_from_file_location("mod390_mig", path)
        migration = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(migration)
        migration.migrate(self.env.cr, "11.0.6.1.0")
        (report_2026 | report_2025).invalidate_cache()
        self.assertEqual(report_2026.export_config_id, config_2026)
        self.assertEqual(report_2025.export_config_id, config_2025)

    def _calculate_year(self, year):
        self.model390.write({
            "year": year,
            "date_start": "%s-01-01" % year,
            "date_end": "%s-12-31" % year,
        })
        self._invoice_sale_create("%s-03-10" % year)
        self.model390.button_calculate()
        self.assertTrue(self.model390.casilla_65)

    def test08_fuel_prepayment_reduces_casilla_86(self):
        self._calculate_year(2026)
        self.model390.write({"casilla_85": 10.0, "casilla_112": 100.0})
        before = self.model390.casilla_86
        self.model390.has_fuel_prepayment = True
        self.assertEqual(self.model390.casilla_86, before - 100.0)
        content = self._export_2026()
        self.assertEqual(content[460:461], b"1")
        self.assertEqual(int(content[6627:6644]), 10000)
        self.assertEqual(int(content[6771:6788]), 0)
        self.assertEqual(
            int(content[6644:6661]),
            round(self.model390.casilla_86 * 100),
        )

    def test09_casilla_112_ignored_without_flag_or_before_2026(self):
        self._calculate_year(2026)
        self.model390.write({
            "casilla_85": 10.0,
            "has_fuel_prepayment": False,
            "casilla_112": 100.0,
        })
        self.assertEqual(
            self.model390.casilla_86, self.model390.casilla_65 - 10.0)
        content = self._export_2026()
        self.assertEqual(content[460:461], b"2")
        self.assertEqual(int(content[6627:6644]), 0)
        self.model390.write({
            "year": 2025,
            "date_start": "2025-01-01",
            "date_end": "2025-12-31",
            "has_fuel_prepayment": True,
        })
        self.assertEqual(
            self.model390.casilla_86, self.model390.casilla_65 - 10.0)

    def test11_casilla_112_cannot_be_negative(self):
        self._calculate_year(2026)
        with self.assertRaises(ValidationError):
            self.model390.casilla_112 = -100.0


class TestL10nEsAeatMod390Map2024(TestL10nEsAeatMod390Base):
    def setUp(self):
        super().setUp()
        self.model390.write({
            'year': 2024,
            'date_start': '2024-01-01',
            'date_end': '2024-12-31',
        })
        # Some mapped templates (temporary reduced rates) are archived
        self.map_2024 = self.env.ref(
            'l10n_es_aeat_mod390.aeat_mod390_2024_map'
        ).with_context(active_test=False)

    def _refund(self, invoice, dt, bankruptcy=False):
        refund = invoice.sudo(self.billing_user).refund(
            date_invoice=dt, journal_id=self.journal_misc.id)
        refund.is_bankrupcy_uncollectible_debt = bankruptcy
        refund.action_invoice_open()
        return refund

    def _field_amount(self, number):
        return sum(self.model390.tax_line_ids.filtered(
            lambda x: x.field_number == number).mapped('amount'))

    def _field_moves(self, number):
        return self.model390.tax_line_ids.filtered(
            lambda x: x.field_number == number).mapped('move_line_ids.move_id')

    def test_03_map_2024_resolves_taxes(self):
        redirected = self.model390._get_redirect_map_lines()
        for map_line in self.map_2024.map_line_ids:
            module, xml_id = map_line.get_external_id()[map_line.id].split('.')
            if module != 'l10n_es_aeat_mod390':
                # Lines added by other modules (e.g. OSS) get their own taxes
                continue
            self.assertFalse(
                map_line.tax_ids.filtered(lambda t: t.amount_type == 'group'),
                "Map line %s uses a group tax instead of its children" % xml_id,
            )
            if xml_id in redirected:
                self.assertFalse(map_line.tax_ids)
                self.assertTrue(self.env.ref(
                    'l10n_es_aeat_mod390.%s' % redirected[xml_id]
                ).with_context(active_test=False).tax_ids)
            else:
                self.assertTrue(
                    map_line.tax_ids, "Map line %s has no taxes" % xml_id)

    def test_04_bankruptcy_boxes(self):
        regular_refunds = self.env['account.invoice']
        bankrupt_refunds = self.env['account.invoice']
        for create in (self._invoice_sale_create,
                       self._invoice_purchase_create):
            regular_refunds |= self._refund(create('2024-02-11'), '2024-05-01')
            bankrupt_refunds |= self._refund(
                create('2024-02-12'), '2024-06-01', bankruptcy=True)
        self.assertTrue(all(bankrupt_refunds.mapped(
            'move_id.is_bankrupcy_uncollectible_debt')))
        self.model390.button_calculate()
        for regular_field, bankrupt_field in ((29, 31), (30, 32)):
            self.assertEqual(
                self._field_moves(regular_field), regular_refunds.mapped('move_id'))
            self.assertEqual(
                self._field_moves(bankrupt_field),
                bankrupt_refunds.mapped('move_id'))
            self.assertAlmostEqual(
                self._field_amount(bankrupt_field),
                self._field_amount(regular_field), 2)


class TestL10nEsAeatMod390Using303(TestL10nEsAeatMod390Base):
    def setUp(self):
        super().setUp()
        self.model390_2018 = self.env["l10n.es.aeat.mod390.report"].create(
            {
                "name": "999000001390",
                "company_id": self.company.id,
                "company_vat": "1234567890",
                "contact_name": "Test owner",
                "type": "N",
                "support_type": "T",
                "contact_phone": "911234455",
                "year": 2018,
                "period_type": "0A",
                "date_start": "2018-01-01",
                "date_end": "2018-12-31",
                "journal_id": self.journal_misc.id,
                "use_303": True,
            }
        )

    def test_model_390_using_303_01(self):
        # Check use 303 activated but no 303 reports exist
        # Purchase invoices
        self._invoice_purchase_create("2018-01-01")
        self._invoice_purchase_create("2018-04-01")
        self._invoice_purchase_create("2018-07-01")
        self._invoice_purchase_create("2018-10-01")
        # Sale invoices
        self._invoice_sale_create("2018-01-01")
        self._invoice_sale_create("2018-07-01")
        self._invoice_sale_create("2018-10-01")
        # Calculate 390
        self.model390_2018.button_calculate()
        self.assertAlmostEqual(self.model390_2018.casilla_85, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_95, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_97, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_98, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_662, 0.0, 2)

    def test_model_390_using_303_02(self):
        # Check use 303 activated and 303 reports exist but none are to be enter
        # and last period is to return with remaining compensation
        # Purchase invoices
        self._invoice_purchase_create("2018-01-01")
        self._invoice_purchase_create("2018-10-01")
        # Reports 303
        model303_1T = self.env["l10n.es.aeat.mod303.report"].create(
            {
                "name": "9991000000303",
                "company_id": self.company.id,
                "company_vat": "1234567890",
                "contact_name": "Test owner",
                "type": "N",
                "support_type": "T",
                "contact_phone": "911234455",
                "year": 2018,
                "period_type": "1T",
                "date_start": "2018-01-01",
                "date_end": "2018-03-31",
                "journal_id": self.journal_misc.id,
            }
        )
        model303_2T = model303_1T.copy(
            {
                "name": "9992000000303",
                "period_type": "2T",
                "date_start": "2018-04-01",
                "date_end": "2018-06-30",
            }
        )
        model303_3T = model303_1T.copy(
            {
                "name": "9993000000303",
                "period_type": "3T",
                "date_start": "2018-07-01",
                "date_end": "2018-09-30",
            }
        )
        model303_4T = model303_1T.copy(
            {
                "name": "9994000000303",
                "period_type": "4T",
                "date_start": "2018-10-01",
                "date_end": "2018-12-31",
            }
        )
        # Calculate reports
        model303_1T.button_calculate()
        model303_2T.button_calculate()
        model303_3T.button_calculate()
        model303_4T.button_calculate()
        self.model390_2018.button_calculate()
        # Check casilla_85, casilla_95, casilla_97, casilla_98, casilla_662
        self.assertAlmostEqual(self.model390_2018.casilla_85, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_95, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_97, 560.85, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_98, 0.0, 2)
        # To compensate this year = 560.85 (OCA 16.0: 674.48; the v11 303
        # chains the pending fees to compensate differently from 1T to 3T)
        # Total compensation applied this year = 0
        # Compensation from previous years = 0
        # Then C662 = 560.85
        self.assertAlmostEqual(self.model390_2018.casilla_662, 560.85, 2)

        model303_4T.return_last_period = True
        model303_4T.button_calculate()
        model303_4T.potential_cuota_compensar = 874.48
        self.model390_2018.button_calculate()
        # Check casilla_85, casilla_95, casilla_97, casilla_98, casilla_662
        self.assertAlmostEqual(self.model390_2018.casilla_85, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_95, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_97, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_98, 1121.70, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_662, 0.0, 2)

        model303_1T.potential_cuota_compensar = 500.0
        model303_1T.button_calculate()
        self.model390_2018.button_calculate()
        # Check casilla_85, casilla_95, casilla_97, casilla_98, casilla_662
        self.assertAlmostEqual(self.model390_2018.casilla_85, 500.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_95, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_97, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_98, 1121.70, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_662, 0.0, 2)

        model303_1T.potential_cuota_compensar = 1000.0
        model303_1T.button_calculate()
        self.model390_2018.button_calculate()
        # Check casilla_85, casilla_95, casilla_97, casilla_98, casilla_662
        self.assertAlmostEqual(self.model390_2018.casilla_85, 560.85, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_95, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_97, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_98, 1121.70, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_662, 0.0, 2)

    def test_model_390_using_303_03(self):
        # Check use 303 activated, 303 reports exist and last period is to compensate
        # Purchase invoices
        self._invoice_purchase_create("2018-01-01")
        self._invoice_purchase_create("2018-04-01")
        self._invoice_purchase_create("2018-07-01")
        self._invoice_purchase_create("2018-10-01")
        # # Sale invoices
        self._invoice_sale_create("2018-01-01")
        self._invoice_sale_create("2018-04-01")
        self._invoice_sale_create("2018-07-01")
        # Reports 303
        model303_1T = self.env["l10n.es.aeat.mod303.report"].create(
            {
                "name": "9991000000303",
                "company_id": self.company.id,
                "company_vat": "1234567890",
                "contact_name": "Test owner",
                "type": "N",
                "support_type": "T",
                "contact_phone": "911234455",
                "year": 2018,
                "period_type": "1T",
                "date_start": "2018-01-01",
                "date_end": "2018-03-31",
                "journal_id": self.journal_misc.id,
            }
        )
        model303_2T = model303_1T.copy(
            {
                "name": "9992000000303",
                "period_type": "2T",
                "date_start": "2018-04-01",
                "date_end": "2018-06-30",
            }
        )
        model303_3T = model303_1T.copy(
            {
                "name": "9993000000303",
                "period_type": "3T",
                "date_start": "2018-07-01",
                "date_end": "2018-09-30",
            }
        )

        model303_4T = model303_1T.copy(
            {
                "name": "9994000000303",
                "period_type": "4T",
                "date_start": "2018-10-01",
                "date_end": "2018-12-31",
            }
        )
        # Calculate reports
        model303_1T.button_calculate()
        model303_2T.button_calculate()
        model303_3T.button_calculate()
        model303_4T.button_calculate()
        self.model390_2018.button_calculate()
        # Check casilla_85, casilla_95, casilla_97, casilla_98, casilla_662
        self.assertAlmostEqual(self.model390_2018.casilla_85, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_95, 2415.75, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_97, 560.85, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_98, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_662, 0.0, 2)

        model303_1T.potential_cuota_compensar = 2000.0
        model303_1T.button_calculate()
        self.model390_2018.button_calculate()
        # Check casilla_85, casilla_95, casilla_97, casilla_98, casilla_662
        self.assertAlmostEqual(self.model390_2018.casilla_85, 805.25, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_95, 1610.50, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_97, 560.85, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_98, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_662, 0.0, 2)

        model303_4T.return_last_period = True
        model303_4T.button_calculate()
        self.model390_2018.button_calculate()
        # Check casilla_85, casilla_95, casilla_97, casilla_98, casilla_662
        self.assertAlmostEqual(self.model390_2018.casilla_85, 805.25, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_95, 1610.50, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_97, 0.0, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_98, 560.85, 2)
        self.assertAlmostEqual(self.model390_2018.casilla_662, 0.0, 2)

    def test_06_casilla_85_monthly_303(self):
        january = self.env["l10n.es.aeat.mod303.report"].create({
            "name": "9990100000303",
            "company_id": self.company.id,
            "company_vat": "1234567890",
            "contact_name": "Test owner",
            "type": "N",
            "support_type": "T",
            "contact_phone": "911234455",
            "year": 2018,
            "period_type": "01",
            "date_start": "2018-01-01",
            "date_end": "2018-01-31",
            "journal_id": self.journal_misc.id,
            "potential_cuota_compensar": 100.0,
            "cuota_compensar": 100.0,
        })
        # March applies fees generated earlier this year
        march = january.copy({
            "name": "9990300000303",
            "period_type": "03",
            "date_start": "2018-03-01",
            "date_end": "2018-03-31",
            "potential_cuota_compensar": 300.0,
            "cuota_compensar": 300.0,
        })
        # Only what came from previous years (January's pending fees) counts
        self.assertAlmostEqual(
            self.model390_2018._calculate_casilla_85(january | march),
            100.0, 2)
