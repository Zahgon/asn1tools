"""Python 2 & 3 compatibility.

"""

import sys
from datetime import datetime
from datetime import timedelta
from datetime import tzinfo


if sys.version_info[0] > 2:
    from datetime import timezone

    UTC = timezone.utc

    def strptime(data, fmt):
        pass
else:
    class timezone(tzinfo):

        def __init__(self, offset):
            self._utcoffset = offset

        def utcoffset(self, dt):
            return self._utcoffset

        def tzname(self, dt):
            pass

        def dst(self, dt):
            pass

    UTC = timezone(timedelta(hours=0, minutes=0))

    def strptime(data, fmt):
        pass
