from typing import TypedDict, Any
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage
from prompts import (
    SYSTEM_DESIGN_PROMPT,
    COMPONENT_BREAKDOWN_PROMPT,
    DATA_FLOW_PROMPT,
    IMPROVEMENTS_PROMPT,
)

class AnalysisState(TypedDict):
    retriever: Any
    llm: Any
    file_tree: str
    system_design: str
    component_breakdown: str
    data_flow: str
    improvements: str
    current_step: str
    error: str

def _retrieve_context(retriever, query: str) -> str:
    docs = retriever.invoke(query)
    context_parts = []
    for doc in docs:
        source = doc.metadata.get("source", "unknown")
        context_parts.append(f"--- {source} ---\n{doc.page_content}\n")
    return "\n".join(context_parts)

def system_design_node(state: AnalysisState) -> dict:
    try:
        retriever = state["retriever"]
        llm = state["llm"]
        context = _retrieve_context(retriever, "main entry point architecture system design configuration setup initialization")
        prompt = SYSTEM_DESIGN_PROMPT.format(context=context, file_tree=state["file_tree"])
        response = llm.invoke([HumanMessage(content=prompt)])
        return {"system_design": response.content, "current_step": "system_design_complete"}
    except Exception as e:
        return {"error": f"System Design analysis failed: {str(e)}"}

def component_breakdown_node(state: AnalysisState) -> dict:
    try:
        if state.get("error"):
            return {}
        retriever = state["retriever"]
        llm = state["llm"]
        context = _retrieve_context(retriever, "class module component service handler controller model schema")
        prompt = COMPONENT_BREAKDOWN_PROMPT.format(context=context, file_tree=state["file_tree"], previous_analysis=state.get("system_design", "N/A"))
        response = llm.invoke([HumanMessage(content=prompt)])
        return {"component_breakdown": response.content, "current_step": "component_breakdown_complete"}
    except Exception as e:
        return {"error": f"Component Breakdown failed: {str(e)}"}

def data_flow_node(state: AnalysisState) -> dict:
    try:
        if state.get("error"):
            return {}
        retriever = state["retriever"]
        llm = state["llm"]
        context = _retrieve_context(retriever, "API endpoint route request response database query data transform pipeline")
        prompt = DATA_FLOW_PROMPT.format(context=context, file_tree=state["file_tree"], previous_analysis=f"{state.get('system_design', 'N/A')}\n\n{state.get('component_breakdown', 'N/A')}")
        response = llm.invoke([HumanMessage(content=prompt)])
        return {"data_flow": response.content, "current_step": "data_flow_complete"}
    except Exception as e:
        return {"error": f"Data Flow analysis failed: {str(e)}"}

def improvements_node(state: AnalysisState) -> dict:
    try:
        if state.get("error"):
            return {}
        retriever = state["retriever"]
        llm = state["llm"]
        context = _retrieve_context(retriever, "error handling security authentication testing configuration performance optimization")
        previous_parts: list[str] = [str(state.get("system_design", "")), str(state.get("component_breakdown", "")), str(state.get("data_flow", ""))]
        prompt = IMPROVEMENTS_PROMPT.format(context=context, file_tree=state["file_tree"], previous_analysis="\n\n".join(previous_parts))
        response = llm.invoke([HumanMessage(content=prompt)])
        return {"improvements": response.content, "current_step": "improvements_complete"}
    except Exception as e:
        return {"error": f"Improvements analysis failed: {str(e)}"}

def build_analysis_graph() -> StateGraph:
    workflow = StateGraph(AnalysisState)
    workflow.add_node("system_design", system_design_node)
    workflow.add_node("component_breakdown", component_breakdown_node)
    workflow.add_node("data_flow", data_flow_node)
    workflow.add_node("improvements", improvements_node)
    workflow.set_entry_point("system_design")
    workflow.add_edge("system_design", "component_breakdown")
    workflow.add_edge("component_breakdown", "data_flow")
    workflow.add_edge("data_flow", "improvements")
    workflow.add_edge("improvements", END)
    return workflow.compile()

def run_analysis_stream(retriever, llm, file_tree: str):
    graph = build_analysis_graph()
    initial_state = {
        "retriever": retriever, "llm": llm, "file_tree": file_tree,
        "system_design": "", "component_breakdown": "", "data_flow": "",
        "improvements": "", "current_step": "starting", "error": ""
    }
    for output in graph.stream(initial_state):
        yield output
