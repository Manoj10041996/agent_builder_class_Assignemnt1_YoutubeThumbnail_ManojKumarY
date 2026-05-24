from pydantic import BaseModel,Field
from typing import Annotated
import operator

class ThumbnailState(BaseModel):
    #for tavily search
    video_topic: str =""
    search_summary: str= ""

    #for prompts
    image_prompt: str=""

    # for generator
    image_path: str=""
    iteration : int=0
    max_iterations:int=3

    #for critic, conditional edge
    rating : int=0
    target_rating:int=9
    critique : str=""
    history: Annotated[list,operator.add]=[]

    # for saving image
    final_image_path:str=""
    doc_path:str=""

class Critique(BaseModel):
    rating: int = Field(description="Score from 1 to 10 rating the thumbnail quality")
    critique:str= Field(description="Specific actionable improvements for the thumbnail")
    


