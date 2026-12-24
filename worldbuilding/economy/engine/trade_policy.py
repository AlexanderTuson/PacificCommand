"""Bilateral relations and directed commercial terms for Atlas scenarios."""

STANCES = {"neutral", "trade", "allied", "rival", "hostile", "war"}
ARMS = {"military", "tanks", "artillery", "ammunition", "small_arms"}
CONTROLLED = {*ARMS, "uranium"}


def cool(diplomacy, a, b, month):
    """Whether two nations are too cool for loans and investment."""
    return diplomacy.score(a, b, month) < getattr(diplomacy, "COOL", 0)


class Diplomacy:
    def __init__(self, realms, catalog, config, periods=12):
        self.realms = set(realms)
        self.commodities = set(catalog)
        self.relations = config.get("relations", [])
        self.policies = config.get("policies", [])
        self.periods = periods
        self.stage=config.get("stabilization_stage",0)
        for row in self.relations:
            if row.get("a") not in self.realms or row.get("b") not in self.realms or row["a"] == row["b"]:
                raise ValueError(f"Invalid relation pair: {row}")
            if row.get("stance") not in STANCES:
                raise ValueError(f"Unknown diplomatic stance: {row}")
            self._validate_dates(row)
        for row in self.policies:
            self._validate_dates(row)
            if any(key in row and row[key] not in self.realms for key in ("seller", "buyer")):
                raise ValueError(f"Unknown realm in policy: {row}")
            if set(row.get("commodities", [])) - self.commodities:
                raise ValueError(f"Unknown commodity in policy: {row}")
            if (any(row.get(key, 0) < 0 for key in ("tariff", "export_duty", "risk", "quota")) or
                    row.get("export_duty", 0) > 1 or row.get("risk", 0) > 1 or
                    not -.75 <= row.get("preference", 0) <= 2):
                raise ValueError(f"Invalid commercial terms: {row}")
        for row in (*config.get("disruptions", []), *config.get("zones", [])):
            self._validate_dates(row)
        self.months = {month: self._compile(month) for month in range(1, self.periods + 1)}
        self.scores = {month: {tuple(sorted((row["a"],row["b"]))):int(row.get("score",0)) for row in self.relations if self.applies(row,month)} for month in self.months}
        if any(not -10 <= v <= 10 for row in self.scores.values() for v in row.values()): raise ValueError("Score outside -10..10")
        self.monthly_terms = {month: [row for row in self.policies if self.applies(row, month)] for month in self.months}

    def applies(self, row, month):
        return row.get("first_month", 1) <= month <= row.get("last_month", self.periods)

    def _validate_dates(self, row):
        a, b = row.get("first_month", 1), row.get("last_month", self.periods)
        if not isinstance(a, int) or not isinstance(b, int) or not 1 <= a <= b <= self.periods:
            raise ValueError(f"Invalid policy dates: {row}")

    def _compile(self, month):
        matrix = {}
        for row in self.relations:
            if self.applies(row, month):
                matrix[tuple(sorted((row["a"], row["b"])))] = row["stance"]
        return matrix

    def stance(self, a, b, month):
        return "domestic" if a == b else self.months[month].get(tuple(sorted((a, b))), "neutral")

    def score(self,a,b,month):
        return self.scores[month].get(tuple(sorted((a,b))),0)

    felt = score      # how much of the score traders mind; relations.py changes this

    def terms(self, exporter, importer, commodity, month, profiles):
        stance = self.stance(exporter, importer, month)
        bias, risk, tariff = {"allied": (-.07, .008, .65), "trade": (-.035, .010, .78),
                              "rival": (.09, .022, 1.30), "hostile": (.18, .034, 1.60)}.get(stance, (0, .012, 1))
        score=self.felt(exporter,importer,month)
        strategic=commodity in ARMS or commodity in {"wheat","rice","fish","livestock","food","coal","oil","refined","gas","iron","steel","military","machinery","fertilizer"}
        bias += (-score*(.028 if strategic else .016)) if score>0 else -score*(.085 if strategic else .032)
        if self.stage>=5 and score<0 and commodity in {"wheat","rice","fish","livestock","food","flour","milled_rice","canned_fish","meat_dairy","coal","oil","refined","gas","fertilizer"}:
            # Civilian necessity remains commercially possible even in hostile peacetime relations.
            bias-=min(.30,-score*.035)
        tariff *= max(.45,1-score*.025); risk=max(.003,risk-score*.001)
        result = {"tariff": profiles[importer]["tariff_rate"] * tariff, "export_duty": profiles[exporter]["export_duty"],
                  "bias": bias, "risk": risk, "quota": float("inf"), "blocked": False,
                  "label": "Neutral opening terms" if stance == "neutral" else stance.capitalize() + " commercial terms"}
        for row in self.monthly_terms[month]:
            if (row.get("seller", exporter) != exporter or row.get("buyer", importer) != importer or
                    commodity not in row.get("commodities", [commodity])):
                continue
            for key in ("tariff", "export_duty", "risk", "quota"):
                if key in row:
                    result[key] = row[key]
            result["bias"] += row.get("preference", 0)
            result["blocked"] |= row.get("embargo", False) or row.get("license", "granted") == "withheld"
            result["label"] = row.get("name", "Scenario bilateral terms")
        if stance == "war":
            result.update(blocked=True, label="Trade suspended at war", reason="At war with supplier")
        elif stance in {"rival", "hostile"} and commodity in CONTROLLED:
            result.update(blocked=True, label="Controlled goods embargo", reason="Controlled goods embargo")
        elif result["blocked"]:
            result["reason"] = "Embargo or export license withheld"
        result["bias"] = min(2., max(-.75, result["bias"]))
        return result
