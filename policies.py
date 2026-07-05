import sys
import winreg
import dataclasses
from dataclasses import dataclass
from io import TextIOWrapper
from ui import panic

@dataclass
class Policies:
    config_checksum: bool = False
    config_encryption: bool = False





class PoliciesManager:
    def __init__(self, regkey: str = r"Software\Errydium\Policies", reg_root: int = winreg.HKEY_CURRENT_USER):
        self.regkey = regkey
        self.policies: Policies = Policies()
        self.loaded: bool = False
        self.reg_root = reg_root

    def exists(self) -> bool:
        try:
            with winreg.OpenKey(self.reg_root, self.regkey, 0, winreg.KEY_READ) as key:
                return True
        except FileNotFoundError:
            return False

    def _load(self):
        try:
            with winreg.OpenKey(self.reg_root, self.regkey, 0, winreg.KEY_READ) as key:
                i = 0
                while True:
                    try:
                        name, value, value_type = winreg.EnumValue(key, i)
                    except OSError:
                        break
                    if not hasattr(self.policies, name):
                        panic(f"Registry has unexpected policy: {name}")
                    setattr(self.policies, name, bool(value))
                    i += 1
            self.loaded = True
        except OSError:
            self.loaded = False

    def load(self) -> bool:
        if not self.loaded:
            try:
                self._load()
            except FileNotFoundError:
                panic("Please set new policies first")
        return self.loaded
    
    def create(self):
        try:
            winreg.CreateKey(self.reg_root, self.regkey)
        except OSError:
            panic("Failed to create policies registry key")

    def edit(self, policy_id: str, policy_newval=False):
        if not hasattr(self.policies, policy_id):
            panic(f"Policy {policy_id} not found")
        setattr(self.policies, policy_id, policy_newval)
        self.sync()

    def disable(self, policy_id: str):
        self.edit(policy_id, False)

    def enable(self, policy_id: str):
        self.edit(policy_id, True)

    def view(self, policy_id: str):
        if not self.load():
            panic("Failed to load policies")
        if not hasattr(self.policies, policy_id):
            panic(f"Policy {policy_id} not found")
        return getattr(self.policies, policy_id)
    
    def is_disabled(self, policy_id: str):
        return not self.is_enabled(policy_id)
    
    def is_enabled(self, policy_id: str):
        return self.view(policy_id)

    def sync(self):
        if not self.exists():
            self.create()
        with winreg.OpenKey(self.reg_root, self.regkey, 0, winreg.KEY_WRITE) as key:
            for policy_id, policy_value in dataclasses.asdict(self.policies).items():
                winreg.SetValueEx(key, policy_id, 0, winreg.REG_DWORD, int(policy_value))
    def toggle(self, policy_id:str):
        if self.is_disabled(policy_id):self.enable(policy_id)
        else:self.disable(policy_id)

    def dump(self, f:TextIOWrapper=sys.stdout):
        for policy_id, policy_value in dataclasses.asdict(self.policies).items():
            f.write(f"{policy_id} -> {'enabled' if policy_value else 'disabled'}\n")
    
    def where(self, policy_id: str = None):
        reg_root =  (
            "HKCU" if self.reg_root == winreg.HKEY_CURRENT_USER else
            "HKLM" if self.reg_root == winreg.HKEY_LOCAL_MACHINE else
            "HKU"  if self.reg_root == winreg.HKEY_USERS else
            "HKCR" if self.reg_root == winreg.HKEY_CLASSES_ROOT else
            "HKPD" if self.reg_root == winreg.HKEY_PERFORMANCE_DATA else
            "HKCC" if self.reg_root == winreg.HKEY_CURRENT_CONFIG else
            "HKDD" if self.reg_root == winreg.HKEY_DYN_DATA else
            "UNKNOWN"
        )
        reg_tail = f"\\{policy_id}" if policy_id else ""
        return f"{reg_root}\\{self.regkey}{reg_tail}"



if __name__ == "__main__":
    policies_manager = PoliciesManager()
    if not policies_manager.exists():
        policies_manager.create()
    policies_manager.load()
    policies_manager.dump()
    policies_manager.toggle("config_checksum")
    policies_manager.disable("config_encryption")
    policies_manager.sync()
    policies_manager.load()
    policies_manager.dump()
    print(policies_manager.where())
