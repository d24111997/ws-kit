ORDER_RE = re.compile(r"^order-([0-9]{2})-[a-z0-9-]+$")
REF_RE = re.compile(r"^d-([0-9]{2})-(gd1|gd2|gd3|direct)-([a-z0-9]{8})$")
MAX_BYTES = 2 * 1024
STAGE_TOKENS = {"GĐ1": "gd1"}
