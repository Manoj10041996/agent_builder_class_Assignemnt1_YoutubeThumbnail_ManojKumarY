from langgraph.graph import StateGraph, START,END
from state import ThumbnailState
from nodes import web_search,prompt_writer, image_generator, critic, saver, should_continue

def build_graph():
    graph=StateGraph(ThumbnailState)
    
    #Add Nodes
    graph.add_node("web_search",web_search)
    graph.add_node("prompt_writer",prompt_writer)
    graph.add_node("image_generator",image_generator)
    graph.add_node("critic",critic)
    graph.add_node("saver",saver)

    #Add Edges
    graph.add_edge(START,"web_search")
    graph.add_edge("web_search","prompt_writer")
    graph.add_edge("prompt_writer","image_generator")
    graph.add_edge("image_generator","critic")
    

    # Add conditional edges
    graph.add_conditional_edges( 
        "critic",
        should_continue,
        ["prompt_writer","saver"]
    )
    graph.add_edge("saver",END)
    
    return graph.compile()