from fastapi import FastAPI
from fastapi.responses import JSONResponse
import random
import asyncio

app = FastAPI()

# Fixed puzzle
PUZZLE = ["hello", " ", "world", "!", " This", " is", " a", " test", " for", " an", " interview", " ."]

def get_fragment_for_id(id: int):
	# Use seeded random so same ID always returns same fragment, but mapping is random
	rng = random.Random(id)
	index = rng.randint(0, len(PUZZLE) - 1)
	text = PUZZLE[index]
	return {"id": id, "index": index, "text": text}

@app.get("/fragment")
async def get_fragment(id: int):
	# Random delay between 100ms and 400ms
	delay = random.uniform(0.1, 0.4)
	await asyncio.sleep(delay)
	fragment = get_fragment_for_id(id)
	return JSONResponse(fragment)
