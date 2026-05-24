from state import ThumbnailState,Critique
from tavily import TavilyClient
from pydantic import BaseModel, Field
from prompts import PROMPT_WRITER_SYSTEM,CRITIC_SYSTEM
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage

from openai import OpenAI
from pathlib import Path
import requests
import base64
import shutil
from PIL import Image
import requests
import os
from dotenv import load_dotenv
load_dotenv()


def web_search(state:ThumbnailState)->ThumbnailState:
    client = TavilyClient(os.getenv("TAVILY_API_KEY"))
    result = client.search(
        query=state.video_topic,
        search_depth="advanced"
    )
    search_summary=result["results"][0]["content"]
    return {"search_summary": search_summary}

def prompt_writer(state:ThumbnailState)->ThumbnailState:

    llm =ChatOpenAI(model="gpt-4o", temperature=0.7)
    prompt=ChatPromptTemplate.from_messages([
        ("system", PROMPT_WRITER_SYSTEM),
        ("human","""
        Video Topic: {video_topic}
        Search Summary:{search_summary}
        Previous Critique:{critique}
        """)
    ])

    chain=prompt | llm
    result=chain.invoke({
        "video_topic":state.video_topic,
        "search_summary":state.search_summary,
        "critique":state.critique
    })
    return {"image_prompt":result.content}


def image_generator(state:ThumbnailState)->ThumbnailState :
    client=OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    image_dir_name="outputs"
    image_dir=os.path.join(os.curdir,image_dir_name)
    if not os.path.isdir(image_dir):
        os.mkdir(image_dir)
    
    generation_response=client.images.generate(
        #model="dall-e-3",
        model="gpt-image-1",
        prompt=state.image_prompt,
        n=1,
        #size="1792x1024",
        size="1536x1024",
        )
    generated_image_name=f"iter_{state.iteration+1}.png"
    generated_image_filepath=os.path.join(image_dir,generated_image_name)
    #generated_image_url=generation_response.data[0].url
    #generated_image=requests.get(generated_image_url).content
    generated_image=base64.b64decode(generation_response.data[0].b64_json)
    with open(generated_image_filepath,"wb") as f:
        f.write(generated_image)
        
    return{
        "image_path":generated_image_filepath,
        "iteration":state.iteration+1
    }

def critic(state:ThumbnailState)->dict:
    img_bs64=base64.b64encode(Path(state.image_path).read_bytes()).decode()
    llm=ChatOpenAI(model="gpt-4o").with_structured_output(Critique)
    message=HumanMessage(content=[
        {"type":"text","text":CRITIC_SYSTEM},
        {"type":"image_url","image_url":{"url": f"data:image/png;base64,{img_bs64}"}}
    ])
    result=llm.invoke([message])
    history_entry={
        "iteration":state.iteration,
        "image_path":state.image_path,
        "image_prompt":state.image_prompt,
        "rating":result.rating,
        "critique":result.critique

    }
    return{
        "rating":result.rating,
        "critique":result.critique,
        "history":[history_entry]
    }

def should_continue(state:ThumbnailState)->str:
    if state.rating >= state.target_rating or state.iteration >=state.max_iterations:
        return "saver"    
    return "prompt_writer"



def saver(state:ThumbnailState) -> dict:
    best=max(state.history, key=lambda x:x["rating"])
    output_dir=Path("outputs")
    final_path=output_dir/"final.png"
    shutil.copy(best["image_path"],final_path)
    #Md file
    report_path= output_dir/ "report.md"
    with open(report_path,"w") as f:
        f.write(f"# Thumbnail Report\n\n")
        f.write(f"**Topic:** {state.video_topic}\n\n")
        for entry in state.history:
            f.write(f"## Iteration {entry['iteration']}\n")
            f.write(f"**Rating:** {entry['rating']}\n")
            f.write(f"**Critique:** {entry['critique']}\n")
            f.write(f"**Prompt:** {entry['image_prompt']}\n\n")

    return {
    "final_image_path": str(final_path),
    "doc_path": str(report_path)
    }