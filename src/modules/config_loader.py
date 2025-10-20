import logging
import os
import re
import sys

import yaml

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(module)s - %(message)s')


class ConfigLoader:
    """
    A utility class to load configurations from YAML files,
    with support for environment variable substitution.
    """

    @staticmethod
    def _recursive_replace_env_vars(item):
        """
        Recursively traverses a data structure (dict or list) and replaces
        string placeholders like ${VAR_NAME} with environment variable values.
        """
        if isinstance(item, dict):
            return {k: ConfigLoader._recursive_replace_env_vars(v) for k, v in item.items()}
        elif isinstance(item, list):
            return [ConfigLoader._recursive_replace_env_vars(i) for i in item]
        elif isinstance(item, str):
            # Regex to find ${VAR_NAME}
            match = re.fullmatch(r"\$\{(.+)\}", item)
            if match:
                var_name = match.group(1)
                var_value = os.getenv(var_name)
                if var_value is None:
                    # Behavior for unset environment variables:
                    logging.warning(
                        f"Environment variable '{var_name}' not set. Placeholder will be replaced with None.")
                    return None
                return var_value
        return item

    @staticmethod
    def get_src_path():
        parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__),  '..'))

        if parent_dir not in sys.path:
            sys.path.insert(0, parent_dir)
        return parent_dir


    @staticmethod
    def load_config() -> dict:
        """
        Loads a configuration from a YAML file specified by path.
        It replaces all placeholders like ${VAR_NAME} with their
        corresponding environment variable values throughout the loaded structure.

        Returns:
            dict: A dictionary containing the configuration with environment
                  variables substituted.

        Raises:
            FileNotFoundError: If the configuration file is not found.
            yaml.YAMLError: If there's an error parsing the YAML file.
            Exception: For other potential errors during loading.
        """
        try:
            src_path = ConfigLoader.get_src_path()
            env = os.getenv("ENV", "local")  # Default to 'local' if ENV is not set
            path = os.path.join(src_path, f"config/{env}_config.yaml")
            with open(path, 'r') as file:
                raw_config = yaml.safe_load(file)

            if raw_config is None:  # Handles empty YAML file case
                logging.warning(f"Configuration file '{path}' is empty or contains only null values.")
                return {}

            # Recursively replace environment variable placeholders
            processed_config = ConfigLoader._recursive_replace_env_vars(raw_config)


            return processed_config

        except FileNotFoundError:
            logging.error(f"Configuration file not found at path: {path}")
            raise
        except yaml.YAMLError as e:
            logging.error(f"Error parsing YAML file at '{path}': {e}")
            raise
        except Exception as e:
            logging.error(f"An unexpected error occurred while loading configuration from '{path}': {e}")
            raise