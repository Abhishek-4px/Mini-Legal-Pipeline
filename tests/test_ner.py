import unittest, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from ner.regex_ner import regex_ner
from ner.ml_ner import ml_ner


class TestRegexNER(unittest.TestCase):
    def test_money_rupee(self):
        text = "a penalty of ₹95,79,089."
        ents = regex_ner(text)
        labels = [e['label'] for e in ents]
        self.assertIn('MONEY', labels)
        money_ents = [e for e in ents if e['label'] == 'MONEY']
        self.assertEqual(money_ents[0]['text'], '₹95,79,089')

    def test_money_usd(self):
        text = "fee of USD 35152."
        ents = regex_ner(text)
        money_ents = [e for e in ents if e['label'] == 'MONEY']
        self.assertEqual(len(money_ents), 1)
        self.assertEqual(money_ents[0]['text'], 'USD 35152')

    def test_money_inr(self):
        text = "amount of INR 1207935."
        ents = regex_ner(text)
        money_ents = [e for e in ents if e['label'] == 'MONEY']
        self.assertEqual(money_ents[0]['text'], 'INR 1207935')

    def test_money_rs(self):
        text = "Pay Rs. 5,000."
        ents = regex_ner(text)
        self.assertEqual(ents[0]['label'], 'MONEY')
        self.assertIn("5,000", ents[0]['text'])

    def test_date_dd_mm_yyyy(self):
        text = "dated 03-07-2017."
        ents = regex_ner(text)
        date_ents = [e for e in ents if e['label'] == 'DATE']
        self.assertEqual(len(date_ents), 1)
        self.assertEqual(date_ents[0]['text'], '03-07-2017')

    def test_date_yyyy_mm_dd(self):
        text = "on 2017-05-08."
        ents = regex_ner(text)
        date_ents = [e for e in ents if e['label'] == 'DATE']
        self.assertEqual(len(date_ents), 1)
        self.assertEqual(date_ents[0]['text'], '2017-05-08')

    def test_date_dd_month_yyyy(self):
        text = "On 12 March 2024."
        ents = regex_ner(text)
        date_ents = [e for e in ents if e['label'] == 'DATE']
        self.assertEqual(len(date_ents), 1)
        self.assertEqual(date_ents[0]['text'], '12 March 2024')

    def test_date_slash(self):
        text = "on 30/10/2022."
        ents = regex_ner(text)
        date_ents = [e for e in ents if e['label'] == 'DATE']
        self.assertEqual(len(date_ents), 1)
        self.assertEqual(date_ents[0]['text'], '30/10/2022')

    def test_section_ref_simple(self):
        text = "Under Section 10 of the Act."
        ents = regex_ner(text)
        sec_ents = [e for e in ents if e['label'] == 'SECTION_REF']
        self.assertEqual(len(sec_ents), 1)
        self.assertEqual(sec_ents[0]['text'], 'Section 10')

    def test_section_ref_subsection(self):
        text = "Per Section 2(1)(a) of the Act."
        ents = regex_ner(text)
        sec_ents = [e for e in ents if e['label'] == 'SECTION_REF']
        self.assertEqual(len(sec_ents), 1)
        self.assertEqual(sec_ents[0]['text'], 'Section 2(1)(a)')

    def test_section_ref_rule(self):
        text = "Under Rule 8 of the Act."
        ents = regex_ner(text)
        sec_ents = [e for e in ents if e['label'] == 'SECTION_REF']
        self.assertEqual(len(sec_ents), 1)
        self.assertEqual(sec_ents[0]['text'], 'Rule 8')

    def test_section_ref_order_rule(self):
        text = "Order I Rule 8 of the Act."
        ents = regex_ner(text)
        sec_ents = [e for e in ents if e['label'] == 'SECTION_REF']
        self.assertEqual(len(sec_ents), 1)
        self.assertEqual(sec_ents[0]['text'], 'Order I Rule 8')

    def test_section_ref_clause_subsection(self):
        text = "Clause (b) of Sub-section (1) of Section 7 is applicable."
        ents = regex_ner(text)
        sec_ents = [e for e in ents if e['label'] == 'SECTION_REF']
        self.assertEqual(len(sec_ents), 1)
        self.assertEqual(sec_ents[0]['text'], 'Clause (b) of Sub-section (1) of Section 7')

    def test_notification_so(self):
        text = "notification S.O. 432(E) on date."
        ents = regex_ner(text)
        notif_ents = [e for e in ents if e['label'] == 'NOTIFICATION']
        self.assertEqual(len(notif_ents), 1)
        self.assertEqual(notif_ents[0]['text'], 'S.O. 432(E)')

    def test_notification_gsr(self):
        text = "G.S.R. 237(E) dated 01-01-2020."
        ents = regex_ner(text)
        notif_ents = [e for e in ents if e['label'] == 'NOTIFICATION']
        self.assertEqual(len(notif_ents), 1)
        self.assertEqual(notif_ents[0]['text'], 'G.S.R. 237(E)')


class TestMLNER(unittest.TestCase):
    def test_act_name(self):
        text = "the Indian Evidence Act, 1872 is cited."
        ents = ml_ner(text)
        act_ents = [e for e in ents if e['label'] == 'ACT_NAME']
        self.assertEqual(len(act_ents), 1)
        self.assertEqual(act_ents[0]['text'], 'Indian Evidence Act, 1872')

    def test_org_supreme_court(self):
        text = "the Supreme Court of India ruled."
        ents = ml_ner(text)
        org_ents = [e for e in ents if e['label'] == 'ORG']
        self.assertEqual(len(org_ents), 1)
        self.assertEqual(org_ents[0]['text'], 'Supreme Court of India')

    def test_org_rbi(self):
        text = "Reserve Bank of India issued guidelines."
        ents = ml_ner(text)
        org_ents = [e for e in ents if e['label'] == 'ORG']
        self.assertEqual(len(org_ents), 1)
        self.assertEqual(org_ents[0]['text'], 'Reserve Bank of India')

    def test_org_sebi(self):
        text = "Securities and Exchange Board of India mandated."
        ents = ml_ner(text)
        org_ents = [e for e in ents if e['label'] == 'ORG']
        self.assertEqual(len(org_ents), 1)
        self.assertEqual(org_ents[0]['text'], 'Securities and Exchange Board of India')

    def test_act_code_civil_procedure(self):
        text = "the Code of Civil Procedure, 1908 applies."
        ents = ml_ner(text)
        act_ents = [e for e in ents if e['label'] == 'ACT_NAME']
        self.assertEqual(len(act_ents), 1)
        self.assertEqual(act_ents[0]['text'], 'Code of Civil Procedure, 1908')

    def test_full_gold_sentence(self):
        """Test a full gold data sentence extracts all 6 entity types."""
        text = "Under Rule 8 of the Code of Civil Procedure, 1908, the Supreme Court of India issued notification S.O. 432(E) on 03-07-2017 imposing a penalty of ₹95,79,089."
        all_ents = regex_ner(text) + ml_ner(text)
        labels = {e['label'] for e in all_ents}
        self.assertIn('SECTION_REF', labels)
        self.assertIn('ACT_NAME', labels)
        self.assertIn('ORG', labels)
        self.assertIn('NOTIFICATION', labels)
        self.assertIn('DATE', labels)
        self.assertIn('MONEY', labels)


if __name__ == "__main__":
    unittest.main()