import re
import json

data_text = """
1.  JEANS SKINNY
   └ Código: PROD-25429
   └ Descripción: SKINNI CON ROTULADOS EN VOLCILLOS TRACEROS 
TALLA 14 
MARCA GARAY 
   └ Categoría: Ropa
   └ Stock: 1 (Mín: 0) ✅
   └ Precio: $100.000 | Valor Stock:$ 100.000

2. 031005
   └ Código: PROD-000226
   └ Descripción: bodys fennyx 
   └ Categoría: Ropa
   └ Stock: 10 (Mín: 0) ✅
   └ Precio: $20.000 | Valor Stock:$ 200.000

3. ABRIGO PAÑO
   └ Código: 2222
   └ Descripción: T/M
   └ Categoría: Ropa
   └ Stock: 1 (Mín: 0) ✅
   └ Precio: $95.000 | Valor Stock:$ 95.000

4. BAGGY TORERO 
   └ Código: PROD-25436
   └ Descripción: TORERO MARCA GARAY 
TALLA 14
   └ Categoría: Ropa
   └ Stock: 2 (Mín: 0) ✅
   └ Precio: $110.000 | Valor Stock:$ 220.000

5. BLAZER CORTO
   └ Código: PROD-03934
   └ Descripción: ROJO XL
NEGRO XL
NEGRO L 
   └ Categoría: Ropa
   └ Stock: 3 (Mín: 0) ✅
   └ Precio: $60.000 | Valor Stock:$ 180.000

6. BLUE JEAN CABALLERO
   └ Código: PROD-03990
   └ Descripción: TALLA 30
COLOR NEGRO/AZUL OSCURO/AZUL CLARO
   └ Categoría: Ropa
   └ Stock: 3 (Mín: 0) ✅
   └ Precio: $100.000 | Valor Stock:$ 300.000

7. BLUE JEAN CABALLERO
   └ Código: PROD-03981
   └ Descripción: TALLA 32
COLOR NEGRO/ AZUL CLARO/ AZUL OSCURO
   └ Categoría: Ropa
   └ Stock: 3 (Mín: 0) ✅
   └ Precio: $100.000 | Valor Stock:$ 300.000

8. BLUE JEAN CABALLERO
   └ Código: PROD-03994
   └ Descripción: TALLA 34
COLOR NEGRO/AZUL CLARO/AZUL OSCURO
   └ Categoría: Ropa
   └ Stock: 3 (Mín: 0) ✅
   └ Precio: $100.000 | Valor Stock:$ 300.000

9. BLUE JEAN CABALLERO
   └ Código: PROD-03995
   └ Descripción: TALLA 36
2 AZUL CLARO/ 
1 AZUL OSCURO
   └ Categoría: Ropa
   └ Stock: 3 (Mín: 0) ✅
   └ Precio: $100.000 | Valor Stock:$ 300.000

10. BLUSA
   └ Código: PROD-03902
   └ Descripción: COLOR NEGRO CON MANGAS 3/4 CUELLO DE BANDEJA 
T/S
   └ Categoría: Ropa
   └ Stock: 1 (Mín: 0) ✅
   └ Precio: $30.000 | Valor Stock:$ 30.000

11. BLUSA
   └ Código: PROD-03907
   └ Descripción: BLANCA MANGA CORTA 
T/XS
   └ Categoría: Ropa
   └ Stock: 1 (Mín: 0) ✅
   └ Precio: $30.000 | Valor Stock:$ 30.000

12. BLUSA DAMA
   └ Código: PROD-1781
   └ Descripción: BEIGE
LAZOS DELANTEROS
TALLA L
   └ Categoría: Ropa
   └ Stock: 0 (Mín: 0) ⚠️ BAJO
   └ Precio: $90.000 | Valor Stock:$ 0

13. BLUSA DAMA
   └ Código: PROD-1825
   └ Descripción: SIN MANGAS
NEGRA Y BLANCA
TALLA S
   └ Categoría: Ropa
   └ Stock: 1 (Mín: 0) ✅
   └ Precio: $50.000 | Valor Stock:$ 50.000

14. BLUSA DAMA
   └ Código: PROD-03939
   └ Descripción: MANGA LARGA
SEDA 
TALLA S
BLANCA
   └ Categoría: Ropa
   └ Stock: 1 (Mín: 0) ✅
   └ Precio: $50.000 | Valor Stock:$ 50.000

15. BLUSA DAMA
   └ Código: PROD-03953
   └ Descripción: AZUL
MANGA LARGA 
TALLA S
   └ Categoría: Ropa
   └ Stock: 0 (Mín: 0) ⚠️ BAJO
   └ Precio: $30.000 | Valor Stock:$ 0

16. BLUSA DAMA
   └ Código: PROD-03955
   └ Descripción: BORDADA
AZUL CIELO
TALLA S
   └ Categoría: Ropa
   └ Stock: 1 (Mín: 0) ✅
   └ Precio: $30.000 | Valor Stock:$ 30.000

17. BLUSA DAMA
   └ Código: PROD-03958
   └ Descripción: SIN MANGAS
NARANJA BLANCO 
TALLA M
   └ Categoría: Ropa
"""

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
        # Remove $ and dots (assuming dots are thousands separators in input based on 100.000)
        # However, 20.000 is 20k.
        clean_price = price_part.replace('$', '').replace('.', '').replace(' ', '')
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

print(json.dumps(products, indent=4, ensure_ascii=False))