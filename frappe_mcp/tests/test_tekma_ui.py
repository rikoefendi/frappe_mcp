from unittest import TestCase
from unittest.mock import patch

from frappe_mcp import tekma_ui
from frappe_mcp.guards import ToolError


class TestTekmaUI(TestCase):
    def test_denied(self):
        with patch.object(tekma_ui, 'check_doctype', side_effect=ToolError('denied')):
            self.assertFalse(tekma_ui.allowed())
            with self.assertRaises(ToolError):
                tekma_ui.read_resource()

    def test_resource(self):
        with patch.object(tekma_ui, 'check_doctype'), patch.object(tekma_ui.frappe, 'conf', {}):
            self.assertTrue(tekma_ui.allowed())
            content = tekma_ui.read_resource()
            self.assertIn('Tekma Connected', content['text'])
            self.assertNotIn('tools/call', content['text'])
            self.assertEqual(content['uri'], tekma_ui.URI)
            self.assertEqual(content['mimeType'], 'text/html;profile=mcp-app')
            self.assertEqual(tekma_ui.tool_meta()['ui']['resourceUri'], tekma_ui.URI)

    def test_dashboard_mode(self):
        with patch.object(tekma_ui, 'check_doctype'), patch.object(tekma_ui.frappe, 'conf', {'tekma_mcp_ui_minimal': False}):
            self.assertIn('tools/call', tekma_ui.read_resource()['text'])

    def test_sales_person_cap(self):
        with patch('frappe_mcp.tools.aggregate', return_value={'rows': [{'name': 'SO-1'}], 'limit': 1}):
            result = tekma_ui.sales_person_orders(sales_person='SP-1', filters=[])
            self.assertEqual(result, {'names': ['SO-1'], 'truncated': True})
