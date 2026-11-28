# WhatsMyIP CLI

Check your public IP, look up an IPv4 or IPv6 address, and get network information from [WhatsMyIP.com](https://whatsmyip.com) without leaving your terminal.

A single Python file. No third-party dependencies, API key, account, or background process.

## Install

Download and extract the [latest release](https://github.com/oden-wq/whatsmyip-cli/releases/latest). Requires Python 3.9 or newer on macOS, Linux, or Windows. On Windows, replace `python3` with `py -3` if needed.

```sh
python3 whatsmyip.py
python3 whatsmyip.py 1.1.1.1
python3 whatsmyip.py 2606:4700:4700::1111
```

## Use in scripts

```sh
# Just your public address, with no branding or extra output
python3 whatsmyip.py --ip-only

# Complete response, including data sources and freshness notes
python3 whatsmyip.py 1.1.1.1 --json

# Set a network timeout (1–60 seconds)
python3 whatsmyip.py --timeout 5
```

Exit status is `0` on success, `1` on a lookup/network failure, and `2` for invalid arguments. Errors go to stderr; failed lookups do not produce stdout. The client makes one request and does not retry automatically.

## What the result means

Your public IP is the address seen by the service. A VPN, proxy, corporate network, or carrier NAT can make it different from your device's local address. The command does not force an IPv4 or IPv6 connection; supply an address explicitly to look up that family.

Location is approximate. The network organization is not necessarily your retail provider. Missing fields are not invented. Normal output and JSON preserve the service's source dates and freshness warnings; `--ip-only` deliberately omits that metadata. The tool is not a VPN leak test.

## Service and privacy

Requests use HTTPS to `https://whatsmyip.com/api/ip-info`. The service receives your connection IP and any address you choose to look up. There is no additional client telemetry, local history, or credential storage. Read the [website](https://whatsmyip.com) for service information.

The public endpoint is rate-limited. Avoid bulk lookups and tight polling loops. A `429` response means you should try again later. Availability and API responses depend on the hosted service.

This repository contains only the newly written standalone client, not the WhatsMyIP website or backend. The MIT license covers this client code, not third-party data or the hosted service. Source and license information returned by the API remains in JSON output.

## Development

```sh
python3 -m unittest discover -s tests -v
```

The tests cover address validation, IPv6 query encoding, mismatched responses, response size limits, rate-limit errors, and preservation of freshness warnings.
