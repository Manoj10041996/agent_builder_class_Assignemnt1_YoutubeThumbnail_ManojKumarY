import sys
from graphs import build_graph
from state import ThumbnailState

def main():
    #topic
    video_topic=sys.argv[1]

    #Build graph
    graph=build_graph()

    #Initial state
    state=ThumbnailState(
        video_topic=video_topic,
        target_rating=8,
        max_iterations=3
    )

    #Run graph
    result=graph.invoke(state)
    print(f"Final image: {result['final_image_path']}")
    print(f"Report: {result['doc_path']}")

if __name__ == "__main__":
    main()