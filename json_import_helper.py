import json

def import_products_from_json(json_file_path):
    """
    Import products from a JSON file
    Returns: (success_count, error_count, errors_list)
    """
    from database import add_product
    
    success_count = 0
    error_count = 0
    errors = []
    
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Validate that data is a list
        if not isinstance(data, list):
            return 0, 0, ["El archivo JSON debe contener una lista de productos"]
        
        for index, product in enumerate(data, 1):
            try:
                # Validate required fields
                required_fields = ['code', 'name', 'price', 'category', 'stock']
                missing_fields = [field for field in required_fields if field not in product]
                
                if missing_fields:
                    errors.append(f"Producto #{index}: Faltan campos requeridos: {', '.join(missing_fields)}")
                    error_count += 1
                    continue
                
                # Extract data with defaults
                code = str(product['code']).strip()
                name = str(product['name']).strip()
                price = float(product['price'])
                description = str(product.get('description', '')).strip()
                category = str(product['category']).strip()
                stock = int(product['stock'])
                active = bool(product.get('active', True))
                image_path = str(product.get('image_path', '')).strip()
                
                # Validate data
                if not code or not name:
                    errors.append(f"Producto #{index}: Código y nombre son obligatorios")
                    error_count += 1
                    continue
                
                if price < 0 or stock < 0:
                    errors.append(f"Producto #{index} ({name}): Precio y stock no pueden ser negativos")
                    error_count += 1
                    continue
                
                # Try to add product
                success, error_msg = add_product(code, name, price, description, category, stock, active, image_path)
                
                if success:
                    success_count += 1
                else:
                    errors.append(f"Producto #{index} ({name}): {error_msg}")
                    error_count += 1
                    
            except ValueError as e:
                errors.append(f"Producto #{index}: Error de formato - {str(e)}")
                error_count += 1
            except Exception as e:
                errors.append(f"Producto #{index}: Error inesperado - {str(e)}")
                error_count += 1
        
        return success_count, error_count, errors
        
    except FileNotFoundError:
        return 0, 0, ["Archivo no encontrado"]
    except json.JSONDecodeError as e:
        return 0, 0, [f"Error al leer JSON: {str(e)}"]
    except Exception as e:
        return 0, 0, [f"Error inesperado: {str(e)}"]
