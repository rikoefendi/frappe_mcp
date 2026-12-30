from unittest import TestCase
from unittest.mock import patch

from frappe_mcp import api, tekma_ui


class TestResourceProtocol(TestCase):
    def dispatch(self, method, version, params=None):
        return api._dispatch({}, 'test-user', 1, method, params or {}, version)

    def test_stateless_cache_fields(self):
        content = {'uri': tekma_ui.URI, 'mimeType': tekma_ui.MIME, 'text': 'Tekma Connected'}
        with patch.object(tekma_ui, 'allowed', return_value=True), patch.object(tekma_ui, 'read_resource', return_value=content):
            for method in ('server/discover', 'resources/list', 'resources/read'):
                with self.subTest(method=method):
                    result = self.dispatch(method, '2026-07-28', {'uri': tekma_ui.URI})['result']
                    self.assertEqual(result['cacheScope'], 'private')
                    self.assertIsInstance(result['ttlMs'], int)
                    self.assertGreaterEqual(result['ttlMs'], 0)
                    if method == 'resources/read':
                        self.assertEqual(result['contents'], [content])
                        self.assertEqual(result['ttlMs'], 0)

    def test_legacy_resources_omit_cache_fields(self):
        with patch.object(tekma_ui, 'allowed', return_value=True), patch.object(tekma_ui, 'read_resource', return_value={}):
            for version in ('2025-11-25', '2025-06-18', '2025-03-26', None):
                for method in ('resources/list', 'resources/read'):
                    with self.subTest(version=version, method=method):
                        result = self.dispatch(method, version, {'uri': tekma_ui.URI})['result']
                        self.assertNotIn('ttlMs', result)
                        self.assertNotIn('cacheScope', result)

    def test_denied_resources_stay_private(self):
        with patch.object(tekma_ui, 'allowed', return_value=False), patch.object(tekma_ui, 'read_resource') as read:
            result = self.dispatch('resources/list', '2026-07-28')['result']
            self.assertEqual(result['resources'], [])
            self.assertEqual(result['cacheScope'], 'private')
            body = self.dispatch('resources/read', '2026-07-28', {'uri': tekma_ui.URI})
            self.assertEqual(body['error']['code'], api.INVALID_PARAMS)
            read.assert_not_called()

    def test_unknown_resource_is_rejected(self):
        with patch.object(tekma_ui, 'read_resource') as read:
            body = self.dispatch('resources/read', '2026-07-28', {'uri': 'ui://unknown'})
            self.assertEqual(body['error']['code'], api.INVALID_PARAMS)
            read.assert_not_called()
