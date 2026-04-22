import os
import re

print("🔧 CORRIGIENDO ver_perfil_cuantico.html...")

archivo = 'templates/perfil/ver_perfil_cuantico.html'
if not os.path.exists(archivo):
    print(f"❌ No existe: {archivo}")
    exit(1)

with open(archivo, 'r', encoding='utf-8') as f:
    contenido = f.read()

# 1. Corregir idioma
if '{{ usuario.idioma.upper() }}' in contenido:
    contenido = contenido.replace('{{ usuario.idioma.upper() }}', '{{ (usuario.idioma or "es").upper() }}')
    print("✅ idioma corregido")

# 2. Corregir fecha_nacimiento  
if '{{ usuario.fecha_nacimiento.strftime("%d/%m/%Y") }}' in contenido:
    contenido = contenido.replace(
        '{{ usuario.fecha_nacimiento.strftime("%d/%m/%Y") }}',
        '{{ usuario.fecha_nacimiento.strftime("%d/%m/%Y") if usuario.fecha_nacimiento else "No definida" }}'
    )
    print("✅ fecha_nacimiento corregido")

# 3. Corregir biografia
if '{{ usuario.biografia }}' in contenido:
    contenido = contenido.replace(
        '{{ usuario.biografia }}',
        '{{ usuario.biografia if usuario.biografia else "" }}'
    )
    print("✅ biografia corregido")

# 4. Corregir todos los avatar_data.*
contenido = re.sub(r'usuario\.avatar_data\.(\w+)', r'getattr(usuario.avatar_data, "\1", "")', contenido)
print("✅ avatar_data corregido")

# 5. Corregir tema_preferido
if '{{ usuario.tema_preferido|upper }}' in contenido:
    contenido = contenido.replace(
        '{{ usuario.tema_preferido|upper }}',
        '{{ (usuario.tema_preferido or "dark")|upper }}'
    )
    print("✅ tema_preferido corregido")

# 6. Corregir ultima_actualizacion
if '{{ usuario.ultima_actualizacion.strftime("%d/%m/%Y %H:%M") }}' in contenido:
    contenido = contenido.replace(
        '{{ usuario.ultima_actualizacion.strftime("%d/%m/%Y %H:%M") }}',
        '{{ usuario.ultima_actualizacion.strftime("%d/%m/%Y %H:%M") if hasattr(usuario, "ultima_actualizacion") and usuario.ultima_actualizacion else "" }}'
    )
    print("✅ ultima_actualizacion corregido")

# Guardar
with open(archivo, 'w', encoding='utf-8') as f:
    f.write(contenido)

print("🎉 ¡PLANTILLA CORREGIDA EXITOSAMENTE!")