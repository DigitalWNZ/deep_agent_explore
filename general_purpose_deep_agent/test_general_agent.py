import asyncio
from adk_general_agent import get_agent
from google import adk
from google.genai import types
from rich.console import Console

console = Console()
agent = get_agent()

runner = adk.Runner(
    app_name="test_general_agent",
    agent=agent,
    session_service=adk.sessions.InMemorySessionService(),
    memory_service=adk.memory.InMemoryMemoryService(),
    auto_create_session=True
)

async def main():
    new_msg = types.Content(
        role="user",
        parts=[types.Part.from_text(text="what skills do you have?")]
    )
    
    console.print("\n[bold blue]👤 Query:[/bold blue] what skills do you have?\n")
    
    async for event in runner.run_async(user_id="user-1", session_id="session-1", new_message=new_msg):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    console.print(f"[green]🤖 Agent/Model:[/green] {part.text}")
                if part.function_call:
                    console.print(f"[yellow]🔧 Action (Tool):[/yellow] {part.function_call.name}({dict(part.function_call.args)})")
                if part.function_response:
                    console.print(f"[magenta]📊 Observation:[/magenta] {part.function_response.response}")

if __name__ == "__main__":
    asyncio.run(main())
