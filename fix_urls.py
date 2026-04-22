import os

archivos = ['templates/perfil/ver_perfil_cuantico.html', 'templates/perfil/editar_perfil.html']

for archivo in archivos:
    print(f'Procesando {archivo}...')
    if os.path.exists(archivo):
        with open(archivo, 'r', encoding='utf-8') as f:
            contenido = f.read()
        
        # Cambiar url_for('usuario.') por url_for('main_bp.')
        contenido = contenido.replace("url_for('usuario.personalizar_avatar_cuantico')", "url_for('main_bp.personalizar_avatar')")
        contenido = contenido.replace('url_for("usuario.personalizar_avatar_cuantico")', 'url_for("main_bp.personalizar_avatar")')
        
        with open(archivo, 'w', encoding='utf-8') as f:
            f.write(contenido)
        print(f'✓ {archivo} modificado')
    else:
        print(f'✗ {archivo} no encontrado')