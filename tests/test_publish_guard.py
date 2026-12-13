import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from publish_guard import PublishHold, scan, export_shape


class GuardTests(unittest.TestCase):
    def test_sensitive_patterns(self):
        for text, expected in (
            ('https://drive.google.com/drive/folders/sample', 'drive-or-docs-reference'),
            ('https%3A%2F%2Fdocs.google.com%2Fdocument%2Fd%2Fsample', 'drive-or-docs-reference'),
            ('files.instinct.com/example', 'hosted-page-reference'),
            ('https://example.org/public', 'unapproved-url'),
            ('tester&#64;example.org', 'email'),
            ('@example-user', 'handle'),
            ('-----BEGIN OPENSSH PRIVATE KEY-----', 'credential'),
            ('token: ExampleCredential1234', 'credential'),
            ('account_id: example', 'account'),
            ('ABCdEf1234567890', 'identifier'),
            ('٠١٢٣٤٥٦٧٨٩١', 'phone-or-long-number'),
        ):
            with self.subTest(expected=expected):
                self.assertIn(expected, scan(text))

    def test_ordinary_text(self):
        self.assertFalse(scan('الفيديو 1080x1920، بند N135، 3.10 LUFS'))

    def test_export_rejects_unexpected_field(self):
        payload = dict(access='PRIVATE', generation=29, url='https://example.org',
                       data=dict(nodes={'root': dict(type='Region', props={}, children=[])},
                                 values={}, seq=1))
        export_shape(payload, [])
        payload['data']['nodes']['root']['props']['unexpected'] = True
        with self.assertRaisesRegex(PublishHold, 'unexpected or missing fields'):
            export_shape(payload, [])


if __name__ == '__main__':
    unittest.main()
