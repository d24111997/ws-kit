STAGES = {"GĐ1": "gd1", "GĐ2": "gd2", "GĐ3": "gd3", "direct": "direct"}
DISPATCH_RE = re.compile(r"^d-([0-9]{2})-(gd1|gd2|gd3|direct)-([a-z0-9]{8})$")
ORDER_RE = re.compile(r"^order-([0-9]{2})-[a-z0-9-]+$")
gate_owner = ""
