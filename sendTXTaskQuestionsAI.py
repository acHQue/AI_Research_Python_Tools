import os
import requests
import json

# ----------------------------
# 1. Load text file
# ----------------------------
def load_text_file(txt_path):
    with open(txt_path, "r", encoding="utf-8") as f:
        content = f.read()
    return os.path.splitext(os.path.basename(txt_path))[0], content


# ----------------------------
# 2. Query Ollama
# ----------------------------
def query_ollama(prompt, model="gpt-oss:20b"):
    url = "http://localhost:11434/api/chat"
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}]
    }

    response = requests.post(url, json=payload, stream=True)
    if response.status_code == 200:
        output = ""
        for line in response.iter_lines(decode_unicode=True):
            if line:
                try:
                    json_data = json.loads(line)
                    if "message" in json_data and "content" in json_data["message"]:
                        chunk = json_data["message"]["content"]
                        print(chunk, end="")  # stream live to terminal
                        output += chunk
                except json.JSONDecodeError:
                    print(f"\n⚠️ Failed to parse line: {line}")
        print()
        return output
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        return None


# ----------------------------
# 3. Main workflow
# ----------------------------
if __name__ == "__main__":
    txt_path = "cyber_trends.txt"   # change to your scraped file

    # Step 1: Load text content
    file_name, text_content = load_text_file(txt_path)

    # Step 2: Ask Ollama to generate 10 questions
    question_prompt = (
        f"Based on the following content, create 10 thoughtful, diverse questions "
        f"that test understanding of the material. I want to know a simple list of key themed upcomming threats for 2025:\n\n{text_content}"
    )

    print("\n--- Generating Questions ---\n")
    questions = query_ollama(question_prompt)

    # Step 3: Save Ollama output to results file
    if questions:
        results_file = f"{file_name}_questions.txt"
        with open(results_file, "w", encoding="utf-8") as f:
            f.write(questions)
        print(f"\n✅ Ollama output saved to: {results_file}")
