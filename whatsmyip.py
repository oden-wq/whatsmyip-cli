#!/usr/bin/env python3
"""Small, dependency-free client for the public WhatsMyIP.com IP information API."""
import argparse
import ipaddress
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

VERSION = '1.0.0'
ENDPOINT = 'https://whatsmyip.com/api/ip-info'


def lookup(address=None, timeout=10):
    query = '' if address is None else '?' + urllib.parse.urlencode({'ip': str(ipaddress.ip_address(address))})
    request = urllib.request.Request(ENDPOINT + query, headers={
        'Accept': 'application/json', 'User-Agent': 'WhatsMyIP-CLI/' + VERSION,
    })
    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = response.read(65537)
    if len(raw) > 65536:
        raise ValueError('Response exceeds the size limit')
    data = json.loads(raw)
    if not isinstance(data, dict) or not isinstance(data.get('ip'), str):
        raise ValueError('API returned an invalid response')
    ipaddress.ip_address(data['ip'])
    if address and ipaddress.ip_address(data['ip']) != ipaddress.ip_address(address):
        raise ValueError('API returned a different IP address')
    return data


def main(argv=None):
    parser = argparse.ArgumentParser(description='Look up your public IP or an IPv4/IPv6 address using WhatsMyIP.com.')
    parser.add_argument('address', nargs='?', help='Optional IPv4/IPv6 address (not a hostname)')
    output = parser.add_mutually_exclusive_group()
    output.add_argument('--json', action='store_true', help='Print the full API JSON, including source and freshness notes')
    output.add_argument('--ip-only', action='store_true', help='Print only the IP, for scripts')
    parser.add_argument('--timeout', type=float, default=10, help='Network timeout in seconds, 1–60 (default: 10)')
    parser.add_argument('--version', action='version', version=VERSION)
    args = parser.parse_args(argv)
    if not 1 <= args.timeout <= 60:
        parser.error('--timeout must be between 1 and 60 seconds')
    if args.address:
        try:
            ipaddress.ip_address(args.address)
        except ValueError:
            parser.error('address must be a valid IPv4 or IPv6 address')
    try:
        data = lookup(args.address, args.timeout)
    except urllib.error.HTTPError as error:
        detail = 'rate limit reached; try again later' if error.code == 429 else 'service returned HTTP ' + str(error.code)
        print('whatsmyip: ' + detail, file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as error:
        print('whatsmyip: lookup failed (' + type(error).__name__ + '); check the connection or try again later', file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    elif args.ip_only:
        print(data['ip'])
    else:
        print('WhatsMyIP.com · ' + data['ip'])
        for field, label in [('address_family', 'Family'), ('country', 'Country'), ('region', 'Region'), ('city', 'City'), ('isp', 'Network'), ('asn', 'ASN'), ('timezone', 'Timezone'), ('location_source', 'Location source'), ('location_updated', 'Location updated'), ('network_source', 'Network source'), ('network_updated', 'Network updated')]:
            if data.get(field) is not None:
                print(label + ': ' + str(data[field]))
        for field in ['note', 'network_note']:
            if data.get(field):
                print('\n' + str(data[field]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
