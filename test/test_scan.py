"""scan() result parsing, run against a faked kernel (see conftest)."""
from iwlib import scan
from iwlib._iwlib import ffi


def make_result(essid=None, freq=None):
    result = ffi.new('wireless_scan *')
    if essid is not None:
        result.b.essid_on = 1
        ffi.memmove(result.b.essid, essid, len(essid))
    if freq is not None:
        result.b.has_freq = 1
        result.b.freq = freq
    return result


def test_scan_includes_frequency(fake_iwlib):
    fake_iwlib.range_version = 22
    fake_iwlib.scan_results = [
        make_result(essid=b'first', freq=2.412e9),
        make_result(essid=b'second'),
    ]

    results = scan('wlan0')

    assert [r['ESSID'] for r in results] == [b'first', b'second']
    assert results[0]['Frequency'] == 2.412e9
    assert 'Frequency' not in results[1]


def test_scan_fails_without_wireless_extensions(fake_iwlib):
    import pytest
    with pytest.raises(OSError):
        scan('wlan0')
