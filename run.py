#!/usr/bin/env python3
"""
Punto de entrada - Neon Tech PostgreSQL
"""

import os
from api import create_app, socketio

app = create_app()

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    print(f"🚀 Servidor iniciado en http://localhost:{port}")
    socketio.run(app, host='0.0.0.0', port=port, debug=True)
