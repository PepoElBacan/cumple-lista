"""Base de datos falsa en memoria con la misma interfaz mínima que supabase-py.
Solo para probar la app sin Supabase (CUMPLE_DEMO=1). No guarda nada en disco."""
import itertools

_ids = itertools.count(1)
_STORE = {"items": [], "contributions": [], "settings": []}


class _Result:
    def __init__(self, data):
        self.data = data


class _Query:
    def __init__(self, name):
        self.name, self.op, self.payload, self.filters, self.orders, self.conflict = name, "select", None, [], [], None

    def select(self, *_):
        self.op = "select"
        return self

    def insert(self, row):
        self.op, self.payload = "insert", row
        return self

    def upsert(self, row, on_conflict=None):
        self.op, self.payload, self.conflict = "upsert", row, on_conflict
        return self

    def update(self, row):
        self.op, self.payload = "update", row
        return self

    def delete(self):
        self.op = "delete"
        return self

    def eq(self, k, v):
        self.filters.append((k, v))
        return self

    def order(self, k, desc=False):
        self.orders.append(k)
        return self

    def _match(self, row):
        return all(row.get(k) == v for k, v in self.filters)

    def _put(self, row):
        rows = _STORE[self.name]
        if self.op == "upsert" and self.conflict:
            cols = [c.strip() for c in self.conflict.split(",")]
            for existing in rows:
                if all(existing.get(c) == row.get(c) for c in cols):
                    existing.update(row)
                    return
        new = dict(row)
        if self.name != "settings":
            new.setdefault("id", next(_ids))
        rows.append(new)

    def execute(self):
        rows = _STORE[self.name]
        if self.op == "select":
            out = [dict(r) for r in rows if self._match(r)]
            for k in reversed(self.orders):
                out.sort(key=lambda r: r.get(k))
            return _Result(out)
        if self.op in ("insert", "upsert"):
            for row in (self.payload if isinstance(self.payload, list) else [self.payload]):
                self._put(row)
            return _Result([])
        if self.op == "update":
            for r in rows:
                if self._match(r):
                    r.update(self.payload)
            return _Result([])
        if self.op == "delete":
            _STORE[self.name] = [r for r in rows if not self._match(r)]
            if self.name == "items":  # on delete cascade
                ids = {r["id"] for r in _STORE["items"]}
                _STORE["contributions"] = [c for c in _STORE["contributions"] if c["item_id"] in ids]
            return _Result([])
        raise ValueError(self.op)


class DemoClient:
    def __init__(self):
        if not _STORE["items"]:
            for i, (n, e, u, q) in enumerate([("Pan de completo", "🥖", "unidades", 180), ("Vienesas", "🌭", "unidades", 180),
                                              ("Tomate", "🍅", "kg", 6), ("Palta", "🥑", "unidades", 40),
                                              ("Bebidas", "🥤", "L", 60)]):
                _STORE["items"].append({"id": next(_ids), "name": n, "emoji": e, "unit": u, "needed": q, "sort": (i + 1) * 10})
            _STORE["settings"] += [{"key": "title", "value": "Mi cumpleaños"}, {"key": "emoji", "value": "🎉"},
                                   {"key": "details", "value": "Anota qué vas a llevar y mira qué falta."}]

    def table(self, name):
        return _Query(name)
