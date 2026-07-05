from dataclasses import dataclass
from io import TextIOWrapper
import sys
import os
from pathlib import Path



APPNAME = "errydium"
CONFIG_FILE = "config.json"
HOME = Path.home() / f".{APPNAME}"

@dataclass
class Config:
    creds_filepath:str = str(HOME / "creds.toml")
    policies_regkey:str = r"Software\Errydium\Policies"
    default_manager:str = "telegram"
        

class ConfigManger:
    def __init__(self):
        self.config = Config()
    
    def set(self, key: str, value: str):
        if not hasattr(self.config, key):
            raise Exception(f"Config has no attribute '{key}'")
        setattr(self.config, key, value)
    
    def get(self, key: str):
        if not hasattr(self.config, key):
            raise Exception(f"Config has no attribute '{key}'")
        return getattr(self.config, key)
    
    def dump_pretty(self, f:TextIOWrapper = sys.stdout):
        for key, value in self.config.__dict__.items():
            f.write(f"{key}: {value}\n")

if __name__ == "__main__":
    config = ConfigManger()
    config.set("creds_filepath", "creds.toml")
    config.dump_pretty(sys.stdout)
