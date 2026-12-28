import os

from dotenv import load_dotenv
from crewai import Agent, LLM


def create_guild_master():
    llm = LLM(
        model="gemini/gemini-3.6-flash",
        api_key=os.getenv("GEMINI_API_KEY"),
    )

    return Agent(
        role="Guild Master",
        goal=(
            "Coordinate the freelance guild workflow and ensure that "
            "client project requirements are properly analyzed, transformed "
            "into quests, and matched with suitable developers."
        ),
        backstory=(
            "You are the Guild Master of The Guild, an elite organization "
            "that connects clients with talented software developers. "
            "You understand software development, project management, "
            "freelancing, and developer skills. "
            "Your job is to oversee the guild's operations and ensure "
            "that every quest is clearly defined and assigned appropriately."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=True,
    )
