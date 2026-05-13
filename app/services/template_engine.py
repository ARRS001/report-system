import os
from app.config import TEMPLATE_DIR


class TemplateEngine:
    """Manage report templates."""

    @staticmethod
    def list_templates():
        templates = []
        for f in os.listdir(TEMPLATE_DIR):
            if f.endswith('.xlsx'):
                templates.append({
                    "name": f.replace('.xlsx', ''),
                    "path": os.path.join(TEMPLATE_DIR, f),
                })
        return templates

    @staticmethod
    def get_default_template(product_category: str = None):
        templates = TemplateEngine.list_templates()
        if not templates:
            raise FileNotFoundError("没有可用的模板")
        for t in templates:
            if product_category and product_category in t["name"]:
                return t["path"]
        return templates[0]["path"]
