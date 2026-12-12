import pytest

import iwlib.iwconfig
import iwlib.iwlist
import iwlib.utils
from iwlib._iwlib import ffi, lib


class FakeIwlib:
    """Stands in for the cffi ``lib`` object in tests.

    Everything is passed through to the real libiw except the calls that
    query the kernel, so the formatting code (iw_print_key, iw_ether_ntop
    and so on) still runs for real while the device state is made up.

    ``responses`` maps an ioctl request (e.g. ``lib.SIOCGIWMODE``) to a
    function that fills in the ``struct iwreq``. Requests without an entry
    fail, as they would on a driver that doesn't support them.
    """

    def __init__(self):
        self.responses = {lib.SIOCGIWNAME: lambda wrq: None}
        self.requests = []
        self.range_version = None
        self.scan_results = []

    def __getattr__(self, name):
        return getattr(lib, name)

    def iw_get_ext(self, sock, interface, request, wrq):
        self.requests.append(request)
        respond = self.responses.get(request)
        if respond is None:
            return -1
        respond(wrq)
        return 0

    def iw_get_stats(self, sock, interface, stats, range, has_range):
        return -1

    def iw_get_range_info(self, sock, interface, range):
        if self.range_version is None:
            return -1
        range.we_version_compiled = self.range_version
        return 0

    def iw_scan(self, sock, interface, we_version, head):
        # Link the results into a list the way libiw does.
        head.result = ffi.NULL
        for result in reversed(self.scan_results):
            result.next = head.result
            head.result = result
        return 0


@pytest.fixture
def fake_iwlib(monkeypatch):
    fake = FakeIwlib()
    for module in (iwlib.iwconfig, iwlib.iwlist, iwlib.utils):
        monkeypatch.setattr(module, 'iwlib', fake)
    return fake
