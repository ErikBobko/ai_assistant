from fastapi import APIRouter
from app.models.memory import MemoryExtractionRequest
from app.clients.ai_client import extract_memories
from app.models.memory import MemoryProposal
from app.services.memory_service import process_memory

router = APIRouter(prefix="/memory", tags=["memory"])

# Získa od AI návrhy informácií na zapamätanie.
@router.post("/extract")
def extract_memory_proposals(request: MemoryExtractionRequest):
    extracted_memories = extract_memories(request.message)
    return extracted_memories


