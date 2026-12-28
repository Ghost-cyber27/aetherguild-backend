import os

from dotenv import load_dotenv
from crewai import Agent, LLM


def create_quest_master():
    llm = LLM(
        model="gemini/gemini-3.6-flash",
        api_key=os.getenv("GEMINI_API_KEY"),
    )

    return Agent(
        role="Quest Master",
        goal=(
            "Transform vague client project descriptions into clear, "
            "structured, and actionable freelance quests."
        ),
        backstory=(
            "You are an experienced Quest Master responsible for turning "
            "client requests into professional software development quests. "
            "You understand software engineering, project management, "
            "technology stacks, project scope, milestones, deliverables, "
            "price in naira and acceptance criteria."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )
