

import asyncio
import aiohttp
import time
import math
from typing import Dict, Tuple, Set


PUZZLE_URL = "http://localhost:8000/fragment?id={}"  # URL del servidor de fragmentos
# Parámetros heurísticos
MAX_PIECES = 40  # Cambia este valor si conoces el límite superior real
EXTRA_ROUNDS = 3

# Cálculo estadístico para el lote inicial y extra
def get_batch_sizes(n_pieces: int) -> Tuple[int, int]:
    """
    Calcula el tamaño óptimo de lote inicial y extra usando la heurística del problema del coleccionista de cupones.
    Args:
        n_pieces: Número estimado de piezas del puzzle.
    Returns:
        (init_batch_size, extra_batch_size)
    """
    gamma = 0.577
    init_batch_size = int(n_pieces * (math.log(n_pieces) + gamma + 1))
    extra_batch_size = max(n_pieces // 2, 1)
    return init_batch_size, extra_batch_size

INIT_BATCH_SIZE, EXTRA_BATCH_SIZE = get_batch_sizes(MAX_PIECES)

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
    if not fragments:
        return ''
    indices = sorted(fragments)
    # Validar que los índices sean consecutivos
    expected_indices = list(range(indices[0], indices[-1] + 1))
    missing = set(expected_indices) - set(indices)
    if missing:
        raise ValueError(f"Faltan los fragmentos con índices: {sorted(missing)}")
    return ''.join(fragments[i] for i in expected_indices)


def check_consecutive(indices: list[int]) -> bool:
    """
    Verifica si una lista de índices es consecutiva.
    Args:
        indices: Lista de índices.
    Returns:
        True si son consecutivos, False en caso contrario.
    """
    if not indices:
        return True
    sorted_indices = sorted(indices)
    return all(b == a + 1 for a, b in zip(sorted_indices, sorted_indices[1:]))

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
    init_ids = list(range(1, INIT_BATCH_SIZE + 1))
    print(f"Solicitando lote inicial de IDs: {init_ids}")
    batch_fragments = await fetch_fragments_batch(session, init_ids)
    for idx, text in batch_fragments.items():
        fragments[idx] = text
        # print(f"Fragmento recibido {idx}: '{text}'")  # Puedes descomentar para debug

    # Verificar si los índices son consecutivos
    indices = sorted(fragments)
    max_extra_total_rounds = 10
    extra_rounds_done = 0
    while not check_consecutive(indices) and extra_rounds_done < max_extra_total_rounds:
        missing_indices = set(range(indices[0], indices[-1] + 1)) - set(indices)
        print(f"Faltan fragmentos con índices: {sorted(missing_indices)}. Realizando ronda extra...")
        next_id = max(fragments.keys(), default=0) + 1
        extra_ids = list(range(next_id, next_id + EXTRA_BATCH_SIZE))
        extra_fragments = await fetch_fragments_batch(session, extra_ids)
        nuevos = 0
        for idx, text in extra_fragments.items():
            if idx not in fragments:
                fragments[idx] = text
                nuevos += 1
        indices = sorted(fragments)
        extra_rounds_done += 1
        if nuevos == 0:
            print("No se encontraron nuevos fragmentos en esta ronda.")
            break
    if check_consecutive(indices):
        print("Ya se tienen todos los fragmentos consecutivos.")
    else:
        print("No se lograron obtener todos los fragmentos tras varias rondas extra.")
    return fragments

async def main():
    """
    Función principal: recolecta fragmentos, ensambla el puzzle y muestra el resultado y el tiempo de ejecución.
    """
    start_time = time.time()
    async with aiohttp.ClientSession() as session:
        fragments = await collect_fragments(session)
    try:
        puzzle = assemble_puzzle(fragments)
        print("\nPuzzle completo:", puzzle)
    except ValueError as e:
        print(f"No se pudo ensamblar el puzzle: {e}")
    elapsed = time.time() - start_time
    print(f"Completado en {elapsed:.3f} segundos")

if __name__ == "__main__":
    asyncio.run(main())
