"""
Configuration module for Japanese Analyzer
"""

from aqt import mw

# Default configuration
DEFAULT_CONFIG = {
    # Maximum depth for recursive deinflection
    "max_deinflect_depth": 10,
    # Maximum number of results to show in dialogs
    "max_results_display": 20,
    # Maximum number of transformations to show per result
    "max_transforms_per_result": 5,
    # Whether to show conditions in results
    "show_conditions": False,
    # Field to analyze (only 'Sentence' field will be analyzed)
    "target_field": "Sentence",
    # HTML tags to extract text from (in priority order). Empty list = use entire field.
    "extract_tags": ["b"],
    # Minimum length of text to analyze
    "min_text_length": 1,
    # Whether to show the analyzer in browser context menu
    "show_browser_context_menu": True,
    # Whether to show the analyzer in reviewer context menu
    "show_reviewer_context_menu": True,
    # Name of the field containing the dictionary-form expression (optional)
    "expression_field": "Expression",
}


class Config:
    """Configuration manager"""

    def __init__(self):
        self._config = DEFAULT_CONFIG.copy()
        self.load()

    def load(self):
        """Load configuration from Anki"""
        try:
            user_config = mw.addonManager.getConfig(__name__)
            if user_config:
                self._config.update(user_config)
        except:
            pass

    def get(self, key, default=None):
        """Get a configuration value"""
        return self._config.get(key, default)

    def set(self, key, value):
        """Set a configuration value"""
        self._config[key] = value

    def save(self):
        """Save configuration to Anki"""
        try:
            mw.addonManager.writeConfig(__name__, self._config)
        except:
            pass


# Global config instance
config = Config()
