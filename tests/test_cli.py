import contextlib
import io
import json
import unittest
from unittest.mock import patch
import urllib.error
import whatsmyip

class ClientTests(unittest.TestCase):
    def response(self, value):
        return contextlib.closing(io.BytesIO(json.dumps(value).encode()))

    def test_ipv6_query_and_verified_response(self):
        with patch('urllib.request.urlopen', return_value=self.response({'ip': '2001:db8::1'})) as call:
            self.assertEqual(whatsmyip.lookup('2001:db8::1')['ip'], '2001:db8::1')
            self.assertIn('ip=2001%3Adb8%3A%3A1', call.call_args.args[0].full_url)
            self.assertEqual(call.call_args.kwargs['timeout'], 10)

    def test_wrong_address_rejected(self):
        with patch('urllib.request.urlopen', return_value=self.response({'ip': '192.0.2.2'})):
            with self.assertRaises(ValueError): whatsmyip.lookup('192.0.2.1')

    def test_invalid_input_never_connects(self):
        with patch('urllib.request.urlopen') as call, contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit): whatsmyip.main(['https://example.com'])
            call.assert_not_called()

    def test_rate_limit_error_has_no_stdout(self):
        error = urllib.error.HTTPError('',429,'rate limit',{},None)
        out, err = io.StringIO(), io.StringIO()
        with patch('urllib.request.urlopen', side_effect=error), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(whatsmyip.main([]), 1)
        self.assertEqual(out.getvalue(), '')
        self.assertIn('rate limit', err.getvalue())

    def test_preserves_freshness_notes(self):
        with patch('whatsmyip.lookup', return_value={'ip':'192.0.2.1','note':'Approximate; stale data','network_note':'Network not retail provider'}), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(whatsmyip.main([]),0)
        self.assertIn('Approximate; stale data',out.getvalue())
        self.assertIn('Network not retail provider',out.getvalue())

    def test_oversized_response(self):
        with patch('urllib.request.urlopen', return_value=contextlib.closing(io.BytesIO(b'x'*65537))):
            with self.assertRaises(ValueError): whatsmyip.lookup()

if __name__ == '__main__': unittest.main()
