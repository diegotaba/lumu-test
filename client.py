
import asyncio
import aiohttp
import time
from typing import Dict, Tuple, Set

PUZZLE_URL = "http://localhost:8000/fragment?id={}"  # URL del servidor de fragmentos
MAX_PIECES = 20  # Límite superior estimado del tamaño del puzzle
INIT_BATCH_FACTOR = 5  # Multiplicador para el lote inicial de IDs
EXTRA_ROUNDS = 3       # Número de rondas extra de búsqueda
EXTRA_BATCH_FACTOR = 5 # Multiplicador para el lote extra de IDs

async def fetch_fragment(session: aiohttp.ClientSession, id: int) -> Tuple[int, str]:
    """
    Solicita un fragmento al servidor usando el ID dado.
    Args:
        session: Sesión HTTP reutilizable.
        id: Identificador para la petición.
    Returns:
        Una tupla (índice, texto) del fragmento recibido.
    """
    async with session.get(PUZZLE_URL.format(id)) as resp:
        data = await resp.json()
        return data['index'], data['text']

def assemble_puzzle(fragments: Dict[int, str]) -> str:
    """
    Ensambla el puzzle ordenando los fragmentos por su índice.
    Args:
        fragments: Diccionario de fragmentos {índice: texto}.
    Returns:
        El mensaje completo ensamblado.
    """
    return ''.join(fragments[i] for i in sorted(fragments))

def generate_id_batches(start: int, batch_size: int, rounds: int) -> list[list[int]]:
    """
    Genera lotes de IDs para las rondas de búsqueda.
    Args:
        start: ID inicial.
        batch_size: Tamaño de cada lote.
        rounds: Número de rondas.
    Returns:
        Lista de lotes de IDs.
    """
    return [list(range(start + i * batch_size, start + (i + 1) * batch_size)) for i in range(rounds)]

async def fetch_fragments_batch(session: aiohttp.ClientSession, ids: list[int]) -> Dict[int, str]:
    """
    Solicita en paralelo los fragmentos para un lote de IDs.
    Args:
        session: Sesión HTTP reutilizable.
        ids: Lista de IDs a solicitar.
    Returns:
        Diccionario {índice: texto} de fragmentos recibidos.
    """
    tasks = [fetch_fragment(session, i) for i in ids]
    results = await asyncio.gather(*tasks)
    return {idx: text for idx, text in results}

async def collect_fragments(session: aiohttp.ClientSession) -> Dict[int, str]:
    """
    Recolecta todos los fragmentos posibles del puzzle usando lotes iniciales y rondas extra en paralelo.
    Args:
        session: Sesión HTTP reutilizable.
    Returns:
        Diccionario de fragmentos {índice: texto}.
    """
    fragments: Dict[int, str] = {}
    # Lote inicial
    init_ids = list(range(1, MAX_PIECES * INIT_BATCH_FACTOR + 1))
    print(f"Solicitando lote inicial de IDs: {init_ids}")
    batch_fragments = await fetch_fragments_batch(session, init_ids)
    for idx, text in batch_fragments.items():
        fragments[idx] = text
        print(f"Fragmento recibido {idx}: '{text}'")
    # Rondas extra
    next_id = max(init_ids) + 1
    extra_batches = generate_id_batches(next_id, MAX_PIECES * EXTRA_BATCH_FACTOR, EXTRA_ROUNDS)
    for extra_ids in extra_batches:
        extra_fragments = await fetch_fragments_batch(session, extra_ids)
        nuevos = 0
        for idx, text in extra_fragments.items():
            if idx not in fragments:
                fragments[idx] = text
                print(f" Nuevo fragmento recibido {idx}: '{text}'")
                nuevos += 1
        if nuevos == 0:
            break
    return fragments

async def main():
    """
    Función principal: recolecta fragmentos, ensambla el puzzle y muestra el resultado y el tiempo de ejecución.
    """
    start_time = time.time()
    async with aiohttp.ClientSession() as session:
        fragments = await collect_fragments(session)
    puzzle = assemble_puzzle(fragments)
    print("\nPuzzle completo:", puzzle)
    elapsed = time.time() - start_time
    print(f"Completado en {elapsed:.3f} segundos")

if __name__ == "__main__":
    asyncio.run(main())
