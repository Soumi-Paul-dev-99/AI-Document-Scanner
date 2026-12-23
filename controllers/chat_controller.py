
import asyncio
import json

from openai import OpenAI

from fastmcp import Client

from config import (
    OPENAI_API_KEY,
    CHAT_MODEL,
    MCP_SERVER_PATH
)

client = OpenAI(
    api_key=OPENAI_API_KEY
)


# MCP Client Connection

async def call_mcp_tool(tool_name, arguments):

    async with Client(str(MCP_SERVER_PATH)) as client:

        result = await client.call_tool(
            tool_name,
            arguments
        )

        if result.is_error:
            raise Exception(result.content[0].text)

        return result.content[0].text


# Question Answering

def ask_question(question):

    try:

        # Step 1: Call MCP Search Tool

        mcp_result = asyncio.run(

            call_mcp_tool(

                "search_documents",

                {
                    "question": question,
                    "top_k": 4
                }
            )
        )

        retrieved_data = json.loads(
            mcp_result
        )

        if not retrieved_data:

            return (
                "No relevant information found.",
                []
            )

        # Step 2: Prepare Context

        context = ""

        sources = []

        for item in retrieved_data:

            context += (
                "\nSource: "
                + item["source"]
                + "\n"
                + item["document"]
                + "\n"
            )

            sources.append(
                item["source"]
            )

        sources = list(set(sources))

        # Step 3: OpenAI Answer

        response = client.chat.completions.create(

            model=CHAT_MODEL,

            messages=[

                {
                    "role": "system",

                    "content": """
                    You are an AI Document Assistant.

                    Answer only using the
                    provided document context.

                    Do not invent information.

                    If information is not available,
                    say that it was not found
                    in uploaded documents.

                    Give simple and clear answers.
                    """
                },

                {
                    "role": "user",

                    "content": f"""
                    Document Context:

                    {context}

                    Question:

                    {question}

                    Answer:
                    """
                }

            ],

            temperature=0
        )

        answer = response.choices[0].message.content

        return answer, sources

    except Exception as e:

        return f"Error: {str(e)}", []
