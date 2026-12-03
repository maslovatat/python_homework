import random, tracemalloc, heapq
from datetime import date, timedelta
from itertools import groupby
import types


def read_sales(path, errors=None):
    header = None
    with open(path, encoding='utf-8') as f:
        for lineno, raw in enumerate(f, start=1):
            line = raw.strip()
            if not line or line.startswith('#'):
                continue
            if header is None:
                header = line.split(',')
                continue
            parts = line.split(',')
            if len(parts) != 5:
                if errors is not None: errors.append((lineno, line))
                continue
            date_str, category, product, qty_s, price_s = parts
            try:
                qty, price = int(qty_s), float(price_s)
            except ValueError:
                if errors is not None: errors.append((lineno, line))
                continue
            yield {'date': date_str, 'category': category, 'product': product, 'qty': qty, 'price': price}

def daily_revenue(rows):
    for date_str, group in groupby(rows, key=lambda r: r['date']):
        yield date_str, round(sum(r['qty'] * r['price'] for r in group), 2)

def running_revenue(daily):
    acc = 0.0
    for d, rev in daily:
        acc += rev
        yield d, round(acc, 2)

def revenue_by_category(rows):
    totals = {}
    for r in rows:
        totals[r['category']] = totals.get(r['category'], 0.0) + r['qty'] * r['price']
    return {k: round(v, 2) for k, v in totals.items()}

def best_days(daily, n=3):
    return heapq.nlargest(n, daily, key=lambda p: p[1])


def make_big(path='sales_big.csv', days=365, rows_per_day=3000):
    random.seed(0)
    cats = {'books': ['Dune', 'Solaris'], 'food': ['tea', 'coffee'], 'toys': ['ball', 'lego']}
    start = date(2025, 1, 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write('date,category,product,qty,price\n')
        for d in range(days):
            day = (start + timedelta(days=d)).isoformat()
            for _ in range(rows_per_day):
                c = random.choice(list(cats))
                qty = random.randint(1, 5) if random.random() > 0.001 else 'oops'
                f.write(f'{day},{c},{random.choice(cats[c])},{qty},{random.randint(50, 900)}\n')

# тест памяти
if __name__ == '__main__':
    make_big('sales_big.csv')
    tracemalloc.start()
    top = best_days(daily_revenue(read_sales('sales_big.csv')), 3)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print('top-3:', top)
    print(f'пик памяти: {peak / 1024 / 1024:.3f} МБ')
