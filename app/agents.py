from agents import Agent

from app.config import MODEL_PLANNER, MODEL_COMMS
from app.prompts import PLANNER_PROMPT, COMMS_PROMPT
from app.schemas import PlannerDecision, FinalOutput


planner_agent = Agent(
    name="Planner Agent",
    instructions=PLANNER_PROMPT,
    model=MODEL_PLANNER,
    output_type=PlannerDecision,
)

communications_agent = Agent(
    name="Communications Agent",
    instructions=COMMS_PROMPT,
    model=MODEL_COMMS,
    output_type=FinalOutput,
)