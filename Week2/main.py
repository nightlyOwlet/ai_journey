from models.DriverProfileModel import DriverProfile
from pathlib import Path
from Helper.LLM_Providers.GroqProvider import GroqProvider


BASE_DIR = Path(__file__).parent


def main():

    content = (BASE_DIR / "system_prompt.txt").read_text(encoding="utf-8")
    labeling_instructions = (BASE_DIR / "synthetic_inputs/Labeling_Rules.md").read_text(encoding="utf-8")
    file_1_input = (BASE_DIR / "synthetic_inputs/01_clean_baseline.txt").read_text(encoding="utf-8")

    conversation_history = []
    conversation_history.append({"role": "system", "content": content + labeling_instructions})
    conversation_history.append({"role": "user", "content": file_1_input})
    
    groq_provider = GroqProvider()

    ai_reply = ""
    stream = groq_provider._client.chat.completions.create(
                model=groq_provider._model,
                max_completion_tokens=1024,
                messages=conversation_history,
                stream=True,
                temperature=0.0,
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "driver_profile_schema",
                        "strict": True,  # Enforces guaranteed schema compliance
                        "schema": DriverProfile.model_json_schema()
                    }
                }
            )
    for chunk in stream:
                output = chunk.choices[0].delta.content
                if output:
                    ai_reply += output
                    print(output, end="", flush=True)
    print()
    


# This starts the script
if __name__ == "__main__":
    main()
