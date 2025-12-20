import os
import json
from pathlib import Path


class TemplateManager:
    """Manages video metadata templates stored in templates.json"""
    
    TEMPLATES_FILE = "templates.json"
    
    def __init__(self):
        """Initialize the TemplateManager"""
        self.templates_path = Path(self.TEMPLATES_FILE)
        self.load_templates()
    
    def load_templates(self) -> dict:
        """Load all templates from templates.json
        
        Returns:
            dict: Dictionary of templates, or empty dict if file doesn't exist
        """
        if self.templates_path.exists():
            try:
                with open(self.templates_path, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}
    
    def save_template(self, name: str, data: dict) -> bool:
        """Save or overwrite a template
        
        Args:
            name (str): Template name
            data (dict): Template data with keys: description, tags, visibility, playlist
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            templates = self.load_templates()
            templates[name] = {
                "description": data.get("description", ""),
                "tags": data.get("tags", []),
                "visibility": data.get("visibility", "private"),
                "playlist": data.get("playlist", "")
            }
            
            with open(self.templates_path, 'w') as f:
                json.dump(templates, f, indent=4)
            
            return True
        except Exception as e:
            print(f"Error saving template: {e}")
            return False
    
    def delete_template(self, name: str) -> bool:
        """Delete a template by name
        
        Args:
            name (str): Template name to delete
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            templates = self.load_templates()
            if name in templates:
                del templates[name]
                
                with open(self.templates_path, 'w') as f:
                    json.dump(templates, f, indent=4)
                
                return True
            return False
        except Exception as e:
            print(f"Error deleting template: {e}")
            return False
    
    def get_template_names(self) -> list:
        """Get list of all template names
        
        Returns:
            list: List of template names
        """
        return list(self.load_templates().keys())
    
    def get_template(self, name: str) -> dict:
        """Get a specific template by name
        
        Args:
            name (str): Template name
        
        Returns:
            dict: Template data or empty dict if not found
        """
        templates = self.load_templates()
        return templates.get(name, {})
