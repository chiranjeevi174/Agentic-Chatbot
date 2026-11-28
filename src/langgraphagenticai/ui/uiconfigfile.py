from configparser import ConfigParser
from typing import List


class Config:
    def __init__(self, config_file: str = "./src/langgraphagenticai/ui/uiconfigfile.ini"):
        self.config = ConfigParser()
        self.config.read(config_file)

    def get_llm_options(self) -> List[str]:
        val = self.config["DEFAULT"].get("LLM_OPTIONS", "")
        return [x.strip() for x in val.split(",")] if val else []

    def get_usecase_options(self) -> List[str]:
        val = self.config["DEFAULT"].get("USECASE_OPTIONS", "")
        return [x.strip() for x in val.split(",")] if val else []

    def get_groq_model_options(self) -> List[str]:
        val = self.config["DEFAULT"].get("GROQ_MODEL_OPTIONS", "")
        return [x.strip() for x in val.split(",")] if val else []

    def get_page_title(self) -> str:
        return self.config["DEFAULT"].get("PAGE_TITLE", "LangGraph: Build Stateful Agentic AI graph")
