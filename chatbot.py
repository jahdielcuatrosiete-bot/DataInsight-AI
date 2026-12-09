"""Chatbot que solicita herramientas a Gemini y las ejecuta mediante MCP."""
import json
import os
import re

from mcp_bridge import call_mcp_tool


TOOL_DECLARATIONS = [
    {"type": "function", "name": "consultar_productos", "description": "Consulta productos y ventas del catálogo", "parameters": {"type": "object", "properties": {"limite": {"type": "integer"}}}},
    {"type": "function", "name": "obtener_stock_bajo", "description": "Lista productos con stock bajo", "parameters": {"type": "object", "properties": {"umbral": {"type": "integer"}}}},
    {"type": "function", "name": "buscar_producto", "description": "Busca productos por nombre", "parameters": {"type": "object", "properties": {"nombre": {"type": "string"}}, "required": ["nombre"]}},
    {"type": "function", "name": "calcular_ventas_totales", "description": "Suma los ingresos de todas las ventas", "parameters": {"type": "object", "properties": {}}},
    {"type": "function", "name": "obtener_estadisticas", "description": "Calcula estadísticas de ventas e inventario", "parameters": {"type": "object", "properties": {}}},
    {"type": "function", "name": "predecir_ventas", "description": "Estima ventas con regresión lineal", "parameters": {"type": "object", "properties": {"mes_num": {"type": "integer"}}}},
]


def answer_question(question: str, api_key: str) -> tuple[str, list[tuple[str, object]]]:
    """Usa Gemini si hay clave; en modo demo selecciona una herramienta por palabras clave."""
    calls: list[tuple[str, object]] = []
    if api_key.strip():
        from google import genai
        client = genai.Client(api_key=api_key.strip())
        model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
        interaction = client.interactions.create(model=model, input=question, tools=TOOL_DECLARATIONS)
        for _ in range(3):
            results = []
            for step in interaction.steps:
                if step.type == "function_call":
                    result = call_mcp_tool(step.name, dict(step.arguments or {}))
                    calls.append((step.name, result))
                    results.append({"type": "function_result", "name": step.name, "call_id": step.id,
                        "result": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]})
            if not results:
                return interaction.output_text or "No recibí una respuesta de Gemini.", calls
            interaction = client.interactions.create(model=model, input=results, tools=TOOL_DECLARATIONS,
                previous_interaction_id=interaction.id)
        return interaction.output_text or "Consulta completada.", calls

    normalized = question.lower()
    if any(word in normalized for word in ["poco stock", "stock bajo", "existencia baja", "agot"]):
        name, args = "obtener_stock_bajo", {"umbral": 10}
    elif any(word in normalized for word in ["buscar", "producto llamado", "nombre"]):
        found = re.search(r"(?:buscar|producto llamado|nombre)\s+(.+)", normalized)
        name, args = "buscar_producto", {"nombre": found.group(1).strip(" ?¿") if found else ""}
    elif any(word in normalized for word in ["total", "ingreso", "cuánto vend", "cuanto vend"]):
        name, args = "calcular_ventas_totales", {}
    elif any(word in normalized for word in ["predic", "estima", "próximo mes", "proximo mes"]):
        name, args = "predecir_ventas", {"mes_num": 13}
    elif any(word in normalized for word in ["estad", "resumen", "promedio"]):
        name, args = "obtener_estadisticas", {}
    else:
        name, args = "consultar_productos", {"limite": 20}
    result = call_mcp_tool(name, args)
    calls.append((name, result))
    return (f"**Herramienta MCP ejecutada:** `{name}`\n\n{json.dumps(result, ensure_ascii=False, indent=2)}"
            "\n\n_Modo demostración. Con una clave API de Gemini, el modelo entiende preguntas abiertas y elige la herramienta._"), calls
