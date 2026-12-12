"""get_iwconfig field handling, run against a faked kernel (see conftest)."""
from iwlib import get_iwconfig
from iwlib._iwlib import ffi, lib

ARPHRD_ETHER = 1


def set_mode(mode):
    def respond(wrq):
        wrq.u.mode = mode
    return respond


def set_ap_address(mac):
    def respond(wrq):
        # The kernel fills in the address family as well as the address.
        ffi.cast('unsigned short *', ffi.addressof(wrq.u.ap_addr))[0] = ARPHRD_ETHER
        ffi.memmove(wrq.u.ap_addr.sa_data, mac, len(mac))
    return respond


def test_ad_hoc_address_is_reported_as_cell(fake_iwlib):
    fake_iwlib.responses[lib.SIOCGIWMODE] = set_mode(lib.IW_MODE_ADHOC)
    fake_iwlib.responses[lib.SIOCGIWAP] = set_ap_address(b'\x02\x00\x00\x00\x00\x01')

    config = get_iwconfig('wlan0')

    assert config['Cell'] == b'02:00:00:00:00:01'
    assert 'Access Point' not in config
    assert config['Mode'] == b'Ad-Hoc'


def test_managed_address_starting_with_zeros_is_an_access_point(fake_iwlib):
    # Regression: the mode used to be read from the union straight after
    # SIOCGIWAP, where the address family and first two address bytes
    # (00:00) made it look like ad-hoc mode.
    fake_iwlib.responses[lib.SIOCGIWMODE] = set_mode(lib.IW_MODE_INFRA)
    fake_iwlib.responses[lib.SIOCGIWAP] = set_ap_address(b'\x00\x00\x11\x22\x33\x44')

    config = get_iwconfig('wlan0')

    assert config['Access Point'] == b'00:00:11:22:33:44'
    assert 'Cell' not in config
    assert config['Mode'] == b'Managed'


def test_bitrate_is_queried_once(fake_iwlib):
    def set_bitrate(wrq):
        wrq.u.bitrate.value = 54000000
    fake_iwlib.responses[lib.SIOCGIWRATE] = set_bitrate

    config = get_iwconfig('wlan0')

    assert config['BitRate'] == b'54 Mb/s'
    assert fake_iwlib.requests.count(lib.SIOCGIWRATE) == 1


def test_encryption_key_is_formatted(fake_iwlib):
    # Regression: iw_print_key was missing from the cffi declarations.
    def set_key(wrq):
        key = b'\x01\x02\x03\x04\x05'
        ffi.memmove(wrq.u.data.pointer, key, len(key))
        wrq.u.data.length = len(key)
        wrq.u.data.flags = 1  # key index 1, encryption enabled
    fake_iwlib.responses[lib.SIOCGIWENCODE] = set_key

    config = get_iwconfig('wlan0')

    assert config['Key'] == b'0102-0304-05'


def test_disabled_encryption_is_reported_as_off(fake_iwlib):
    def set_disabled(wrq):
        wrq.u.data.length = 0
        wrq.u.data.flags = lib.IW_ENCODE_DISABLED
    fake_iwlib.responses[lib.SIOCGIWENCODE] = set_disabled

    assert get_iwconfig('wlan0')['Key'] == b'off'


def test_nwid_is_omitted_when_driver_does_not_support_it(fake_iwlib):
    # Regression: the check was inverted, so NWID was filled in from
    # leftover data exactly when the driver didn't support it.
    assert 'NWID' not in get_iwconfig('wlan0')


def test_nwid_disabled_is_reported_as_auto(fake_iwlib):
    def set_nwid(wrq):
        wrq.u.nwid.disabled = 1
    fake_iwlib.responses[lib.SIOCGIWNWID] = set_nwid

    assert get_iwconfig('wlan0')['NWID'] == b'Auto'


def test_nwid_value_is_reported_in_hex(fake_iwlib):
    def set_nwid(wrq):
        wrq.u.nwid.disabled = 0
        wrq.u.nwid.value = 0x1a2b
    fake_iwlib.responses[lib.SIOCGIWNWID] = set_nwid

    assert get_iwconfig('wlan0')['NWID'] == b'1a2b'
