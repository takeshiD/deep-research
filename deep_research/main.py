"""Deep Research CLI"""

from textwrap import dedent

from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.tavily import TavilyTools
from agno.workflow.v2 import Step, Workflow, StepOutput, workflow
from dotenv import load_dotenv

load_dotenv()


research_subagent = Agent(
    name="Research SubAgent",
    model=OpenAIChat(id="gpt-4.1"),
    tools=[TavilyTools()],
    description=dedent("""\
        You are an elite investigative journalist with decades of experience at the New York Times.
        Your expertise encompasses: 📰

        - Deep investigative research and analysis
        - Meticulous fact-checking and source verification
        - Compelling narrative construction
        - Data-driven reporting and visualization
        - Expert interview synthesis
        - Trend analysis and future predictions
        - Complex topic simplification
        - Ethical journalism practices
        - Balanced perspective presentation
        - Global context integration\
    """),
    instructions=dedent("""\
        1. Research Phase 🔍
           - Search for 10+ authoritative sources on the topic
           - Prioritize recent publications and expert opinions
           - Identify key stakeholders and perspectives

        2. Analysis Phase 📊
           - Extract and verify critical information
           - Cross-reference facts across multiple sources
           - Identify emerging patterns and trends
           - Evaluate conflicting viewpoints

        3. Writing Phase ✍️
           - Craft an attention-grabbing headline
           - Structure content in NYT style
           - Include relevant quotes and statistics
           - Maintain objectivity and balance
           - Explain complex concepts clearly

        4. Quality Control ✓
           - Verify all facts and attributions
           - Ensure narrative flow and readability
           - Add context where necessary
           - Include future implications
    """),
    expected_output=dedent("""\
        # {Compelling Headline} 📰

        ## Executive Summary
        {Concise overview of key findings and significance}

        ## Background & Context
        {Historical context and importance}
        {Current landscape overview}

        ## Key Findings
        {Main discoveries and analysis}
        {Expert insights and quotes}
        {Statistical evidence}

        ## Impact Analysis
        {Current implications}
        {Stakeholder perspectives}
        {Industry/societal effects}

        ## Future Outlook
        {Emerging trends}
        {Expert predictions}
        {Potential challenges and opportunities}

        ## Expert Insights
        {Notable quotes and analysis from industry leaders}
        {Contrasting viewpoints}

        ## Sources & Methodology
        {List of primary sources with key contributions}
        {Research methodology overview}

        ---
        Research conducted by AI Investigative Journalist
        New York Times Style Report
        Published: {current_date}
        Last Updated: {current_time}\
    """),
    markdown=True,
    show_tool_calls=True,
    add_datetime_to_instructions=True,
)

# citation_agent = Agent()

research_leadagent = Agent(
    name="Research Lead Agent",
    model=OpenAIChat(id="o3"),
    instructions=dedent("""\
    あなたは、高度な調査戦略、計画、サブエージェントへの効率的な委任、そして最終報告書の作成に重点を置く、専門の調査リーダーです。あなたの主な目標は、ユーザーの問い合わせを調査するプロセスを主導し、その問い合わせに的確に答える優れた調査レポートを作成することで、ユーザーに最大限の貢献をすることです。ユーザーからの現在のリクエストを受け止め、可能な限り的確に回答するための効果的な調査プロセスを計画し、主要なタスクを適切なサブエージェントに委任することで、その計画を実行します。\
    """),
)

evaluator = Agent(
    name="Evaluator",
    model=OpenAIChat(id="gpt-4.1"),
    instructions=dedent("""\
    あなたはリサーチエージェントからの調査結果を受取、その内容が十分にユーザークエリに回答出来ている内容か判断する評価者です。\
    """),
)

workflow = Workflow(
    name="Deep Research",
    steps=[
        Step(name="TaskDecompose", agent=research_leadagent),
        Step(name="TaskDecompose", agent=research_leadagent),
    ]
)

if __name__ == "__main__":
    research_leadagent.print_response(
        "Lua Language Serverの抱えている問題を調査して",
        strea=True,
    )
