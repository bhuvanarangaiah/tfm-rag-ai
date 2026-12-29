"""Muestra las respuestas guardadas: python src/bd/ver.py results/bd_real/respuestas_desarrollo.jsonl [--errores]"""
import json
import sys

for r in map(json.loads, open(sys.argv[1], encoding="utf-8")):
    if "--errores" in sys.argv and r["correcta"]:
        continue
    d = r["detalle"].get("salida", {})
    print(f"{r['id']} {r['sistema']:9} {'OK ' if r['correcta'] else 'MAL'} esperado={r['esperado']} obtenido={r['obtenido']} "
          f"{r['error'] or ''}\n    {str(d.get('consulta') or d.get('respuesta') or d.get('estado'))[:300]}")
