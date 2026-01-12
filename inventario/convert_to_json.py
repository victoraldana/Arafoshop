import re
import json

# Leer el archivo inventario.txt
with open('inventario.txt', 'r', encoding='utf-8') as f:
    data_text = f.read()

# Normalize parsing
products = []
lines = data_text.strip().split('\n')

current_product = {}
buffer_desc = []
capturing_desc = False

# Pattern to identify the start of a new product: "1. ", "10. "
item_start_pattern = re.compile(r'^\d+\.\s+(.*)')

for line in lines:
    line = line.strip()
    if not line:
        continue
    
    # Check for new item
    match = item_start_pattern.match(line)
    if match:
        # Save previous product if exists
        if current_product:
            if buffer_desc:
                current_product['description'] = " ".join(buffer_desc).strip()
            products.append(current_product)
        
        # Start new product
        current_product = {
            "code": "",
            "name": match.group(1).strip(),
            "price": 0.0,
            "description": "",
            "category": "",
            "stock": 0,
            "active": True,
            "image_path": ""
        }
        buffer_desc = []
        capturing_desc = False
        continue

    if '└ Código:' in line:
        current_product['code'] = line.split('Código:')[1].strip()
        capturing_desc = False
    elif '└ Descripción:' in line:
        desc_start = line.split('Descripción:')[1].strip()
        if desc_start:
            buffer_desc.append(desc_start)
        capturing_desc = True
    elif '└ Categoría:' in line:
        current_product['category'] = line.split('Categoría:')[1].strip()
        capturing_desc = False
    elif '└ Stock:' in line:
        # Extract number before parenthesis
        stock_part = line.split('Stock:')[1].strip()
        stock_match = re.search(r'(\d+)', stock_part)
        if stock_match:
            current_product['stock'] = int(stock_match.group(1))
        capturing_desc = False
    elif '└ Precio:' in line:
        # Extract price between $ and |
        price_part = line.split('Precio:')[1].split('|')[0].strip()
        # Remove $ and dots (assuming dots are thousands separators)
        clean_price = price_part.replace('$', '').replace('.', '').replace(' ', '').replace(',', '')
        try:
            current_product['price'] = float(clean_price)
        except:
            current_product['price'] = 0.0
        capturing_desc = False
    else:
        # Continuation of description or unhandled line
        if capturing_desc:
             # clean up special chars if any
            if not line.startswith('└'):
                buffer_desc.append(line)

# Append last product
if current_product:
    if buffer_desc:
        current_product['description'] = " ".join(buffer_desc).strip()
    products.append(current_product)

# Guardar en archivo JSON
with open('inventario.json', 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=4, ensure_ascii=False)

print(f"✅ Conversión completada!")
print(f"Total de productos: {len(products)}")
print(f"Archivo generado: inventario.json")
