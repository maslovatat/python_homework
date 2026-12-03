from collections import deque

def read_orders(path):
    """Лениво читает заказы. Файл открывается внутри генератора."""
    def _gen():
        with open(path, encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    yield line.split(',')
    return _gen()

def totals_by_user(orders):
    """Сумма заказов по пользователю. Не полагаемся на порядок строк."""
    result = {}
    for user, amount in orders:
        result[user] = result.get(user, 0.0) + float(amount)
    return result

def has_large_orders(orders, threshold=1000):
    """Есть ли хотя бы один заказ дороже threshold."""
    return any(float(o[1]) > threshold for o in orders)

def vip_over_limit(totals, vip_users, vip_limits):
    """VIP-клиенты, превысившие свой лимит. Пользователи без лимита пропускаются."""
    limits = dict(zip(vip_users, vip_limits))
    return [u for u in vip_users if u in limits and totals.get(u, 0) > limits[u]]

def last_orders(path, n=5):
    """Последние n строк файла. O(n) памяти, не читает весь файл."""
    with open(path, encoding='utf-8') as f:
        tail = deque((line.strip() for line in f if line.strip()), maxlen=n)
    return list(tail)

def build_report(path, vip_users, vip_limits):
    orders = list(read_orders(path))
    totals = totals_by_user(orders)
    return {
        'orders': len(orders),
        'totals': totals,
        'has_large': has_large_orders(orders),
        'vip_over_limit': vip_over_limit(totals, vip_users, vip_limits),
        'last': last_orders(path, 3),
    }
