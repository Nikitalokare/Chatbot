# PS F:\project\chat bot\backend> uvicorn app:app --reload
# PS F:\project\chat bot\frontend> npm run serve

from fastapi.middleware.cors import CORSMiddleware

from fastapi import FastAPI
from pydantic import BaseModel
from jira import JIRA
from dotenv import load_dotenv
import os
from agents import Agent, Runner

from fastapi import HTTPException
import traceback

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load secrets
openai_api_key = os.getenv("OPENAI_API_KEY")
jira_api_key = os.getenv("JIRA_API_KEY")
email = os.getenv("EMAIL_ID")

jira_options = {'server': 'https://dinero.atlassian.net'}
jira = JIRA(options=jira_options, basic_auth=(email, jira_api_key))

# Request model
class QuestionRequest(BaseModel):
    question: str

# def format_answer_to_html(text: str) -> str:
#     return f"""
#     <div class="ai-response">
#       <p><strong>Summary</strong></p>
#       <p>{text.split("Here's a breakdown of the process described in the comments:")[0].strip()}</p>
#     </div>
#     """
def filter_relevant_comments(comments: str, question: str) -> str:
    keywords = [k for k in question.lower().split() if len(k) > 2]
    relevant = []

    for block in comments.split('---'):
        if any(k in block.lower() for k in keywords):
            relevant.append(block)

    return '\n---\n'.join(relevant) if relevant else comments


@app.post("/ask")
async def ask_jira(question_req: QuestionRequest):
    try:
        jql = "project=KEYO"
        all_comments_text = ""

        page = jira.enhanced_search_issues(jql)

        for issue in page:
            issue = jira.issue(issue.key, expand='comments')

            for comment in issue.fields.comment.comments:
                all_comments_text += f"\nAuthor: {comment.author.displayName}\n"
                all_comments_text += f"Created: {comment.created}\n"
                all_comments_text += f"Comment: {comment.body}\n---\n"


        # filtered_context = filter_relevant_comments(
        #     all_comments_text,
        #     question_req.question
        # )

        agent = Agent(
            name="jira_scraping_agent",
            instructions="""
            You are an expert in extracting and analyzing comments from Jira, 
            organizing them into a coherent context that can be used to answer questions. Use the provided Jira comments context."

            Rules:
            - Use ONLY Jira comments provided.
            - If answer is missing, say so.
            - Be concise and structured.
            """
                    )

        result = await Runner.run(
            agent,
            f"Context:\n{all_comments_text}\nQuestion: {question_req.question}"
        )

        return {"answer": result.final_output}

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
