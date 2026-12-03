from datetime import date, timedelta

class DateRange:
    __slots__ = ('_start', '_stop', '_step')

    def __init__(self, start, stop, step=1):
        if step <= 0:
            raise ValueError('step must be positive')
        self._start = start
        self._stop = stop
        self._step = step

    def __iter__(self):
        cur = self._start
        while cur < self._stop:
            yield cur
            cur += timedelta(days=self._step)

    def __len__(self):
        if self._start >= self._stop:
            return 0
        delta = (self._stop - self._start).days
        return (delta + self._step - 1) // self._step

    def __getitem__(self, idx):
        n = len(self)
        if isinstance(idx, slice):
            rng = range(n)[idx]
            if not rng:
                return DateRange(self._start, self._start)
            new_start = self._start + timedelta(days=rng.start * self._step)
            new_stop = self._start + timedelta(days=(rng.stop - 1) * self._step) + timedelta(days=1)
            return DateRange(new_start, new_stop, self._step * rng.step)
        
        if idx < 0:
            idx += n
        if idx < 0 or idx >= n:
            raise IndexError('DateRange index out of range')
        return self._start + timedelta(days=idx * self._step)

    def __contains__(self, d):
        if not isinstance(d, date):
            return False
        if d < self._start or d >= self._stop:
            return False
        return (d - self._start).days % self._step == 0

    def __reversed__(self):
        n = len(self)
        for i in range(n - 1, -1, -1):
            yield self._start + timedelta(days=i * self._step)

    def __eq__(self, other):
        if not isinstance(other, DateRange):
            return NotImplemented
        return (self._start, self._stop, self._step) == (other._start, other._stop, other._step)

    def __hash__(self):
        return hash((self._start, self._stop, self._step))

    def __repr__(self):
        return f'DateRange({self._start!r}, {self._stop!r}, {self._step})'

if __name__ == '__main__':
    r = DateRange(date(2026, 10, 1), date(2026, 10, 11), 3)
    assert list(r) == [date(2026, 10, 1), date(2026, 10, 4), date(2026, 10, 7), date(2026, 10, 10)]
    assert list(r) == list(r)
    assert sum(1 for a in r for b in r) == 16
    assert len(r) == 4
    assert len(DateRange(date(2026, 1, 1), date(2026, 1, 1))) == 0
    assert len(DateRange(date(2026, 1, 5), date(2026, 1, 1))) == 0
    assert r[0] == date(2026, 10, 1) and r[-1] == date(2026, 10, 10)
    try:
        r[4]
        assert False, 'ожидали IndexError'
    except IndexError:
        pass
    assert date(2026, 10, 7) in r
    assert date(2026, 10, 8) not in r and date(2026, 10, 13) not in r
    assert list(reversed(r))[0] == date(2026, 10, 10)
    assert repr(r) == 'DateRange(datetime.date(2026, 10, 1), datetime.date(2026, 10, 11), 3)'
    assert DateRange(date(2026, 1, 1), date(2026, 1, 3)) == DateRange(date(2026, 1, 1), date(2026, 1, 3))
    big = DateRange(date(1, 1, 1), date(9999, 12, 31))
    assert date(2026, 10, 17) in big and len(big) == 3652058

    s = r[1:3]
    assert isinstance(s, DateRange) and list(s) == [date(2026, 10, 4), date(2026, 10, 7)]
    assert list(r[::2]) == [date(2026, 10, 1), date(2026, 10, 7)]
    print('date_range: OK')
