"""Deep Research"""

from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.tavily import TavilyTools
from agno.workflow.v2 import Loop, Parallel, Step, Workflow
from agno.workflow.v2.types import StepOutput

# Create agents for research
research_agent = Agent(
    name="Research Agent",
    role="Research specialist",
    model=OpenAIChat(id="gpt-4.1"),
    tools=[TavilyTools()],
    instructions="You are a research specialist. Research the given topic thoroughly.",
    markdown=True,
)

content_agent = Agent(
    name="Content Agent",
    role="Content creator",
    model=OpenAIChat(id="gpt-4.1"),
    instructions="You are a content creator. Create engaging content based on research.",
    markdown=True,
)

research_web_step = Step(
    name="Research Web",
    agent=research_agent,
    description="Research additional information from web sources",
)

content_step = Step(
    name="Create Content",
    agent=content_agent,
    description="Create content based on research findings",
)


# End condition function
def research_evaluator(outputs: list[StepOutput]) -> bool:
    """Evaluate if research results are sufficient

    Returns True to break the loop, False to continue
    """
    # Check if any outputs are present
    if not outputs:
        return False

    # Check if any output contains substantial content
    for output in outputs:
        content = output.content
        if isinstance(content, str):
            if content and len(content) > 200:
                print(f"✅ Research evaluation passed - found substantial content ({len(content)} chars)")
                return True
        else:
            raise ValueError(f"Output content is invalid type: got Type={type(content)}, Value={content}")
    print("❌ Research evaluation failed - need more substantial research")
    return False


# Create workflow with loop
workflow = Workflow(
    name="Research and Content Workflow",
    description="Research topics in a loop until conditions are met, then create content",
    steps=[
        Loop(
            name="Research Loop",
            steps=[
                Parallel(
                    research_web_step,  # type: ignore
                    research_web_step,  # type: ignore
                    research_web_step,  # type: ignore
                    name="Parallel Research",
                    description="Execute research in parallel",
                )
            ],
            end_condition=research_evaluator,
            max_iterations=3,  # Maximum 3 iterations
        ),
        content_step,
    ],
)

if __name__ == "__main__":
    # Test the workflow
    workflow.print_response(
        message="Lua Language Serverの漸進的型付けの実装状況について調査して",
        markdown=True,
        stream=True,
    )
