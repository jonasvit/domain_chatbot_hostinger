import json
import os

def load_config():
    # Robust config loading
    try:
        base_path = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        config_path = os.path.join(base_path, "config.json")
        with open(config_path, "r") as f:
            return json.load(f)
    except Exception:
        return {"supported_tlds": [".com"], "taken_domains": []}

class InternalTLDCheckTool:
    def __init__(self):
        config = load_config()
        self.supported = set(config.get("supported_tlds", []))

    def run(self, tld):
        tld = tld.lower().strip()
        is_supported = tld in self.supported
        return {"supported": is_supported}

class GlobalAvailabilityCheckTool:
    def __init__(self):
        config = load_config()
        self.taken = set(config.get("taken_domains", []))

    def run(self, domain):
        domain = domain.lower().strip()
        if domain in self.taken:
            return {"available": False}
        return {"available": True}
