import google.generativeai as genai

# Direct API key
api_key = "AIzaSyCTol3NMLNkQB1ij7IWj5PIIWkL85uCSRc"

try:
    genai.configure(api_key=api_key)
    
    print("Listing all available models:")
    print("=" * 50)
    
    for i, model in enumerate(genai.list_models()):
        print(f"{i+1}. {model.name}")
        print(f"   Supported methods: {model.supported_generation_methods}")
        print(f"   Input token limit: {model.input_token_limit}")
        print(f"   Output token limit: {model.output_token_limit}")
        print()
        
except Exception as e:
    print(f"Error: {str(e)}")
    import traceback
    traceback.print_exc()