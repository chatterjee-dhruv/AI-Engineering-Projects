from dotenv import load_dotenv
from langgraph.graph import StateGraph,START,END
from typing import TypedDict


load_dotenv()

class BMIState(TypedDict):
    h: float
    w: float
    bmi: float
    category: str
    food_suggestions: str

graph = StateGraph(BMIState)

def calculate_bmi(state: BMIState):
    h = state["h"]
    w = state["w"]
    bmi = round(w / (h * h), 2)
    return {"bmi": bmi}

def label_bmi(state: BMIState):
    bmi = state["bmi"]
    if bmi < 18.5:
        category = "Underweight"        
    elif 18.5 <= bmi < 24.9:
        category = "Normal weight"        
    elif 25 <= bmi < 29.9:
        category = "Overweight"        
    else:
        category = "Obesity"
        
    
    return {"category": category}

graph.add_node("bmi", calculate_bmi)
graph.add_node("label_bmi", label_bmi)
graph.add_edge(START, "bmi")
graph.add_edge("bmi", "label_bmi")
graph.add_edge("label_bmi", END)


agent = graph.compile()

agent.get_graph().draw_png("bmi_graph.png")

result = agent.invoke({"h": 1.75, "w": 70})
print(result)
