[BUG] Webserver crashes on every request when it listens on IPv6 (`transport.client` unpacked as a 2-tuple)

#### Describe the bug
`HTTPChannelWithXForwardedFor.allHeadersReceived` in `evennia/server/webserver.py` (line 76 on `main`, commit 98b9df21c9) does:

```python
client_ip, port = self.transport.client
```

On an IPv4 socket `transport.client` is `(host, port)`, but on an IPv6 socket Twisted gives a 4-tuple `(host, port, flowinfo, scope_id)`. So when the webserver listens on `::` (for example `WEBSERVER_INTERFACES = ["::"]`, to serve both IPv4 and IPv6 with a dual-stack socket), every HTTP request fails with:

```
ValueError: too many values to unpack (expected 2)
```

and the website becomes unreachable on both protocols, since with a dual-stack socket IPv4 clients arrive as IPv4-mapped IPv6 addresses (4-tuples too). Line 80 then also writes back a 2-tuple, `self.transport.client = (forwarded, port)`.

#### To Reproduce
1. In `server/conf/settings.py` set `WEBSERVER_INTERFACES = ["::"]`.
2. `evennia start` (or `evennia reload`).
3. Open the website: no page is served, and `server.log` shows the `ValueError` above for each request.

Minimal reproduction without a server (Evennia 6.1.0, identical code on `main`):

```python
from unittest import mock
from twisted.web import http
from evennia.server import webserver

channel = mock.Mock()
channel.requests = [mock.Mock(getHeader=lambda name: None)]
channel.transport.client = ("2001:db8::1", 50000, 0, 0)   # what Twisted gives on IPv6
with mock.patch.object(http.HTTPChannel, "allHeadersReceived", lambda self: None):
    webserver.HTTPChannelWithXForwardedFor.allHeadersReceived(channel)
# ValueError: too many values to unpack (expected 2)
```

#### Expected behavior
The website works when listening on IPv6 (or dual-stack), and `X-Forwarded-For` handling keeps working for IPv6 upstream proxies.

#### Environment, Evennia version, OS etc
Evennia 6.1.0 (same code on `main` at 98b9df21c9), Django 6.0.11, Twisted 24.11.0 and 26.10.0, Python 3.13.5, Debian 13 with `net.ipv6.bindv6only = 0`.

#### Additional context
A minimal fix is to take only the first two elements and keep the rest of the tuple when rewriting it:

```python
client = self.transport.client
client_ip, port = client[:2]
proxy_chain = req.getHeader("X-FORWARDED-FOR")
if proxy_chain and client_ip in _UPSTREAM_IPS:
    forwarded = proxy_chain.split(", ", 1)[CLIENT]
    self.transport.client = (forwarded, port) + tuple(client[2:])
```

Note that `client_ip` for a dual-stack socket may also be an IPv4-mapped address (`::ffff:127.0.0.1`), which will not match `127.0.0.1` in `UPSTREAM_IPS`; normalizing it (for example with `ipaddress.ip_address(client_ip).ipv4_mapped`) would make `UPSTREAM_IPS` work the same on both kinds of socket.

We currently work around this by keeping the webserver and the websocket on IPv4 (`127.0.0.1`, behind an Apache reverse proxy), while the telnet port is dual-stack. #3951 (closed) was about the Portal returning no content on HTTP requests, but it did not touch this line.
