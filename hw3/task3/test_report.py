import importlib
import sys
import tempfile
import os


module_name = sys.argv[1] if len(sys.argv) > 1 else 'report_fixed'
module = importlib.import_module(module_name)

DATA = 'anna,100\nbob,50\n\nanna,700\nkate,300\nbob,30\n'

def _write(tmp_path):
    with open(tmp_path, 'w', encoding='utf-8') as f:
        f.write(DATA)
    return tmp_path

def test_1_read_orders_after_context():
    with tempfile.TemporaryDirectory() as d:
        p = _write(os.path.join(d, 'orders.txt'))
        rows = list(module.read_orders(p))
        assert rows == [['anna', '100'], ['bob', '50'], ['anna', '700'], ['kate', '300'], ['bob', '30']]

def test_2_totals_by_user_unsorted():
    orders = [['anna', '100'], ['bob', '50'], ['anna', '700'], ['kate', '300'], ['bob', '30']]
    totals = module.totals_by_user(iter(orders))
    assert totals == {'anna': 800.0, 'bob': 80.0, 'kate': 300.0}

def test_3_has_large_orders_false():
    orders = [['anna', '100'], ['bob', '50']]
    assert module.has_large_orders(iter(orders), 1000) is False

def test_4_vip_over_limit_short_limits():
    totals = {'anna': 800.0, 'bob': 80.0, 'kate': 300.0}
    res = module.vip_over_limit(totals, ['anna', 'bob', 'kate'], [500, 10])
    assert res == ['anna', 'bob']

def test_5_last_orders_streaming():
    import tracemalloc
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'big.txt')
        with open(p, 'w', encoding='utf-8') as f:
            for i in range(200_000):
                f.write(f'u{i % 100},{i}\n')
        size_mb = os.path.getsize(p) / 1024 / 1024
        tracemalloc.start()
        last = module.last_orders(p, 3)
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        assert last == [f'u{199_997 % 100},199997', f'u{199_998 % 100},199998', f'u{199_999 % 100},199999']
        assert peak / 1024 / 1024 < size_mb / 10

def test_6_build_report_orders_not_exhausted():
    with tempfile.TemporaryDirectory() as d:
        p = _write(os.path.join(d, 'orders.txt'))
        rep = module.build_report(p, ['anna', 'bob', 'kate'], [500, 10])
        assert rep['orders'] == 5
        assert rep['totals'] == {'anna': 800.0, 'bob': 80.0, 'kate': 300.0}
        assert rep['has_large'] is False
        assert rep['vip_over_limit'] == ['anna', 'bob']
        assert rep['last'] == ['anna,700', 'kate,300', 'bob,30']

if __name__ == '__main__':
    print(f"=== Тестируем {module_name} ===")
    tests = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
    failed = 0
    for t in tests:
        try:
            t()
            print(f'  OK   {t.__name__}')
        except Exception as e:
            failed += 1
            print(f'  FAIL {t.__name__}: {type(e).__name__}: {e}')
    print(f'\n{len(tests) - failed}/{len(tests)} passed')
