class LookupGenerator:
    def __init__(self, lookup_expr: str) -> None:
        self.lookup_expr = lookup_expr

    def generate_lookup(self, attribute: str) -> str:
        return "__".join((attribute, self.lookup_expr))
