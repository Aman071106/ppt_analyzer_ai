import os
import sys
import argparse
import json
import google.generativeai as genai
from pptx import Presentation
from PIL import Image

def extract_content_from_deck(pptx_path, image_folder_path=None):
    print(f"📄 Extracting content from '{pptx_path}'...")
    presentation_content = []

    try:
        pres = Presentation(pptx_path)
    except Exception as e:
        print(f"Error: Could not open presentation file. {e}")
        return []

    for i, slide in enumerate(pres.slides):
        slide_number = i + 1

        # 1. Extract all text from shapes and speaker notes
        text_content = []
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text_content.append(shape.text)

        if slide.has_notes_slide:
            notes = slide.notes_slide.notes_text_frame.text
            if notes.strip():
                text_content.append(f"--- Speaker Notes ---\n{notes}")

        # 2. Load image only if folder is provided
        slide_image = None
        if image_folder_path and os.path.isdir(image_folder_path):
            image_path = os.path.join(image_folder_path, f"Slide{slide_number}.jpeg")
            try:
                slide_image = Image.open(image_path)
            except FileNotFoundError:
                print(f"Warning: No image found for slide {slide_number} at '{image_path}'")

        presentation_content.append({
            "slide_number": slide_number,
            "text": "\n".join(text_content).strip(),
            "image": slide_image
        })

    print(f"✅ Successfully extracted content from {len(presentation_content)} slides.")
    return presentation_content
def analyze_presentation_with_gemini(content, api_key):
    """
    Sends the extracted presentation content to the Gemini API for analysis.

    Args:
        content (list): The structured content from the presentation.
        api_key (str): The Google API key for authentication.

    Returns:
        str: The raw text response from the API.
    """
    if not content:
        return None
        
    print("\n🧠 Analyzing presentation with Gemini 2.5 Flash... (This may take a moment)")
    
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
    except Exception as e:
        print(f"Error: Failed to configure Gemini model. {e}")
        return None

    prompt_instructions = """
    You are an expert management consultant from a top-tier firm, renowned for your sharp eye for detail. 
    Your task is to meticulously review a presentation deck for a client and identify all factual and logical inconsistencies across the slides.

    Analyze the provided content, which includes both text and images for each slide. Look for:
    1.  **Conflicting Numerical Data:** E.g., revenue figures on one slide not matching another, market size changing without explanation, percentages that don't add up to 100%.
    2.  **Contradictory Textual Claims:** E.g., one slide claiming the market is "highly competitive" while another says there are "few competitors". A product described as "first-of-its-kind" when a competitor is mentioned elsewhere.
    3.  **Timeline Mismatches:** E.g., product launch dates that conflict with marketing campaign timelines or financial forecasts.

    Your final output **MUST** be a valid JSON object. The object should contain a single key "inconsistencies". 
    This key should hold a list of objects, where each object represents one inconsistency and has the following keys:
    - "slide_numbers": A list of integers representing the slide numbers involved in the inconsistency.
    - "type": A string categorizing the issue (e.g., 'Numerical', 'Logical Claim', 'Timeline').
    - "description": A clear, concise explanation of the inconsistency.

    If you find no inconsistencies, return a JSON object with an empty list: {"inconsistencies": []}.
    Do not add any text or markdown formatting before or after the JSON object.

    Now, review the following presentation content:
    """

    prompt_parts = [prompt_instructions]
    
    # Add the extracted text and images for each slide to the prompt
    for item in content:
        prompt_parts.append(f"\n--- SLIDE {item['slide_number']} ---")
        if item['text']:
            prompt_parts.append(f"Text Content:\n{item['text']}")
        if item['image']:
            prompt_parts.append("Visual Content:")
            prompt_parts.append(item['image'])
            
    try:
        response = model.generate_content(prompt_parts)
        print("----Analysis complete.------")
        return response.text
    except Exception as e:
        print(f"Error: An error occurred during Gemini API call: {e}")
        return None


def display_results(api_response):
    """
    Parses the JSON response from the API and prints the results in a readable format.

    Args:
        api_response (str): The raw string response from the Gemini API.
    """
    print("\n--- ANALYSIS RESULTS ---")
    if not api_response:
        print("Could not retrieve analysis. Please check for errors above.")
        return

    # Clean the response to ensure it's valid JSON
    # LLMs can sometimes wrap their response in markdown backticks
    clean_json_str = api_response.strip().replace("```json", "").replace("```", "").strip()
    
    try:
        results = json.loads(clean_json_str)
        inconsistencies = results.get("inconsistencies")

        if inconsistencies is None:
             raise KeyError("'inconsistencies' key not found in the response.")

        if not inconsistencies:
            print("\n✅ No inconsistencies found in the presentation deck.")
            return

        print(f"\n🚨 Found {len(inconsistencies)} potential inconsistencies:\n")
        for i, issue in enumerate(inconsistencies, 1):
            print(f"--- Issue #{i} " + "-" * 30)
            print(f"  ❗️ Type:        {issue.get('type', 'N/A')}")
            print(f"  📍 On Slides:   {issue.get('slide_numbers', 'N/A')}")
            print(f"  🔎 Description: {issue.get('description', 'No description provided.')}")
            print("-" * (40) + "\n")
            
    except json.JSONDecodeError:
        print("Error: Failed to decode the JSON response from the API.")
        print("Raw Response received:")
        print(api_response)
    except KeyError as e:
        print(f"Error: The API response was not in the expected format. {e}")
        print("Raw Response received:")
        print(api_response)


def main():
    parser = argparse.ArgumentParser(
        description="Analyzes a PowerPoint presentation for inconsistencies using AI.",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("pptx_file", help="Path to the .pptx presentation file.")
    parser.add_argument("--image-folder", help="Path to folder with slide images (optional).")
    parser.add_argument("--api-key", help="Your Google API key for Gemini.", default=os.environ.get("GOOGLE_API_KEY"))

    args = parser.parse_args()

    if not args.api_key:
        print("Error: Google API key is required. Use --api-key or set GOOGLE_API_KEY.")
        sys.exit(1)

    if not os.path.exists(args.pptx_file):
        print(f"Error: The file '{args.pptx_file}' was not found.")
        sys.exit(1)

    extracted_content = extract_content_from_deck(args.pptx_file, args.image_folder)
    ai_response = analyze_presentation_with_gemini(extracted_content, args.api_key)
    display_results(ai_response)

if __name__ == "__main__":
    main()