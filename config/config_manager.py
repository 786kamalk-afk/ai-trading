# config/config_manager.py
import yaml
from pathlib import Path
from typing import Dict, Any

class ConfigManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
            cls._instance._load_config()
        return cls._instance
    
    def _load_config(self):
        self.config_path = Path("config")
        self.config = {}
        
        config_files = [
            "trading_config.yaml",
            "ai_policies.yaml", 
            "broker_config.py",
            "settings.py"
        ]
        
        for file in config_files:
            path = self.config_path / file
            if path.exists():
                with open(path, 'r') as f:
                    if path.suffix == '.yaml':
                        self.config[file.split('.')[0]] = yaml.safe_load(f)
                    elif path.suffix == '.py':
                        # Import python config files
                        pass