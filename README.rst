iwlib - interface with wireless tools in Linux
==============================================

iwlib is a package for interfacing with iwlib, providing an implementation to
the wireless tools in Linux.

While very incomplete at the moment, it aims to eventually become a complete
implementation, as features become necessary. If you find some functionality
missing, feel free to contribute to the project, or create an issue on the bug
tracker.

Currently it provides what I consider the bare minimum to become useful -
scanning, setting the ESSID of a device, and getting the current configuration
back from a device.

http://www.hpl.hp.com/personal/Jean_Tourrilhes/Linux/Tools.html

Installation
------------

Installation compiles a small extension, so it needs a C compiler, the Python
development headers and the wireless_tools development headers (``iwlib.h``).
The package names vary by distribution:

======================  ==========================================================
Distribution            Packages
======================  ==========================================================
Debian / Ubuntu         ``gcc python3-dev libiw-dev``
Arch Linux              ``gcc python wireless_tools``
Alpine Linux            ``gcc musl-dev python3-dev linux-headers wireless-tools-dev``
======================  ==========================================================

Fedora no longer packages wireless_tools, so iwlib cannot currently be built
there.

Then install iwlib with pip::

    $ pip install iwlib

Quick start
-----------

Find the name of your wireless interface (``wlan0`` is common, but newer
systems often use names like ``wlp3s0``)::

    $ ls /sys/class/net

Get its current configuration::

    >>> import iwlib
    >>> iwlib.get_iwconfig('wlan0')
    {'BitRate': b'72.2 Mb/s', 'ESSID': b'AP_SSID', 'Access Point': b'AP_MAC',
     'stats': {'quality': 45, 'noise': 0, 'updated': 75, 'level': 191},
     'Frequency': b'2.422 GHz', 'Mode': b'Managed'}

Scan for nearby access points. This returns a list with one dict per access
point, using the same keys as above. Triggering a new scan usually requires
root::

    >>> iwlib.scan('wlan0')

String values are returned as bytes; use ``.decode('utf-8')`` to turn them
into ``str``. If the interface doesn't exist or isn't a wireless device, an
``OSError`` is raised.

Change History
--------------
1.7.0 (4th December 2019)
    - Fix an attribute error in get_iwconfig
    - Removed Python 2 support

1.6.2 (30th April 2019)
    - Remove stub test build library from WIP testing code.

1.6 (22nd July 2018)
    - Added support for Python 3 (via migration to CFFI)

1.5 (1st October 2014)
    - Added support for Python 3

1.4 (12th June 2014)
    - Fixed incompatibility with wireless_tools version 30.pre9
    - Fixed build error that resulted in iwconfig and iwlist not being built.
    - Minor cleanups
    - Feels "snappier"

1.3.1 (2nd April 2013)
    - Fixed packaging issue involving missing header files.

1.3 (24th March 2013)
    - Added ``iwlib.utils module``. See documentation for details.
    - Added ``iwlib.iwlist module``. See documentation for details.
    - Added function ``set_essid``, to ``iwlib.iwconfig``.

1.2.1 (21st March 2013)
    - Initial release of code, as it was when I inherited it.
