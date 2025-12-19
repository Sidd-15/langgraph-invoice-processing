from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, Annotated
import operator
from nodes import *
import json

class InvoiceState(TypedDict):
    invoice_payload: dict
    raw_id: str
    parsed_invoice: dict
    vendor_profile: dict
    matched_pos: list
    match_score: float
    match_result: str
    review_checkpoint_id: str
    human_decision: str
    accounting_entries: list
    approval_status: str
    posted: bool
    final_payload: dict
    logs: Annotated[list, operator.add]

def should_checkpoint(state: InvoiceState) -> str:
    if state.get("match_result") == "FAILED":
        return "CHECKPOINT_HITL"
    return "RECONCILE"

def should_continue_after_hitl(state: InvoiceState) -> str:
    if state.get("human_decision") == "ACCEPT":
        return "RECONCILE"
    return "COMPLETE"

class InvoiceProcessingAgent:
    def __init__(self, workflow_config):
        self.config = workflow_config
        self.memory = MemorySaver()
        self.graph = self._build_graph()
        
    def _build_graph(self):
        workflow = StateGraph(InvoiceState)
        
        workflow.add_node("INTAKE", intake_node)
        workflow.add_node("UNDERSTAND", understand_node)
        workflow.add_node("PREPARE", prepare_node)
        workflow.add_node("RETRIEVE", retrieve_node)
        workflow.add_node("MATCH_TWO_WAY", match_two_way_node)
        workflow.add_node("CHECKPOINT_HITL", checkpoint_hitl_node)
        workflow.add_node("HITL_DECISION", hitl_decision_node)
        workflow.add_node("RECONCILE", reconcile_node)
        workflow.add_node("APPROVE", approve_node)
        workflow.add_node("POSTING", posting_node)
        workflow.add_node("NOTIFY", notify_node)
        workflow.add_node("COMPLETE", complete_node)
        
        workflow.set_entry_point("INTAKE")
        workflow.add_edge("INTAKE", "UNDERSTAND")
        workflow.add_edge("UNDERSTAND", "PREPARE")
        workflow.add_edge("PREPARE", "RETRIEVE")
        workflow.add_edge("RETRIEVE", "MATCH_TWO_WAY")
        workflow.add_conditional_edges("MATCH_TWO_WAY", should_checkpoint)
        workflow.add_edge("CHECKPOINT_HITL", "HITL_DECISION")
        workflow.add_conditional_edges("HITL_DECISION", should_continue_after_hitl)
        workflow.add_edge("RECONCILE", "APPROVE")
        workflow.add_edge("APPROVE", "POSTING")
        workflow.add_edge("POSTING", "NOTIFY")
        workflow.add_edge("NOTIFY", "COMPLETE")
        workflow.add_edge("COMPLETE", END)
        
        return workflow.compile(checkpointer=self.memory)
    
    def execute(self, invoice_payload, thread_id="default"):
        config = {"configurable": {"thread_id": thread_id}}
        state = {"invoice_payload": invoice_payload, "logs": []}
        
        for event in self.graph.stream(state, config):
            print(f"Event: {event}")
        
        return self.graph.get_state(config)
    
    def resume(self, thread_id, human_decision):
        config = {"configurable": {"thread_id": thread_id}}
        current_state = self.graph.get_state(config)
        
        updated_state = {**current_state.values, "human_decision": human_decision}
        
        for event in self.graph.stream(updated_state, config):
            print(f"Resume Event: {event}")
        
        return self.graph.get_state(config)