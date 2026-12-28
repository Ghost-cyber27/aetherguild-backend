from crewai import Task


def create_quest_task(agent, client_request):
    return Task(
        description=f"""
        Analyze the following client request:

        "{client_request}"

        Convert the request into a structured freelance quest.

        Determine:

        1. Quest title
        2. Quest Category
        3. Project description
        4. Required technical skills
        5. Recommended experience level
        6. Project complexity
        7. Suggested milestones
        8. Expected deliverables
        9. Project price
        9. Deadline

        Do not invent requirements that are not reasonably implied
        by the client's request.

        Return a clear and structured result.
        """,

        expected_output="""
        A valid JSON object with the following structure:

        {
            "title": "string",
            "category": "Spellcasters & Core Architects | Fortress Wardens & Scribes | Infiltrators & Defense Sentinels | Seers & Data Alchemists | Illusionists & Tacticians",
            "description": "string",
            "required_skills": ["string"],
            "experience_level": "string",
            "complexity": "low | medium | high",
            "milestones": [
                {
                    "name": "string",
                    "description": "string",
                    "deliverables": ["string"]
                }
            ],
            "deliverables": ["string"],
            "rank": "S | A | B | C | D | E | F",
            "price": "string",
            deadline: "2026-12-15T23:59:00Z"
        }

        Return only valid JSON. All fields must be present.
        Use empty arrays where information is unavailable.
        """,

        agent=agent,
    )