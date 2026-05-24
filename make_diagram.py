from graphs import build_graph

graph = build_graph()
img = graph.get_graph().draw_mermaid_png()

with open("graph.png", "wb") as f:
    f.write(img)

print("graph.png saved!")