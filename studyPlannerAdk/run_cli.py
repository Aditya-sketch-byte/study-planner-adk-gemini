import asyncio

from dotenv import load_dotenv
from google.adk.runners import InMemoryRunner
from google.genai import types  # we'll use types.Content / types.Part

from study_planner_agent import root_agent

# Use "agents" so it matches what ADK expects and gets rid of the warning
APP_NAME = "agents"
USER_ID = "demo_user"


async def main():
    load_dotenv()  # loads GOOGLE_API_KEY from .env

    # Create runner + session
    runner = InMemoryRunner(app_name=APP_NAME, agent=root_agent)
    session = await runner.session_service.create_session(
        app_name=runner.app_name,
        user_id=USER_ID,
    )

    print("=== Study Planner Agent (Gemini + ADK) ===")
    print("Type 'exit' to quit.\n")

    while True:
        user_text = input("You: ").strip()
        if user_text.lower() in {"exit", "quit"}:
            print("Agent: Bye! Stay consistent with your plan 💪")
            break

        content = types.Content(
            role="user",
            parts=[types.Part(text=user_text)],
        )

        print("Agent:")
        async for event in runner.run_async(
            user_id=session.user_id,
            session_id=session.id,
            new_message=content,
        ):
            # Print ANY text from ANY agent (router, profile_agent, planner_agent, coach_agent)
            if event.content and event.content.parts:
                text = "".join(part.text or "" for part in event.content.parts)
                if text:
                    # event.author will often be 'profile_agent', 'planner_agent', etc.
                    print(f"[{event.author}]: {text}")

        print()  # blank line between turns


if __name__ == "__main__":
    asyncio.run(main())
