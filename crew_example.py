#!/usr/bin/env python3
"""A CrewAI crew with Memoria long-term memory.

    pip install -r requirements.txt
    export MEMORIA_API_KEY=mem_your_own_key
    export OPENAI_API_KEY=sk-your_own_key
    python3 crew_example.py
"""


def main():
    from crewai import Agent, Crew, Task

    from memoria_crewai import memoria_tools

    keeper = Agent(
        role="Team memory keeper",
        goal="Remember team decisions across runs and recall them on demand",
        backstory="You keep the team's long-term memory in Memoria.",
        tools=memoria_tools(),
    )

    task = Task(
        description=(
            "First recall from Memoria what the launch code word is. "
            "Then save this decision to Memoria: the launch code word "
            "rotates every Friday. Report both results."
        ),
        expected_output="The recalled code word and the saved memory id.",
        agent=keeper,
    )

    print(Crew(agents=[keeper], tasks=[task]).kickoff())


if __name__ == "__main__":
    main()
