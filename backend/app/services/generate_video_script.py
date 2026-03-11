import logging
from typing import Any, List

from pydantic import BaseModel, Field
from app.core.settings import get_settings

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from app.exceptions.errors import AppError, ValidationError, ConfigurationError

logger = logging.getLogger(__name__)


class Script(BaseModel):
    id: int = Field(..., ge=1, le=3, description="Unique integer starting from 1")
    content: str = Field(
        ..., description="The 30-second ad copy as a single paragraph", min_length=10
    )


class Scripts(BaseModel):
    scripts: List[Script]


def build_prompt(parser: PydanticOutputParser) -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                (
                    "You are a professional video ad copywriter.\n"
                    "Generate exactly 3 different 30-second video ad scripts.\n"
                    "Each script must be a single paragraph with no line breaks.\n"
                    "No scene directions or screenplay formatting.\n"
                    "Return scripts with ONLY these fields: id and content (no title).\n"
                    "IDs must be 1, 2, and 3.\n"
                    "{format_instructions}"
                ),
            ),
            ("user", "Topic: {topic}"),
        ]
    ).partial(format_instructions=parser.get_format_instructions())


def create_llm(api_key: str) -> Any:
    try:
        from langchain_openai import ChatOpenAI
    except Exception as e:
        raise ImportError(
            "Missing dependency: langchain-openai. Install it with `pip install langchain-openai`."
        ) from e

    return ChatOpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
        model="google/gemini-3-flash-preview",
        temperature=0.7,
        max_tokens=1200,
        timeout=20,
        max_retries=2,
    )


class VideoAdScriptService:
    def __init__(self, llm: Any):
        self.parser = PydanticOutputParser(pydantic_object=Scripts)
        self.prompt = build_prompt(self.parser)
        self.chain = self.prompt | llm | self.parser

    def generate(self, topic: str) -> Scripts:
        if not topic or not topic.strip():
            raise ValidationError("Topic must be a non-empty string")
        try:
            result: Scripts = self.chain.invoke({"topic": topic})
            logger.info("Generated %d scripts | topic=%s", len(result.scripts), topic)
            return result
        except Exception as e:
            logger.exception("Script generation failed | topic=%s", topic)
            raise AppError(
                code="SCRIPT_GENERATION_FAILED",
                message="Script generation failed",
                details={"topic": topic, "original_error": str(e)},
                status_code=500
            ) from e


def generate_video_scripts(topic: str) -> List[dict]:
    s = get_settings()
    if not s.openrouter_api_key:
        raise ConfigurationError("OPENROUTER_API_KEY not found in .env file.")

    llm = create_llm(s.openrouter_api_key)
    service = VideoAdScriptService(llm)
    result = service.generate(topic)
    return [{"id": s.id, "content": s.content} for s in result.scripts]


if __name__ == "__main__":
    topic = input("Topic: ").strip()
    scripts = generate_video_scripts(topic)
    print(scripts)
