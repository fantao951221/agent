import ast
import re

content = open('references/echotik_sales_category.txt', encoding='utf-8').read()
matches = re.findall(r'LEVEL_\d+_CATEGORIES\s*=\s*(\[.*?\])', content, re.DOTALL)
all_cats = []
for m in matches:
    cats = ast.literal_eval(m)
    all_cats.extend(cats)

# Search for headphone/earphone
for c in all_cats:
    name = c.get('category_name', '')
    if 'head' in name.lower() or 'ear' in name.lower():
        print(name + ' | ID: ' + c['category_id'] + ' | Parent: ' + c['parent_id'])