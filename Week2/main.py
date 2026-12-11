from models.DriverProfileModel import DriverProfile
from pathlib import Path
from pydantic import ValidationError
from Helper.LLM_Providers.GroqProvider import GroqProvider


BASE_DIR = Path(__file__).parent


def main():

    system_prompt = (BASE_DIR / "system_prompt.txt").read_text(encoding="utf-8")
    labeling_instructions = (BASE_DIR / "synthetic_inputs/Labeling_Rules.md").read_text(encoding="utf-8")
    file_1_input = (BASE_DIR / "synthetic_inputs/01_clean_baseline.txt").read_text(encoding="utf-8")

    conversation_history = []
    conversation_history.append({"role": "system", "content": system_prompt + '\n'+ labeling_instructions})
    conversation_history.append({"role": "user", "content": file_1_input})
    
    groq_provider = GroqProvider()

    ai_reply = ""
    response = groq_provider._client.chat.completions.create(
                model=groq_provider._model,
                messages=conversation_history,
                stream=False,
                temperature=0.0,
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "driver_profile_schema",
                        "strict": True, 
                        "schema": DriverProfile.model_json_schema()
                    }
                }
            )
    json_response = str(response.choices[0].message.content)
    
    try:
        validated_driver_obj = DriverProfile.model_validate_json(json_response)  
        print ("Validated DriverProfile object:", validated_driver_obj)

    except ValidationError as e:
        print("Validation errors:", e.errors())
        
    

# This starts the script
if __name__ == "__main__":
    main()
