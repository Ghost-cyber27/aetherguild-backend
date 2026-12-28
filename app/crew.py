from crewai import Crew, Process

from app.agents.guildM import create_guild_master
from app.agents.questM import create_quest_master

from app.task.guild_task import create_quest_task



def create_guild_crew(client_request):

    guild_master = create_guild_master()
    quest_master = create_quest_master()

    quest_task = create_quest_task(
        agent=quest_master,
        client_request=client_request,
    )


    crew = Crew(
        agents=[
            guild_master,
            quest_master,
        ],
        tasks=[
            quest_task,
        ],
        process=Process.sequential,
        verbose=True,
    )

    return crew
