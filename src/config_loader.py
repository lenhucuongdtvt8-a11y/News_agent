import os
import yaml
from dotenv import load_dotenv

class ConfigLoader:
    def __init__(self, config_path="config/config.yml", env_path="config/.env"):
        self.config_path = config_path
        self.env_path = env_path
        self.config = self._load_yaml()
        self._load_env()
        
    def _load_yaml(self):
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"Config file not found at {self.config_path}")
        with open(self.config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
            
    def _load_env(self):
        if os.path.exists(self.env_path):
            load_dotenv(self.env_path)
        else:
            print(f"Warning: .env file not found at {self.env_path}. Ensure environment variables are set.")
            
    def get(self, key_path, default=None):
        """Get a value from the config using a dot-separated path (e.g., 'llm.model')"""
        keys = key_path.split('.')
        value = self.config
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
            
    def get_env(self, key, default=None):
        return os.getenv(key, default)

# Singleton instance
config = ConfigLoader()
