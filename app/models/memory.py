from pydantic import BaseModel,Field,ConfigDict

# Reprezentuje jednu informáciu, ktorú si ORION môže zapamätať.
class MemoryProposal(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    key:  str = Field(min_length=1,max_length=100)
    value: str = Field(min_length=1,max_length=500)

# Model pre správu, z ktorej AI navrhne informácie na zapamätanie.
class MemoryExtractionRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    message: str = Field(min_length=1, max_length=2000)