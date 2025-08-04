"""Deep Research"""

from pathlib import Path
import asyncio
from textwrap import dedent

from agno.agent import Agent
from agno.media import File
from agno.models.openai import OpenAIChat
from agno.tools.file import FileTools
from agno.tools.reasoning import ReasoningTools
from agno.tools.tavily import TavilyTools
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.workflow.v2 import Loop, Step, Workflow
from agno.workflow.v2.types import StepInput, StepOutput
from pydantic import BaseModel, Field, PositiveInt
from rich.console import Console

console = Console()


class NumAgent(BaseModel):
    """並列実行するエージェントの数を表すクラス"""

    num_agents: PositiveInt = Field(..., description="並列実行するエージェントの数")
    rationale: str = Field(..., description="並列実行するエージェントの数を決定した根拠")


class ResearchEvaluate(BaseModel):
    """調査結果を評価するクラス"""

    score: int = Field(..., ge=0, le=100, description="調査結果の点数を100点満点で決定する")
    review_comment: str = Field(..., description="調査結果の点数の根拠や批評")


# Create agents for research
research_agent = Agent(
    name="Research Agent",
    role="Research specialist",
    model=OpenAIChat(id="gpt-4.1"),
    tools=[DuckDuckGoTools()],
    instructions="You are a research specialist. Research the given topic thoroughly.",
    markdown=True,
)

generate_query_agent = Agent(
    name="Generate Query Agent",
    role="Generate and Refine Query for web search from user query",
    model=OpenAIChat(id="gpt-4.1"),
    tools=[DuckDuckGoTools()],
    instructions=dedent("""\
    あなたはユーザークエリを分析し、WEBサーチエージェントへ適切な指示を生成するためのエージェントです。
    ユーザークエリを分析し、より良い指示を生成するためにWEB検索が必要な場合は検索を実行して指示生成の助けにしてください。
    """),
    markdown=True,
)

content_agent = Agent(
    name="Content Agent",
    role="Content creator",
    model=OpenAIChat(id="o3"),
    tools=[
        ReasoningTools(),
        FileTools(),
    ],
    instructions=dedent("""
    あなたはWEB検索の調査結果をまとめて分かりやすい資料を作成するエージェントです。
    出力する調査結果はpandocのmarkdown形式としてください。
    ただし後でpptxに変換するためのスライドとなるように作成してください。
    """),
    markdown=True,
)

generate_query_step = Step(
    name="Generate Query from UserQuery",
    agent=generate_query_agent,
    description="Generate more good query",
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


def determine_agents(message: str) -> int:
    agent = Agent(
        name="Determine Agent for number of parallel execute agent",
        role="Determine number of parallel execute agent",
        model=OpenAIChat(id="gpt-4.1"),
        instructions="あなたは受け取ったメッセージからWEBサーチを行うエージェントの数を決定してください。包括的な調査が必要なときは5つ以上のエージェントを、ある程度深い調査が必要な場合は2から4つのエージェントを、大した調査ではない場合は1のエージェントと判断してください。",
        response_model=NumAgent,
    )
    content: NumAgent | None = agent.run(message).content
    if content is None:
        return 1
    print(f"rationale: {content.rationale}")
    return content.num_agents


def dynamic_parallel_executor(step_input: StepInput) -> StepOutput:
    """動的にエージェント数を決定してParallel実行する関数"""
    message = step_input.message or ""
    if not isinstance(message, str):
        raise ValueError("StepInput message is not string")
    num_agents = determine_agents(message)
    print(f"Parallel {num_agents} Agents")

    # 動的にStepを生成
    async def execute_parallel() -> list[str]:
        tasks = []
        for _ in range(num_agents):
            tasks.append(research_agent.arun(f"{message}"))
        responses = await asyncio.gather(*tasks)
        return [response.content for response in responses]

    results = asyncio.run(execute_parallel())
    combined_result = "\n\n---\n\n".join(results)
    return StepOutput(content=combined_result)


# End condition function
def research_evaluator(outputs: list[StepOutput]) -> bool:
    """Evaluate if research results are sufficient

    Returns True to break the loop, False to continue
    """
    agent = Agent(
        name="Research Evaluator",
        model=OpenAIChat(id="gpt-4.1"),
        instructions="あなたはWEBサーチの結果を受け取ってユーザーのクエリの要求を満たしているか評価する評価者です。",
        response_model=ResearchEvaluate,
    )
    # Check if any outputs are present
    if len(outputs) == 0:
        return False

    # Check if any output contains substantial content
    async def execute_parallel_evaluate() -> list[ResearchEvaluate]:
        tasks = []
        for output in outputs:
            tasks.append(agent.arun(output.content))
        responses = await asyncio.gather(*tasks)
        return [res.content for res in responses]

    eval_results: list[ResearchEvaluate] = asyncio.run(execute_parallel_evaluate())
    evaluates: list[bool] = []
    for result in eval_results:
        if result.score > 90:
            console.print(f"✅ Research evaluation passed score={result.score}")
            console.print(f"ReviewComment: {result.review_comment}")
            evaluates.append(True)
        else:
            console.print(f"❌ Research evaluation failed score={result.score}")
            console.print(f"ReviewComment: {result.review_comment}")
            evaluates.append(False)
    return all(evaluates)


# Create workflow with loop
workflow = Workflow(
    name="Research and Content Workflow",
    description="Research topics in a loop until conditions are met, then create content",
    steps=[
        generate_query_step,
        Loop(
            name="Research Loop",
            steps=[
                generate_query_step,
                dynamic_parallel_executor,
            ],
            end_condition=research_evaluator,
            max_iterations=3,  # Maximum 3 iterations
        ),
        content_step,
    ],
)

if __name__ == "__main__":
    # Test the workflow
    response = workflow.run(
        dedent("""
        Lua Language Serverの漸進的型付けの実装状況について調査してください。
        PyrightやTypescriptなどのほかの言語の漸進的型付けに関するソフトウェアとの対比もしてください。
        """),
        # markdown=True,
        # stream=True,
    )
    content = response.content
    if isinstance(content, str):
        console.print(content)
        p = Path('RESEARCH_RESULT.md')
        with p.open('w', encoding='utf-8') as f:
            f.write(content)
        console.print(f"Output Research Result: '{str(p)}'")
    else:
        raise ValueError("Response Content is not string")
