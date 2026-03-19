import os
import requests
from loguru import logger



class LLMHandler(object):
    model = None

    @classmethod
    def generate(cls, user_message) -> str:
        res = requests.post(url="http://localhost:11434/api/generate",
        json={
            "model": cls.get_model(),
            "prompt": user_message,
            "stream": False
        }).json()
        return res["response"]

    @classmethod
    def get_model(cls, model_name: str="llama3.2"):
        if cls.model is None:
            cls.model = model_name
        return cls.model

