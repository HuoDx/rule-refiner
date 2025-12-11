'''
The LLM API that abstracts away specific LLM providers
'''
from typing import List, Dict, Tuple, Protocol
import openai
from dotenv import load_dotenv
import os
from google import genai
from google.genai import types

class LLM(Protocol):
    # generate a response given a messages object, returning a response and a reasoning
    def generate(self, messages: List[Dict[str, str]]) -> Tuple[str, str]:
        ...
    # generate a JSON response given a messages object
    def generate_json(self, messages: List[Dict[str, str]]) -> str:
        ...

# hard lesson: vibe coding ain't gonna work :/

class Gemini(LLM):
    def __init__(self, api_key, model_name, max_tokens, temperature):
        self.api_key = api_key
        self.model_name = model_name
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.client = genai.Client(api_key=api_key)
    
    def generate(self, messages: List[Dict[str, str]]) -> Tuple[str, str]:
        retry_counter = 16
        while retry_counter > 0:
            try:
                res = self.client.models.generate_content(
                    model=self.model_name, 
                    contents=messages,
                    config=types.GenerateContentConfig(
                        thinking_config=types.ThinkingConfig(
                            include_thoughts=True,
                            thinking_budget=1024,
                        ),
                        max_output_tokens=self.max_tokens,
                        temperature=self.temperature,
                    )
                )
                break
            except genai.errors.ServerError:
                # retry
                retry_counter -= 1
        
        thoughts = ""
        final_answer = ""
        
        # Check if candidates exist
        if not res.candidates:
            return "", ""
            
        for part in res.candidates[0].content.parts:
            if not part.text:
                continue
            # Check for thought attribute (google-genai SDK)
            if hasattr(part, 'thought') and part.thought:
                thoughts += part.text
            # Check for text attribute
            else:
                final_answer += part.text
                
        return (
            final_answer, 
            thoughts
        )
        
    def generate_json(self, messages: List[Dict[str, str]]) -> str:
        res = self.client.models.generate_content(
            model=self.model_name, 
            contents=messages,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        if res.candidates and res.candidates[0].content.parts:
             return res.candidates[0].content.parts[0].text
        return ""

if __name__ == "__main__":
    load_dotenv()
    llm = Gemini(
        api_key=os.getenv("GEMINI_API_KEY"),
        model_name="gemini-2.5-flash-lite",
        max_tokens=4096,
        temperature=0.6,
    )

    example = hpdv3[0]
    prompt = [
        "here are two conversations A and B, each containing an image generation task and the result:\n", 
        "\nConversataion A\n",
        'User: ' + example["conversation_a"][0], 
        'Assistant: ',
        types.Part.from_bytes(
            data=ImageFileProvider.retrieve(example["conversation_a"][1]),
            mime_type="image/jpeg",
        ), 
        "\nConversataion B\n",
        'User: ' + example["conversation_b"][0], 
        'Assistant: ',
        types.Part.from_bytes(
            data=ImageFileProvider.retrieve(example["conversation_b"][1]),
            mime_type="image/jpeg",
        ), 
        '\n The winner is: ' + example["winner"] + '\n',
        'Pay attention to both the text instructions and the images, please explain why the winner is better than the other',
    ]
    print(prompt)
    response, reasoning = llm.generate(prompt)
    print("Response:", response)
    print("Reasoning:", reasoning)
